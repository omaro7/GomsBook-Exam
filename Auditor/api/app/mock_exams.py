"""Server-authoritative examination snapshots. All mutations serialize per learner."""
import secrets
from datetime import timedelta, timezone
from uuid import uuid4
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Response, Query
from pydantic import Field
from sqlalchemy import Table, Column, String, Integer, DateTime, JSON, ForeignKey, Boolean, select, insert, update, text
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from sqlalchemy import LargeBinary
from . import learners as l, question_bank as b, learning_media as m

router=APIRouter(prefix='/v1/learner/exams',tags=['mock-exams'])
EX=Table('learner_exam',b.md,Column('id',String(36),primary_key=True),Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),nullable=False,index=True),Column('year',Integer,nullable=False),Column('scope',String(100),nullable=False),Column('mode',String(12),nullable=False),Column('status',String(12),nullable=False,index=True),Column('started_at',DateTime,nullable=False),Column('deadline',DateTime,nullable=False),Column('submitted_at',DateTime),Column('reason',String(12)),Column('revision',Integer,nullable=False),Column('result',JSON),mysql_charset='utf8mb4')
ITEM=Table('learner_exam_item',b.md,Column('exam_id',String(36),ForeignKey('learner_exam.id',ondelete='CASCADE'),primary_key=True),Column('position',Integer,primary_key=True),Column('question_id',String(64),nullable=False),Column('question_revision',Integer,nullable=False),Column('snapshot',JSON,nullable=False),Column('answer',Integer,nullable=False),Column('knowledge',JSON,nullable=False),Column('choice',Integer),Column('marked',Boolean,nullable=False),mysql_charset='utf8mb4')
MEDIA=Table('learner_exam_media',b.md,Column('exam_id',String(36),ForeignKey('learner_exam.id',ondelete='CASCADE'),primary_key=True),Column('position',Integer,primary_key=True),Column('slot',String(32),primary_key=True),Column('data',LargeBinary().with_variant(MEDIUMBLOB(),'mysql'),nullable=False),mysql_charset='utf8mb4')
CATEGORIES=['전체 과목','감리 및 사업관리','소프트웨어 공학','데이터베이스','시스템 구조','보안']

def migrate_exams(db):
    b.md.create_all(db)
    with db.begin() as c:c.execute(text("UPDATE schema_metadata SET version='0.8.0' WHERE name='auditor' AND version='0.7.0'"))
def iso(t):return t.replace(tzinfo=timezone.utc).isoformat() if t else None
def items(c,id):return c.execute(select(ITEM).where(ITEM.c.exam_id==id).order_by(ITEM.c.position)).mappings().all()
def get(c,uid,id):
    x=c.execute(select(EX).where(EX.c.id==id,EX.c.user_id==uid)).mappings().first()
    if not x:raise HTTPException(404,'시험을 찾을 수 없습니다.')
    return dict(x)
def active(c,uid):return c.execute(select(EX).where(EX.c.user_id==uid,EX.c.status=='ACTIVE')).mappings().first()
def finish(c,x,clock,reason):
    if x['status']!='ACTIVE':return dict(x)
    expired=clock>=x['deadline'];reason='TIMEOUT' if expired else reason;at=x['deadline'] if expired else clock
    result={'total':0,'correct':0,'wrong':0,'unanswered':0,'bySubject':{}}
    for row in items(c,x['id']):
        key='unanswered' if row['choice'] is None else 'correct' if row['choice']==row['answer'] else 'wrong'
        sub=result['bySubject'].setdefault(row['snapshot']['category'],{'total':0,'correct':0,'wrong':0,'unanswered':0})
        for d in (result,sub):d['total']+=1;d[key]+=1
    result['score']=round(result['correct']*100/result['total'],1) if result['total'] else 0
    values={'status':'SUBMITTED','submitted_at':at,'reason':reason,'result':result,'revision':x['revision']+1}
    c.execute(update(EX).where(EX.c.id==x['id']).values(**values))
    c.execute(insert(l.e).values(id=str(uuid4()),user_id=x['user_id'],at=at,payload={'kind':'exam','scope':x['scope'] if x['mode']=='ORDERED' else '랜덤 · '+x['scope']+' · '+str(result['total'])+'문항','total':result['total'],'correct':result['correct'],'wrong':result['wrong'],'unanswered':result['unanswered']}))
    return {**x,**values}
