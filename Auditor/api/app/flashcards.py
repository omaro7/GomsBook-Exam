"""Reviewed flashcard catalog, separate from browser learning records."""
import hashlib
import unicodedata
from typing import Literal
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Table, Column, String, Integer, Text, JSON, DateTime, ForeignKey, UniqueConstraint, select, insert, update, delete, text, or_, and_, func
from sqlalchemy.exc import IntegrityError
from . import question_bank as b, knowledge as k
from .admin_auth import require_admin
from .db import create_db_engine
engine=create_db_engine()
admin=APIRouter(prefix='/v1/admin/flashcards',tags=['flashcards-admin'],dependencies=[Depends(require_admin)])
public=APIRouter(prefix='/v1/flashcards',tags=['flashcards'])
f=Table('bank_flashcard',b.md,Column('id',String(64),primary_key=True),Column('year',Integer,nullable=False),Column('category',String(255),nullable=False),Column('term_key',String(64),nullable=False),Column('term',String(160),nullable=False),Column('english',String(160),nullable=False),Column('definition',Text,nullable=False),Column('related',JSON,nullable=False),Column('status',String(16),nullable=False),Column('revision',Integer,nullable=False),Column('actor',String(64),nullable=False),Column('updated_at',DateTime,nullable=False),UniqueConstraint('year','category','term_key',name='uq_flashcard_scope_term'),mysql_charset='utf8mb4')
l=Table('bank_flashcard_question',b.md,Column('card_id',String(64),ForeignKey('bank_flashcard.id',ondelete='CASCADE'),primary_key=True),Column('question_id',String(64),ForeignKey('bank_question.id'),primary_key=True),Column('question_revision',Integer,nullable=False),Column('knowledge_revision',Integer),mysql_charset='utf8mb4')

def migrate_flashcards(db):
    b.md.create_all(db)
    with db.begin() as c:c.execute(text("UPDATE schema_metadata SET version='0.5.0' WHERE name='auditor' AND version='0.4.0'"))

def key(name):return hashlib.sha256(' '.join(unicodedata.normalize('NFKC',name).casefold().split()).encode()).hexdigest()
class Strict(BaseModel):model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
class Content(Strict):
    term:str=Field(min_length=1,max_length=160)
    english:str=Field(default='',max_length=160)
    definition:str=Field(min_length=1,max_length=4000)
    related:list[str]=Field(default_factory=list,max_length=10)
class Create(Content):question_id:str=Field(min_length=1,max_length=64)
class Edit(Content):revision:int=Field(ge=1)
class State(Strict):
    revision:int=Field(ge=1)
    status:Literal['DRAFT','PUBLISHED','ARCHIVED']
class Link(Strict):
    revision:int=Field(ge=1)
    question_id:str=Field(min_length=1,max_length=64)
class Generate(Strict):
    year:int=Field(ge=1900,le=2100)
    category:str=Field(default='',max_length=255)

def valid_links():
    return select(l.c.card_id,b.q.c.id.label('question_id'),b.q.c.number.label('question_no')).select_from(l.join(b.q,l.c.question_id==b.q.c.id).outerjoin(k.k,k.k.c.question_id==b.q.c.id)).where(b.q.c.status=='PUBLISHED',b.q.c.revision==l.c.question_revision,or_(l.c.knowledge_revision.is_(None),and_(k.k.c.status=='APPROVED',k.k.c.question_revision==b.q.c.revision,k.k.c.revision==l.c.knowledge_revision)))
def refs(c,id):return [dict(x) for x in c.execute(valid_links().where(l.c.card_id==id).order_by(b.q.c.number)).mappings()]
def get(c,id,lock=False):
    stmt=select(f).where(f.c.id==id)
    if lock:stmt=stmt.with_for_update()
    r=c.execute(stmt).mappings().first()
    if not r:raise HTTPException(404,'암기카드를 찾을 수 없습니다.')
    return dict(r)
def admin_view(c,r):
    return {**dict(r),'questions':[dict(x) for x in c.execute(select(l,b.q.c.number,b.q.c.status.label('question_status')).join(b.q,l.c.question_id==b.q.c.id).where(l.c.card_id==r['id']).order_by(b.q.c.number)).mappings()], 'public_ready':bool(refs(c,r['id']))}
def guard(c,id,revision):
    r=get(c,id,True)
    if r['revision']!=revision:raise HTTPException(409,'카드 버전 충돌: 다시 조회하세요.')
    return r

def content_values(content):
    if any(len(x)>160 for x in content.related):raise HTTPException(422,'관련 용어는 160자 이내입니다.')
    return {**content.model_dump(include={'term','english','definition','related'}),'term_key':key(content.term)}

def add_card(c,question,values,actor):
    id='AUDITOR-FC-'+uuid4().hex
    c.execute(insert(f).values(id=id,year=question['year'],category=question['subject'],**values,status='DRAFT',revision=1,actor=actor,updated_at=b.now()));return id

def attach(c,id,question,knowledge_revision):
    old=c.execute(select(l).where(l.c.card_id==id,l.c.question_id==question['id'])).mappings().first()
    vals={'question_revision':question['revision'],'knowledge_revision':knowledge_revision}
    if old:
        if all(old[x]==v for x,v in vals.items()):return False
        c.execute(update(l).where(l.c.card_id==id,l.c.question_id==question['id']).values(**vals))
    else:c.execute(insert(l).values(card_id=id,question_id=question['id'],**vals))
    return True

