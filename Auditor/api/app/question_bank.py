"""Administrator-only normalized question bank with atomic imports and revision history."""
import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Literal
from sqlalchemy import (MetaData, Table, Column, String, Integer, Text, JSON, DateTime, ForeignKey, UniqueConstraint, select, insert, update, delete, func, or_, text)
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.exc import IntegrityError, OperationalError
from .db import create_db_engine
from .admin_auth import require_admin
from .extractions import Question, get_job, validate

engine=create_db_engine()
router=APIRouter(prefix='/v1/admin/questions',tags=['question-bank'],dependencies=[Depends(require_admin)])
md=MetaData()
longtext=Text().with_variant(LONGTEXT(), 'mysql')
q=Table('bank_question',md,Column('id',String(64),primary_key=True),Column('year',Integer,nullable=False),Column('number',Integer,nullable=False),Column('subject',String(255),nullable=False),Column('question',longtext,nullable=False),Column('status',String(16),nullable=False),Column('revision',Integer,nullable=False),Column('source_job_id',String(36),nullable=False),Column('source',JSON,nullable=False),Column('updated_at',DateTime,nullable=False),UniqueConstraint('year','number',name='uq_bank_year_number'),mysql_charset='utf8mb4')
c=Table('bank_choice',md,Column('question_id',String(64),ForeignKey('bank_question.id',ondelete='CASCADE'),primary_key=True),Column('number',Integer,primary_key=True),Column('text',longtext,nullable=False),Column('is_correct',Integer,nullable=False),mysql_charset='utf8mb4')
h=Table('bank_question_history',md,Column('question_id',String(64),ForeignKey('bank_question.id'),primary_key=True),Column('revision',Integer,primary_key=True),Column('snapshot',JSON,nullable=False),Column('action',String(24),nullable=False),Column('actor',String(64),nullable=False),Column('created_at',DateTime,nullable=False),mysql_charset='utf8mb4')
r=Table('bank_import',md,Column('job_id',String(36),primary_key=True),Column('question_count',Integer,nullable=False),Column('actor',String(64),nullable=False),Column('created_at',DateTime,nullable=False),mysql_charset='utf8mb4')

def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
def migrate_bank(engine):
    md.create_all(engine)
    with engine.begin() as conn:
        conn.execute(text("UPDATE schema_metadata SET version='0.3.0' WHERE name='auditor' AND version='0.2.1'"))
        conn.execute(text("UPDATE schema_metadata SET version='0.3.1' WHERE name='auditor' AND version='0.3.0'"))

    with engine.begin() as conn:
        conn.execute(text("UPDATE schema_metadata SET version='0.3.2' WHERE name='auditor' AND version='0.3.1'"))

    with engine.begin() as conn:
        conn.execute(text("UPDATE schema_metadata SET version='0.3.3' WHERE name='auditor' AND version='0.3.2'"))

def fetch(conn,id,lock=False):
    stmt=select(q).where(q.c.id==id)
    if lock: stmt=stmt.with_for_update()
    row=conn.execute(stmt).mappings().first()
    if not row: raise HTTPException(404,'문항을 찾을 수 없습니다.')
    out=dict(row); choices=conn.execute(select(c).where(c.c.question_id==id).order_by(c.c.number)).mappings().all()
    out['choices']=[{'number':x['number'],'text':x['text']} for x in choices]
    out['answer']=[x['number'] for x in choices if x['is_correct']]
    return out

def save_choices(conn,id,item):
    conn.execute(delete(c).where(c.c.question_id==id))
    conn.execute(insert(c),[dict(question_id=id,number=x['number'],text=x['text'],is_correct=int(x['number'] in item['answer'])) for x in item['choices']])

def history(conn,item,action,actor):
    snapshot=dict(item);snapshot['updated_at']=snapshot['updated_at'].isoformat()
    conn.execute(insert(h).values(question_id=item['id'],revision=item['revision'],snapshot=snapshot,action=action,actor=actor,created_at=now()))

def check_items(items,year):
    issues=validate(items,year)
    if issues: raise HTTPException(422,{'message':'문항 검증 실패','issues':issues})
    missing=[x['number'] for x in items if not x['subject'].strip()]
    if missing: raise HTTPException(422,{'message':'과목이 누락되었습니다. 승인 전 과목을 지정하세요.','numbers':missing})

