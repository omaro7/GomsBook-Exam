"""Learner reports are private. Only an authenticated administrator may triage."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Table, Column, String, Integer, Text, ForeignKey, select, insert, update
from pydantic import BaseModel, Field
from typing import Literal
from time import time
from uuid import uuid4
from . import learners as l
from .practice import rows
from .admin_auth import require_admin

router=APIRouter()
reports=Table('practice_issue',l.b.md,
    Column('id',String(36),primary_key=True),
    Column('uid',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),index=True),
    Column('question',String(64),nullable=False),Column('revision',Integer,nullable=False),
    Column('category',String(30)),Column('message',Text),Column('created',Integer),
    Column('status',String(20)),Column('reply',Text),Column('actor',String(64)),Column('updated',Integer),
    Column('version',Integer,nullable=False),mysql_charset='utf8mb4')

class Report(BaseModel):
    category:Literal['본문','선택지','정답','이미지','해설·용어','기타']
    message:str=Field(min_length=2,max_length=800)

class Review(BaseModel):
    status:Literal['접수','검토 중','수정 완료','보류']
    reply:str=Field(max_length=800)
    version:int

@router.post('/v1/learner/practice/issues/{year}/{number}')
def submit(year:int,number:int,body:Report,user=Depends(l.require_learner)):
    if number not in rows(year):raise HTTPException(404)
    msg=body.message.strip()
    if len(msg)<2:raise HTTPException(422,'오류 내용을 두 글자 이상 입력하세요.')
    with l.engine.begin() as c:
        q=l.b.fetch(c,f'{year}-{number:03}',lock=True)
        prev=c.execute(select(reports.c.id).where(reports.c.uid==user['id'],reports.c.question==q['id'],
            reports.c.category==body.category,reports.c.message==msg,reports.c.status.in_(['접수','검토 중']))).first()
        if prev:return dict(message='이미 접수된 신고입니다.')
        c.execute(insert(reports).values(id=str(uuid4()),question=q['id'],uid=user['id'],category=body.category,
            message=msg,revision=q['revision'],created=int(time()),updated=int(time()),version=1,status='접수',reply=''))
    return dict(message='신고가 접수되었습니다.')

@router.get('/v1/learner/practice/issues/{year}/{number}')
def mine(year:int,number:int,user=Depends(l.require_learner)):
    with l.engine.connect() as c:
        return c.execute(select(reports.c.category,reports.c.message,reports.c.status,reports.c.reply)
            .where(reports.c.uid==user['id'],reports.c.question==f'{year}-{number:03}')
            .order_by(reports.c.updated.desc()).limit(10)).mappings().all()

@router.get('/v1/admin/practice-issues')
def listing(admin=Depends(require_admin)):
    with l.engine.connect() as c:
        return c.execute(select(*(v for v in reports.c if v.name!='uid')).order_by(reports.c.updated.desc())).mappings().all()

@router.put('/v1/admin/practice-issues/{id}')
def review(id:str,body:Review,admin=Depends(require_admin)):
    if body.status in ('수정 완료','보류') and not body.reply.strip():
        raise HTTPException(422,'수정 내용 또는 보류 사유를 입력하세요.')
    with l.engine.begin() as c:
        result=c.execute(update(reports).where(reports.c.id==id,reports.c.version==body.version).values(
            version=body.version+1,status=body.status,reply=body.reply.strip(),updated=int(time()),actor=admin['username']))
        if not result.rowcount:raise HTTPException(409,'신고 내역을 새로고침하세요.')
    return dict(ok=True)