def settle(c,uid,clock):
    x=active(c,uid)
    if x and clock>=x['deadline']:return finish(c,x,clock,'TIMEOUT')
    return None
def expire_due(limit=100):
    """Periodic sweep, idempotent with all request-time submission paths."""
    with l.engine.connect() as c:
        due=c.execute(select(EX.c.id,EX.c.user_id).where(EX.c.status=='ACTIVE',EX.c.deadline<=l.now()).order_by(EX.c.deadline).limit(limit)).all()
    count=0
    for id,uid in due:
        with l.engine.begin() as c:
            if c.execute(select(l.u.c.id).where(l.u.c.id==uid).with_for_update()).scalar_one_or_none() is None:continue
            row=c.execute(select(EX).where(EX.c.id==id,EX.c.user_id==uid,EX.c.status=='ACTIVE')).mappings().first();clock=l.now()
            if row and row['deadline']<=clock:finish(c,row,clock,'TIMEOUT');count+=1
    return count

def guard(c,user):
    """Called under user lock. Prevent study answer disclosure in a live exam."""
    settle(c,user['id'],l.now());x=active(c,user['id'])
    if x and l.now()<x['deadline']:raise HTTPException(409,'진행 중인 모의고사를 먼저 제출하세요.')
def latest_records(c,uid):
    rows=c.execute(select(ITEM.c.snapshot,ITEM.c.choice,ITEM.c.answer,ITEM.c.question_revision,EX.c.submitted_at,b.q.c.revision).join(EX,EX.c.id==ITEM.c.exam_id).join(b.q,b.q.c.id==ITEM.c.question_id).where(EX.c.user_id==uid,EX.c.status=='SUBMITTED',b.q.c.status=='PUBLISHED').order_by(EX.c.submitted_at.desc(),EX.c.id.desc())).mappings()
    out={}
    for row in rows:
        if row['revision']!=row['question_revision']:continue
        id=row['snapshot']['questionId']
        if id not in out:out[id]={'choice':row['choice'],'correct':row['choice']==row['answer'],'submittedAt':int(row['submitted_at'].replace(tzinfo=timezone.utc).timestamp()*1000)}
    return out

def view(c,x,clock):
    out={k:x[k] for k in ('id','year','scope','mode','status','revision','reason','result')}
    out.update(started_at=iso(x['started_at']),deadline=iso(x['deadline']),submitted_at=iso(x['submitted_at']),server_now=iso(clock))
    out['items']=[]
    for r in items(c,x['id']):
        item={**r['snapshot'],'position':r['position'],'choice':r['choice'],'marked':r['marked']}
        if x['status']=='SUBMITTED':item.update(answer=r['answer'],knowledge=r['knowledge'])
        out['items'].append(item)
    return out
class Start(l.Strict):
    year:int=Field(default=2026,ge=1900,le=2100)
    scope:Literal['전체 과목','감리 및 사업관리','소프트웨어 공학','데이터베이스','시스템 구조','보안']='전체 과목'
    mode:Literal['ORDERED','RANDOM']='ORDERED'
    minutes:int=Field(ge=1,le=300)
    count:int|None=Field(default=None,ge=1,le=120)
class Patch(l.Strict):
    revision:int=Field(ge=1)
    choice:int|None=Field(default=None,ge=1,le=10)
    marked:bool|None=None