@router.post('/import/{job_id}')
def import_job(job_id:str,admin=Depends(require_admin)):
    try:
        with engine.begin() as conn:
            job=get_job(conn,job_id,True)
            if job['status']!='APPROVED': raise HTTPException(409,'최종 승인된 작업만 등록할 수 있습니다.')
            previous=conn.execute(select(r).where(r.c.job_id==job_id)).mappings().first()
            if previous: return {'job_id':job_id,'imported':previous['question_count'],'duplicate':True}
            items=job['result']['questions']; check_items(items,job['year'])
            nums=[i['number'] for i in items]
            conflicts=conn.execute(select(q.c.number).where(q.c.year==job['year'],q.c.number.in_(nums)).order_by(q.c.number)).scalars().all()
            if conflicts: raise HTTPException(409,{'message':'기존 문제와 충돌하여 전체 등록을 취소했습니다.','numbers':conflicts})
            for item in items:
                id=f"{job['year']}-{item['number']:03}"
                conn.execute(insert(q).values(id=id,year=job['year'],number=item['number'],subject=item['subject'].strip(),question=item['question'],status='DRAFT',revision=1,source_job_id=job_id,source=item['source'],updated_at=now()))
                save_choices(conn,id,item);history(conn,fetch(conn,id),'IMPORT',admin['username'])
            conn.execute(insert(r).values(job_id=job_id,question_count=len(items),actor=admin['username'],created_at=now()))
            return {'job_id':job_id,'imported':len(items),'duplicate':False}
    except IntegrityError: raise HTTPException(409,'동시 등록 충돌: 전체 작업이 취소되었습니다. 다시 조회하세요.')
    except OperationalError as e:
        if getattr(e.orig,'args',())[0:1] in [(1205,),(1213,)]: raise HTTPException(409,'동시 등록 충돌. 다시 시도하세요.')
        raise

@router.get('/import/{job_id}')
def receipt(job_id:str):
    with engine.connect() as conn:
        row=conn.execute(select(r).where(r.c.job_id==job_id)).mappings().first()
        return {'imported':row['question_count'] if row else 0,'registered':bool(row)}

@router.get('')
def list_bank(year:int|None=Query(None,ge=1900,le=2100),subject:str='',keyword:str='',status:Literal['DRAFT','PUBLISHED','ARCHIVED']|None=None,offset:int=Query(0,ge=0),limit:int=Query(30,ge=1,le=100)):
    filters=[]
    if year is not None: filters.append(q.c.year==year)
    if subject: filters.append(q.c.subject==subject)
    if keyword: filters.append(or_(q.c.question.contains(keyword,autoescape=True),q.c.subject.contains(keyword,autoescape=True)))
    if status: filters.append(q.c.status==status)
    with engine.connect() as conn:
        total=conn.execute(select(func.count()).select_from(q).where(*filters)).scalar_one()
        items=[dict(x) for x in conn.execute(select(q).where(*filters).order_by(q.c.year.desc(),q.c.number).offset(offset).limit(limit)).mappings()]
        return {'total':total,'offset':offset,'limit':limit,'items':items}

@router.get('/facets')
def facets():
    with engine.connect() as conn:
        return {'years':list(conn.execute(select(q.c.year).distinct().order_by(q.c.year.desc())).scalars()),'subjects':list(conn.execute(select(q.c.subject).distinct().order_by(q.c.subject)).scalars())}

@router.get('/{id}')
def detail(id:str):
    with engine.connect() as conn: return fetch(conn,id)

class Edit(Question):
    revision:int=Field(ge=1)

class State(BaseModel):
    revision:int=Field(ge=1)
    status:Literal['DRAFT','PUBLISHED','ARCHIVED']

def guard(conn,id,revision):
    old=fetch(conn,id,True)
    if old['revision']!=revision: raise HTTPException(409,'다른 변경이 있습니다. 다시 조회하세요.')
    return old

