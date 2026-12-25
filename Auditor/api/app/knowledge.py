"""Admin-only knowledge drafts; approval is bound to the source question revision."""
import hashlib
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import Table, Column, String, Integer, DateTime, JSON, Text, ForeignKey, select, insert, update, delete, func, text
from . import question_bank as b
from .admin_auth import require_admin
from .learning_media import describe
from .db import create_db_engine
engine=create_db_engine()
router=APIRouter(prefix='/v1/admin/knowledge',tags=['knowledge'],dependencies=[Depends(require_admin)])
k=Table('bank_knowledge',b.md,Column('question_id',String(64),ForeignKey('bank_question.id'),primary_key=True),Column('revision',Integer,nullable=False),Column('question_revision',Integer,nullable=False),Column('status',String(24),nullable=False,index=True),Column('payload',JSON),Column('input_snapshot',JSON),Column('claim_token',String(36)),Column('model',String(128)),Column('error',String(500)),Column('actor',String(64),nullable=False),Column('updated_at',DateTime,nullable=False),mysql_charset='utf8mb4')
h=Table('bank_knowledge_history',b.md,Column('question_id',String(64),ForeignKey('bank_question.id'),primary_key=True),Column('revision',Integer,primary_key=True),Column('payload',JSON,nullable=False),Column('actor',String(64),nullable=False),Column('created_at',DateTime,nullable=False),mysql_charset='utf8mb4')
t=Table('bank_knowledge_term',b.md,Column('question_id',String(64),ForeignKey('bank_question.id'),primary_key=True),Column('term_key',String(160),primary_key=True),Column('name',String(160),nullable=False),Column('english',String(160),nullable=False),Column('definition',Text,nullable=False),Column('related',JSON,nullable=False),mysql_charset='utf8mb4')

def migrate_knowledge(engine):
    b.md.create_all(engine)
    with engine.begin() as conn: conn.execute(text("UPDATE schema_metadata SET version='0.4.0' WHERE name='auditor' AND version='0.3.3'"))

class Strict(BaseModel): model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
class ChoiceExplanation(Strict):
    number:int=Field(ge=1,le=10)
    explanation:str=Field(min_length=1,max_length=4000)
class Term(Strict):
    name:str=Field(min_length=1,max_length=160)
    english:str=Field(default='',max_length=160)
    definition:str=Field(min_length=1,max_length=4000)
    related:list[str]=Field(default_factory=list,max_length=10)
class Content(Strict):
    explanation:str=Field(min_length=1,max_length=10000)
    choices:list[ChoiceExplanation]=Field(min_length=2,max_length=10)
    terms:list[Term]=Field(default_factory=list,max_length=20)
class Edit(Strict):
    revision:int=Field(ge=0)
    question_revision:int=Field(ge=1)
    content:Content
class Approve(Strict):
    revision:int=Field(ge=1)
    question_revision:int=Field(ge=1)
    verified:bool
class Generate(Strict):
    ids:list[str]=Field(min_length=1,max_length=120)

def validate_content(content, question):
    nums=[x.number for x in content.choices]
    if sorted(nums)!=sorted(x['number'] for x in question['choices']): raise HTTPException(422,'선택지별 해설 번호가 원본 선택지와 일치해야 합니다.')
    keys=[x.name.casefold() for x in content.terms]
    if any(len(key)>160 for key in keys) or len(set(keys))!=len(keys): raise HTTPException(422,'중복 용어명이 있습니다.')
    if any(len(y)>160 for x in content.terms for y in x.related): raise HTTPException(422,'관련 용어는 160자 이내입니다.')

def row(conn,id): return conn.execute(select(k).where(k.c.question_id==id)).mappings().first()
def view(question, rec):
    if not rec:return {'question_id':question['id'],'question_revision':question['revision'],'revision':0,'status':'MISSING','payload':None}
    out=dict(rec);out.pop('input_snapshot',None);out.pop('claim_token',None)
    out['current_question_revision']=question['revision']
    if rec['question_revision']!=question['revision']:out['status']='STALE'
    return out

def record(conn, rec, actor):
    conn.execute(insert(h).values(question_id=rec['question_id'],revision=rec['revision'],payload={'status':rec['status'],'content':rec['payload'],'question_revision':rec['question_revision'],'model':rec['model']},actor=actor,created_at=b.now()))

@router.get('')
def listing(year:int|None=None,subject:str='',offset:int=Query(0,ge=0),limit:int=Query(30,ge=1,le=120)):
    filters=[b.q.c.status!='ARCHIVED']
    if year is not None:filters.append(b.q.c.year==year)
    if subject:filters.append(b.q.c.subject==subject)
    stmt=select(b.q.c.id,b.q.c.year,b.q.c.number,b.q.c.subject,b.q.c.question,b.q.c.revision,k.c.status.label('knowledge_status'),k.c.question_revision,k.c.error).select_from(b.q.outerjoin(k,b.q.c.id==k.c.question_id)).where(*filters)
    with engine.connect() as conn:
        total=conn.execute(select(func.count()).select_from(b.q).where(*filters)).scalar_one()
        items=[]
        for rr in conn.execute(stmt.order_by(b.q.c.year.desc(),b.q.c.number).offset(offset).limit(limit)).mappings():
            d=dict(rr);d['knowledge_status']='MISSING' if d['knowledge_status'] is None else 'STALE' if d['revision']!=d['question_revision'] else d['knowledge_status'];items.append(d)
        return {'total':total,'items':items}