@router.post('')
def start(body:Start,user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);clock=l.now();settle(c,user['id'],clock)
        x=active(c,user['id'])
        if x:return view(c,x,clock)
        ids=c.execute(select(b.q.c.id).where(b.q.c.year==body.year,b.q.c.status=='PUBLISHED').order_by(b.q.c.number)).scalars().all();pool=[]
        for id in ids:
            try:q,assets=l.question(c,id,True)
            except HTTPException as ex:
                if ex.status_code==404:continue
                raise
            if body.scope!='전체 과목' and body.scope!=q['subject']:continue
            pool.append((q,assets))
        if not pool:raise HTTPException(422,'응시 가능한 공개 문항이 없습니다.')
        if body.mode=='RANDOM':
            if body.count is None or body.count>len(pool):raise HTTPException(422,'랜덤 문항 수를 확인하세요.')
            pool=secrets.SystemRandom().sample(pool,body.count)
        elif body.count is not None:raise HTTPException(422,'연도별 시험은 문항 수를 지정하지 않습니다.')
        if len(pool)>120:raise HTTPException(422,'한 시험 최대 120문항입니다.')
        id=str(uuid4());clock=l.now();x=dict(id=id,user_id=user['id'],year=body.year,scope=body.scope,mode=body.mode,status='ACTIVE',started_at=clock,deadline=clock+timedelta(minutes=body.minutes),submitted_at=None,reason=None,revision=1,result=None)
        c.execute(insert(EX).values(**x))
        for i,(q,assets) in enumerate(pool,1):
            snap=l.serialize(c,q,assets);snap.pop('terms',None)
            c.execute(insert(ITEM).values(exam_id=id,position=i,question_id=q['id'],question_revision=q['revision'],snapshot=snap,answer=q['answer'][0],knowledge=l.approved(c,q),choice=None,marked=False))
            for a in assets:
                raw=c.execute(select(m.media.c.data).where(m.media.c.question_id==q['id'],m.media.c.slot==a['slot'])).scalar_one()
                c.execute(insert(MEDIA).values(exam_id=id,position=i,slot=a['slot'],data=raw))
        return view(c,x,l.now())
@router.get('/current')
def current(user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);clock=l.now();settle(c,user['id'],clock);x=active(c,user['id'])
        if x is None:x=c.execute(select(EX).where(EX.c.user_id==user['id']).order_by(EX.c.started_at.desc(),EX.c.id.desc()).limit(1)).mappings().first()
        return {'exam':view(c,x,clock) if x else None}
@router.get('')
def history(limit:int=Query(50,ge=1,le=100),user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);settle(c,user['id'],l.now());rows=c.execute(select(EX).where(EX.c.user_id==user['id'],EX.c.status=='SUBMITTED').order_by(EX.c.submitted_at.desc()).limit(limit)).mappings()
        return {'items':[{**{k:x[k] for k in ('id','year','scope','mode','result','reason')},'submitted_at':iso(x['submitted_at'])} for x in rows]}
@router.get('/{id}')
def detail(id:str,user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);clock=l.now();settle(c,user['id'],clock);x=get(c,user['id'],id)
        if x['status']=='SUBMITTED':guard(c,user)
        return view(c,x,clock)
@router.put('/{id}/items/{position}')
def patch(id:str,position:int,body:Patch,user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);clock=l.now();x=get(c,user['id'],id)
        if x['status']!='ACTIVE':
            guard(c,user);return view(c,x,clock)
        if clock>=x['deadline']:return view(c,finish(c,x,clock,'TIMEOUT'),clock)
        if x['revision']!=body.revision:raise HTTPException(409,'다른 기기에서 답안이 변경되었습니다. 다시 조회하세요.')
        row=c.execute(select(ITEM).where(ITEM.c.exam_id==id,ITEM.c.position==position)).mappings().first()
        if not row:raise HTTPException(404,'시험 문항 없음')
        values=body.model_dump(exclude_unset=True,exclude={'revision'})
        if not values or ('marked' in values and values['marked'] is None):raise HTTPException(422,'변경값 오류')
        if values.get('choice') is not None and values['choice'] not in row['snapshot']['optionNos']:raise HTTPException(422,'선택지 오류')
        c.execute(update(ITEM).where(ITEM.c.exam_id==id,ITEM.c.position==position).values(**values));x['revision']+=1;c.execute(update(EX).where(EX.c.id==id).values(revision=x['revision']))
        return view(c,x,clock)
@router.post('/{id}/submit')
def submit(id:str,user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);clock=l.now();x=get(c,user['id'],id)
        if x['status']=='SUBMITTED':guard(c,user)
        return view(c,finish(c,x,clock,'MANUAL'),clock)
@router.get('/{id}/items/{position}/media/{slot}')
def image(id:str,position:int,slot:str,user=Depends(l.require_learner)):
    with l.engine.begin() as c:
        l.lock_user(c,user);settle(c,user['id'],l.now());x=get(c,user['id'],id)
        if x['status']=='SUBMITTED':guard(c,user)
        raw=c.execute(select(MEDIA.c.data).where(MEDIA.c.exam_id==id,MEDIA.c.position==position,MEDIA.c.slot==slot)).scalar_one_or_none()
        if raw is None:raise HTTPException(404,'시험 이미지 없음')
        return Response(content=raw,media_type='image/png',headers={'X-Content-Type-Options':'nosniff','Cache-Control':'no-store'})