@admin.get('')
def listing(year:int|None=None,category:str='',keyword:str=Query('',max_length=160),offset:int=Query(0,ge=0),limit:int=Query(50,ge=1,le=200)):
    where=[]
    if year is not None:where.append(f.c.year==year)
    if category:where.append(f.c.category==category)
    if keyword:where.append(or_(f.c.term.contains(keyword,autoescape=True),f.c.english.contains(keyword,autoescape=True)))
    with engine.connect() as c:
        total=c.execute(select(func.count()).select_from(f).where(*where)).scalar_one()
        return {'total':total,'items':[admin_view(c,r) for r in c.execute(select(f).where(*where).order_by(f.c.year.desc(),f.c.category,f.c.term,f.c.id).offset(offset).limit(limit)).mappings()]}

@admin.post('/generate')
def generate(body:Generate,user=Depends(require_admin)):
    created=linked=unchanged=conflicts=0
    try:
        with engine.begin() as c:
            stmt=select(b.q.c.id).join(k.k,b.q.c.id==k.k.c.question_id).where(b.q.c.year==body.year,b.q.c.status!='ARCHIVED',k.k.c.status=='APPROVED',k.k.c.question_revision==b.q.c.revision)
            if body.category:stmt=stmt.where(b.q.c.subject==body.category)
            ids=c.execute(stmt.order_by(b.q.c.id)).scalars().all()
            for qid in ids:
                question=b.fetch(c,qid,True);rec=k.row(c,qid)
                if question['status']=='ARCHIVED' or not rec or rec['status']!='APPROVED' or rec['question_revision']!=question['revision']:continue
                for term in c.execute(select(k.t).where(k.t.c.question_id==qid).order_by(k.t.c.term_key)).mappings().all():
                    values=content_values(Content(term=term['name'],english=term['english'],definition=term['definition'],related=term['related']))
                    old=c.execute(select(f).where(f.c.year==question['year'],f.c.category==question['subject'],f.c.term_key==values['term_key']).with_for_update()).mappings().first()
                    if old:
                        id=old['id']
                        if old['status']=='ARCHIVED':unchanged+=1;continue
                        # Never silently attach a different definition or overwrite a reviewed card.
                        if any(old[x]!=values[x] for x in ('definition','english','related')):conflicts+=1;continue
                    else:id=add_card(c,question,values,user['username']);created+=1
                    if attach(c,id,question,rec['revision']):
                        linked+=1
                        if old:c.execute(update(f).where(f.c.id==id).values(status='DRAFT',revision=old['revision']+1,actor=user['username'],updated_at=b.now()))
                    else:unchanged+=1
        return {'created':created,'linked':linked,'unchanged':unchanged,'conflicts':conflicts}
    except IntegrityError:raise HTTPException(409,'동시 등록 또는 중복 충돌: 다시 실행하세요.')

@admin.post('')
def create(body:Create,user=Depends(require_admin)):
    try:
        with engine.begin() as c:
            question=b.fetch(c,body.question_id,True)
            if question['status']=='ARCHIVED':raise HTTPException(409,'보관 문항입니다.')
            id=add_card(c,question,content_values(body),user['username']);attach(c,id,question,None);return admin_view(c,get(c,id))
    except IntegrityError:raise HTTPException(409,'동일 연도·과목에 이미 등록된 용어입니다.')

@admin.put('/{id}')
def edit(id:str,body:Edit,user=Depends(require_admin)):
    try:
        with engine.begin() as c:
            r=guard(c,id,body.revision)
            c.execute(update(f).where(f.c.id==id).values(**content_values(body),status='DRAFT',revision=r['revision']+1,actor=user['username'],updated_at=b.now()));return admin_view(c,get(c,id))
    except IntegrityError:raise HTTPException(409,'동일 연도·과목에 이미 등록된 용어입니다.')

@admin.post('/{id}/link')
def link(id:str,body:Link,user=Depends(require_admin)):
    # Explicit administrator review of the relationship, independent of generated knowledge.
    with engine.begin() as c:
        question=b.fetch(c,body.question_id,True);r=guard(c,id,body.revision)
        if question['status']=='ARCHIVED' or question['year']!=r['year'] or question['subject']!=r['category']:raise HTTPException(409,'동일 연도·과목의 활성 문항만 연결할 수 있습니다.')
        if attach(c,id,question,None):c.execute(update(f).where(f.c.id==id).values(status='DRAFT',revision=r['revision']+1,actor=user['username'],updated_at=b.now()))
        return admin_view(c,get(c,id))

@admin.post('/{id}/status')
def status(id:str,body:State,user=Depends(require_admin)):
    with engine.begin() as c:
        r=guard(c,id,body.revision)
        if body.status=='PUBLISHED' and not refs(c,id):raise HTTPException(409,'현재 공개된 원본 문항과 유효한 연결이 필요합니다.')
        c.execute(update(f).where(f.c.id==id).values(status=body.status,revision=r['revision']+1,actor=user['username'],updated_at=b.now()));return admin_view(c,get(c,id))

@public.get('')
def catalog(year:int|None=Query(None,ge=1900,le=2100),category:str='',offset:int=Query(0,ge=0),limit:int=Query(200,ge=1,le=200)):
    eligible=valid_links().subquery();where=[f.c.status=='PUBLISHED',f.c.id.in_(select(eligible.c.card_id))]
    if year is not None:where.append(f.c.year==year)
    if category:where.append(f.c.category==category)
    with engine.connect() as c:
        total=c.execute(select(func.count()).select_from(f).where(*where)).scalar_one();out=[]
        for r in c.execute(select(f).where(*where).order_by(f.c.year.desc(),f.c.category,f.c.term,f.c.id).offset(offset).limit(limit)).mappings():
            numbers=[x['question_no'] for x in refs(c,r['id'])]
            if numbers:out.append({'id':r['id'],'revision':r['revision'],'year':r['year'],'category':r['category'],'questionNo':numbers[0],'questionNos':numbers,'term':r['term'],'english':r['english'],'definition':r['definition'],'related':r['related']})
        return {'total':total,'items':out}