@router.get('/terms')
def terms(keyword:str=Query('',max_length=160),limit:int=Query(100,ge=1,le=200)):
    stmt=select(t,b.q.c.year,b.q.c.number).select_from(t.join(k,t.c.question_id==k.c.question_id).join(b.q,t.c.question_id==b.q.c.id)).where(k.c.status=='APPROVED',k.c.question_revision==b.q.c.revision,b.q.c.status!='ARCHIVED')
    if keyword:stmt=stmt.where(t.c.name.contains(keyword,autoescape=True)|t.c.english.contains(keyword,autoescape=True))
    with engine.connect() as conn:return [dict(x) for x in conn.execute(stmt.order_by(t.c.name,t.c.question_id).limit(limit)).mappings()]

@router.post('/generate')
def generate(body:Generate,admin=Depends(require_admin)):
    queued=[];skipped=[]
    with engine.begin() as conn:
        for id in sorted(set(body.ids)):
            question=b.fetch(conn,id,True);rec=row(conn,id)
            if question['status']=='ARCHIVED' or question['source'].get('assets') or question['source'].get('visual_review') or question['source'].get('rich_content') or question['source'].get('learning_review',{}).get('assets') or describe(conn,id):
                skipped.append({'id':id,'reason':'이미지/특수 콘텐츠 또는 보관 문항: 직접 해설 작성 필요'});continue
            if rec and rec['status'] in ('QUEUED','RUNNING'):
                skipped.append({'id':id,'reason':'작업 진행 중'});continue
            if rec and rec['question_revision']==question['revision'] and rec['status'] in ('APPROVED','REVIEW_REQUIRED'):
                skipped.append({'id':id,'reason':'기존 검토 초안 또는 승인 해설 보존'});continue
            snapshot={key:question[key] for key in ('question','subject','choices','answer')};snapshot['answer_status']=question['source'].get('answer_status','UNSPECIFIED')
            values=dict(revision=(rec['revision'] if rec else 0)+1,question_revision=question['revision'],status='QUEUED',payload=None,input_snapshot=snapshot,claim_token=None,model=None,error=None,actor=admin['username'],updated_at=b.now())
            if rec:conn.execute(update(k).where(k.c.question_id==id).values(**values))
            else:conn.execute(insert(k).values(question_id=id,**values))
            conn.execute(delete(t).where(t.c.question_id==id));queued.append(id)
    return {'queued':queued,'skipped':skipped}

@router.get('/{id}')
def detail(id:str):
    with engine.connect() as conn:
        question=b.fetch(conn,id);return {'question':question,'knowledge':view(question,row(conn,id))}

@router.put('/{id}')
def edit(id:str,body:Edit,admin=Depends(require_admin)):
    with engine.begin() as conn:
        question=b.guard(conn,id,body.question_revision);rec=row(conn,id)
        if question['status']=='ARCHIVED':raise HTTPException(409,'보관 문항입니다.')
        if (rec['revision'] if rec else 0)!=body.revision:raise HTTPException(409,'해설 버전 충돌: 다시 조회하세요.')
        if rec and rec['status'] in ('QUEUED','RUNNING'):raise HTTPException(409,'생성 작업 진행 중입니다.')
        validate_content(body.content,question)
        values=dict(revision=body.revision+1,question_revision=question['revision'],status='REVIEW_REQUIRED',payload=body.content.model_dump(),input_snapshot=None,claim_token=None,model=rec['model'] if rec else None,error=None,actor=admin['username'],updated_at=b.now())
        if rec:conn.execute(update(k).where(k.c.question_id==id).values(**values))
        else:conn.execute(insert(k).values(question_id=id,**values))
        conn.execute(delete(t).where(t.c.question_id==id));new=row(conn,id);record(conn,new,admin['username']);return view(question,new)

@router.post('/{id}/approve')
def approve(id:str,body:Approve,admin=Depends(require_admin)):
    with engine.begin() as conn:
        question=b.guard(conn,id,body.question_revision);rec=row(conn,id)
        if not body.verified or question['status']=='ARCHIVED' or not rec or rec['revision']!=body.revision or rec['question_revision']!=question['revision'] or rec['status']!='REVIEW_REQUIRED':raise HTTPException(409,'현재 문항 및 해설 버전을 검토하고 확인하세요.')
        try:content=Content.model_validate(rec['payload'])
        except ValueError:raise HTTPException(422,'해설 형식이 잘못되었습니다. 직접 수정하세요.')
        validate_content(content,question)
        conn.execute(delete(t).where(t.c.question_id==id))
        for term in content.terms:conn.execute(insert(t).values(question_id=id,term_key=hashlib.sha256(term.name.casefold().encode()).hexdigest(),**term.model_dump()))
        conn.execute(update(k).where(k.c.question_id==id).values(status='APPROVED',revision=body.revision+1,actor=admin['username'],updated_at=b.now()))
        new=row(conn,id);record(conn,new,admin['username']);return view(question,new)

@router.get('/{id}/history')
def history(id:str):
    with engine.connect() as conn:return [dict(x) for x in conn.execute(select(h).where(h.c.question_id==id).order_by(h.c.revision.desc()).limit(30)).mappings()]