@router.put('/{id}')
def edit(id:str,body:Edit,admin=Depends(require_admin)):
    with engine.begin() as conn:
        old=guard(conn,id,body.revision)
        if (body.id,body.year,body.number)!=(id,old['year'],old['number']): raise HTTPException(422,'등록된 시험연도 및 문항번호는 변경할 수 없습니다.')
        if old['status']=='ARCHIVED': raise HTTPException(409,'보관 문항은 초안으로 복구 후 수정하세요.')
        item=body.model_dump();check_items([item],old['year'])
        src=dict(old['source']);src.pop('learning_review',None)
        if src.get('type')=='canonical-package' and len(item['answer'])!=1: raise HTTPException(422,'표준 JSON은 단일 정답만 지원합니다.')
        if any(a.get('optionNo',0)>len(item['choices']) for a in src.get('assets',[])): raise HTTPException(422,'이미지 선택지를 삭제할 수 없습니다.')
        if src.get('answer_status')=='FINAL' and (item['answer']!=old['answer'] or item['choices']!=old['choices'] or item['question']!=old['question']):
            src['answer_status']='PROVISIONAL';src.pop('final_evidence',None)
        conn.execute(update(q).where(q.c.id==id).values(subject=body.subject.strip(),question=body.question,source=src,status='DRAFT',revision=old['revision']+1,updated_at=now()))
        save_choices(conn,id,item);new=fetch(conn,id);history(conn,new,'EDIT',admin['username']);return new

@router.post('/{id}/status')
def state(id:str,body:State,admin=Depends(require_admin)):
    with engine.begin() as conn:
        old=guard(conn,id,body.revision)
        if old['status']==body.status: return old
        if old['status']=='ARCHIVED' and body.status!='DRAFT': raise HTTPException(409,'보관 문항은 먼저 초안으로 복구하세요.')
        if body.status=='PUBLISHED':
            if 'draft_source_revision' in old['source']:
                job = get_job(conn, old['source_job_id'], True)
                if job['status'] != 'APPROVED':
                    raise HTTPException(409, '추출 및 검토에서 원본을 최종 승인한 후 공개하세요.')
                if job['revision'] != old['source']['draft_source_revision'] + 1:
                    approved = next((x for x in job['result']['questions']
                                     if x['number'] == old['number']), None)
                    if not approved or any(approved[k] != old[k] for k in ('question', 'choices', 'subject')):
                        raise HTTPException(409, '승인된 원본이 변경되었습니다. 문제은행의 지문, 과목, 보기를 대조해 수정하세요.')
            check_items([old],old['year'])
            from .learning_media import describe, issues
            assets=describe(conn,id); src=old['source']; review=src.get('learning_review',{})
            if src.get('assets') or src.get('visual_review') or src.get('rich_content') or assets:
                if not review.get('approved') or review.get('assets')!=assets or issues(old,[a['slot'] for a in assets]): raise HTTPException(422,'학습 콘텐츠 및 정답 노출 검토 후 공개할 수 있습니다.')
            if old['source'].get('answer_status')=='PROVISIONAL': raise HTTPException(422,'확정 정답 검증 후 공개할 수 있습니다.')
        conn.execute(update(q).where(q.c.id==id).values(status=body.status,revision=old['revision']+1,updated_at=now()))
        new=fetch(conn,id);history(conn,new,'STATUS',admin['username']);return new

@router.get('/{id}/history')
def revisions(id:str,offset:int=Query(0,ge=0)):
    with engine.connect() as conn:
        fetch(conn,id)
        return [dict(x) for x in conn.execute(select(h).where(h.c.question_id==id).order_by(h.c.revision.desc()).offset(offset).limit(30)).mappings()]


class FinalAnswer(BaseModel):
    revision:int=Field(ge=1)
    answer:list[int]=Field(min_length=1,max_length=10)
    evidence:str=Field(min_length=5,max_length=2000)

@router.post('/{id}/final-answer')
def finalize(id:str,body:FinalAnswer,admin=Depends(require_admin)):
    with engine.begin() as conn:
        old=guard(conn,id,body.revision)
        if old['status']=='ARCHIVED': raise HTTPException(409,'보관 문항은 먼저 복구하세요.')
        item={**old,'answer':body.answer};check_items([item],old['year'])
        if old['source'].get('type')=='canonical-package' and len(body.answer)!=1: raise HTTPException(422,'단일 정답 필요')
        if len(body.evidence.strip())<5: raise HTTPException(422,'확정 정답 근거 필요')
        src=dict(old['source']);src.pop('learning_review',None);src.update(answer_status='FINAL',final_evidence=body.evidence.strip())
        conn.execute(update(q).where(q.c.id==id).values(source=src,status='DRAFT',revision=old['revision']+1,updated_at=now()))
        save_choices(conn,id,item);new=fetch(conn,id);history(conn,new,'FINAL_ANSWER',admin['username']);return new
