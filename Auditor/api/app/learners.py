"""Account-scoped study API. No admin session or raw PDF exposure."""
import os,re,secrets
from datetime import timedelta,timezone
from uuid import uuid4
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import Table, Column, String, Integer, Boolean, DateTime, JSON, ForeignKey, select, insert, update, delete, text
from sqlalchemy.exc import IntegrityError
from . import question_bank as b, knowledge as k, learning_media as m, flashcards as f
from .admin_auth import now,digest,password_hash,verify_password,DUMMY
from .db import create_db_engine
from . import repetition as rep
engine=create_db_engine()
router=APIRouter(prefix='/v1/learner',tags=['learner'])
COOKIE='auditor_learner_session'; PATH='/auditor/api'; TTL=8*3600
u=Table('learner_user',b.md,Column('id',String(36),primary_key=True),Column('username',String(64),unique=True,nullable=False),Column('password_hash',String(255),nullable=False),Column('failed_attempts',Integer,nullable=False),Column('locked_until',DateTime),Column('created_at',DateTime,nullable=False),mysql_charset='utf8mb4')
s=Table('learner_session',b.md,Column('token_hash',String(64),primary_key=True),Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),nullable=False),Column('expires_at',DateTime,nullable=False,index=True),mysql_charset='utf8mb4')
r=Table('learner_question_record',b.md,Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),primary_key=True),Column('question_id',String(64),ForeignKey('bank_question.id'),primary_key=True),Column('favorite',Boolean,nullable=False),Column('question_revision',Integer),Column('choice',Integer),Column('correct',Boolean),Column('updated_at',DateTime,nullable=False),mysql_charset='utf8mb4')
cr=Table('learner_card_record',b.md,Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),primary_key=True),Column('card_id',String(64),ForeignKey('bank_flashcard.id'),primary_key=True),Column('favorite',Boolean,nullable=False),Column('rating',String(8)),Column('updated_at',DateTime,nullable=False),mysql_charset='utf8mb4')
e=Table('learner_activity',b.md,Column('id',String(36),primary_key=True),Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),nullable=False,index=True),Column('at',DateTime,nullable=False),Column('payload',JSON,nullable=False),mysql_charset='utf8mb4')

def migrate_learners(db):
    b.md.create_all(db)
    with db.begin() as c:c.execute(text("UPDATE schema_metadata SET version='0.6.0' WHERE name='auditor' AND version='0.5.0'"))
def csrf(req):
    if req.method not in ('GET','HEAD','OPTIONS') and req.headers.get('X-Learner-Request')!='1':raise HTTPException(403,'Missing learner request header')
def require_learner(req:Request):
    csrf(req);token=req.cookies.get(COOKIE,'')
    if len(token)!=43:raise HTTPException(401,'학습자 로그인이 필요합니다.')
    with engine.connect() as c: user=c.execute(select(u.c.id,u.c.username).join(s,s.c.user_id==u.c.id).where(s.c.token_hash==digest(token),s.c.expires_at>now())).mappings().first()
    if not user:raise HTTPException(401,'학습자 로그인이 필요합니다.')
    expected=req.headers.get('X-Learner-Account')
    if expected is not None and expected!=user['username']:raise HTTPException(409,'계정이 변경되었습니다. 페이지를 새로고침하세요.')
    return dict(user)
class Strict(BaseModel):model_config=ConfigDict(extra='forbid')
class Credentials(Strict):
    username:str=Field(min_length=1,max_length=64)
    password:str=Field(min_length=1,max_length=256)
def secure():return os.getenv('LEARNER_COOKIE_SECURE','true').lower()!='false'
@router.post('/auth/register',status_code=201)
def register(body:Credentials,req:Request):
    csrf(req);name=body.username.strip().lower()
    if not re.fullmatch(r'[a-z0-9_.-]{4,64}',name) or len(body.password)<12:raise HTTPException(422,'아이디는 영문·숫자·_.- 4~64자, 비밀번호는 12자 이상입니다.')
    try:
        with engine.begin() as c:c.execute(insert(u).values(id=str(uuid4()),username=name,password_hash=password_hash(body.password),failed_attempts=0,created_at=now()))
    except IntegrityError:raise HTTPException(409,'사용할 수 없는 아이디입니다.')
    return {'status':'registered'}
@router.post('/auth/login')
def login(body:Credentials,req:Request,response:Response):
    csrf(req);token=None;current=now()
    with engine.begin() as c:
        user=c.execute(select(u).where(u.c.username==body.username.strip().lower()).with_for_update()).mappings().first()
        valid=verify_password(body.password,user['password_hash'] if user else DUMMY)
        if user and not (user['locked_until'] and user['locked_until']>current):
            if valid:
                c.execute(update(u).where(u.c.id==user['id']).values(failed_attempts=0,locked_until=None));c.execute(delete(s).where(s.c.expires_at<=current))
                old=req.cookies.get(COOKIE,'')
                if len(old)==43:c.execute(delete(s).where(s.c.token_hash==digest(old)))
                token=secrets.token_urlsafe(32);c.execute(insert(s).values(token_hash=digest(token),user_id=user['id'],expires_at=current+timedelta(seconds=TTL)))
            else:
                count=(0 if user['locked_until'] else user['failed_attempts'])+1;c.execute(update(u).where(u.c.id==user['id']).values(failed_attempts=count,locked_until=current+timedelta(minutes=15) if count>=5 else None))
    if not token:raise HTTPException(401,'로그인 실패. 반복 실패 시 15분 후 다시 시도하세요.')
    response.set_cookie(COOKIE,token,max_age=TTL,httponly=True,secure=secure(),samesite='strict',path=PATH)
    return {'username':user['username']}
@router.get('/auth/me')
def me(user=Depends(require_learner)):return {'username':user['username']}
@router.post('/auth/logout')
def logout(req:Request,response:Response):
    csrf(req);token=req.cookies.get(COOKIE,'')
    if req.headers.get('X-Learner-Account') and len(token)==43:
        try:require_learner(req)
        except HTTPException as ex:
            if ex.status_code!=401:raise
    if len(token)==43:
        with engine.begin() as c:c.execute(delete(s).where(s.c.token_hash==digest(token)))
    response.delete_cookie(COOKIE,path=PATH,secure=secure(),httponly=True,samesite='strict');return {'status':'ok'}

def public_id(q):return f"AUDITOR-{q['year']}-A-{q['number']:03}"
def question(conn,id,lock=False):
    q=b.fetch(conn,id,lock)
    if q['year']==2015:
        from .practice import ready_2015
        if not ready_2015(conn):raise HTTPException(404)
    if q['status']!='PUBLISHED' or q['source'].get('answer_status')=='PROVISIONAL' or len(q['answer'])!=1:raise HTTPException(404,'현재 학습 가능한 문항이 아닙니다.')
    assets=m.describe(conn,id);src=q['source'];review=src.get('learning_review',{})
    if (src.get('assets') or src.get('visual_review') or src.get('rich_content') or assets) and (not review.get('approved') or review.get('assets')!=assets or m.issues(q,[a['slot'] for a in assets])):raise HTTPException(404,'학습 콘텐츠 검토가 필요합니다.')
    return q,assets

def approved(conn,q):
    rec=k.row(conn,q['id'])
    return rec['payload'] if rec and rec['status']=='APPROVED' and rec['question_revision']==q['revision'] and rec['payload'] else {}
def serialize(conn,q,assets):
    src=q['source'];p=approved(conn,q)
    return {'id':q['id'],'questionId':public_id(q),'revision':q['revision'],'year':q['year'],'examType':'A','category':q['subject'],'questionNo':q['number'],'question':q['question'],'options':[x['text'] for x in q['choices']],'optionNos':[x['number'] for x in q['choices']],'sourcePage':src.get('page',src.get('sourcePage')),'answerStatus':src.get('answer_status','UNSPECIFIED'),'terms':p.get('terms',[]),'rich':src.get('rich_content',{'layout':'BLOCKS','stem':[],'options':{}}),'slots':[a['slot'] for a in assets]}
@router.get('/questions')
def catalog(year:int=Query(2026,ge=1900,le=2100),user=Depends(require_learner)):
    from . import mock_exams as ex
    with engine.begin() as c:
        lock_user(c,user);ex.settle(c,user['id'],now());running=ex.active(c,user['id']) is not None
        ids=c.execute(select(b.q.c.id).where(b.q.c.year==year,b.q.c.status=='PUBLISHED').order_by(b.q.c.number)).scalars().all();items=[]
        for id in ids:
            try:q,assets=question(c,id)
            except HTTPException as ex:
                if ex.status_code==404:continue
                raise
            item=serialize(c,q,assets)
            if running:item['terms']=[]
            items.append(item)
    return {'items':items,'total':len(items),'year':year}
@router.get('/questions/{id}/media/{slot}')
def image(id:str,slot:str,revision:int,user=Depends(require_learner)):
    with engine.connect() as c:
        q,assets=question(c,id)
        if q['revision']!=revision or slot not in [a['slot'] for a in assets]:raise HTTPException(404,'이미지를 찾을 수 없습니다.')
        data=c.execute(select(m.media.c.data).where(m.media.c.question_id==id,m.media.c.slot==slot)).scalar_one()
        return Response(content=data,media_type='image/png',headers={'X-Content-Type-Options':'nosniff'})
class Grade(Strict):
    revision:int=Field(ge=1)
    choice:int=Field(ge=1,le=10)
class Favorite(Strict):favorite:bool
class CardPatch(Strict):
    favorite:bool|None=None
    rating:Literal['hard','normal','easy']|None=None
    revision:int|None=Field(default=None,ge=1)

def lock_user(c,user):c.execute(select(u.c.id).where(u.c.id==user['id']).with_for_update()).scalar_one()
def put(c,t,where,keys,values,defaults):
    if c.execute(select(t).where(*where)).first():c.execute(update(t).where(*where).values(**values,updated_at=now()))
    else:c.execute(insert(t).values(**keys,**(defaults|values),updated_at=now()))
def event(c,user,payload):c.execute(insert(e).values(id=str(uuid4()),user_id=user['id'],at=now(),payload=payload))
@router.post('/questions/{id}/grade')
def grade(id:str,body:Grade,user=Depends(require_learner)):
    with engine.begin() as c:
        lock_user(c,user)
        from . import mock_exams as ex
        ex.guard(c,user);q,_=question(c,id,True)
        if q['revision']!=body.revision:raise HTTPException(409,'문제가 변경되었습니다. 다시 조회하세요.')
        if body.choice not in [x['number'] for x in q['choices']]:raise HTTPException(422,'선택지 오류')
        result={'choice':body.choice,'correct':body.choice in q['answer']};put(c,r,[r.c.user_id==user['id'],r.c.question_id==id],{'user_id':user['id'],'question_id':id},{**result,'question_revision':q['revision']},{'favorite':False});event(c,user,{'kind':'study','id':public_id(q),'correct':result['correct']})
        return {**result,'answer':q['answer'][0],'revision':q['revision']}
@router.get('/questions/{id}/explanation')
def explanation(id:str,revision:int,user=Depends(require_learner)):
    from . import mock_exams as ex
    with engine.begin() as c:
        lock_user(c,user);ex.guard(c,user);q,_=question(c,id)
        if q['revision']!=revision:raise HTTPException(409,'문제가 변경되었습니다.')
        seen=c.execute(select(r.c.choice).where(r.c.user_id==user['id'],r.c.question_id==id,r.c.question_revision==revision)).scalar_one_or_none()
        if seen is None:raise HTTPException(403,'먼저 정답 확인을 진행하세요.')
        p=approved(c,q);return {'explanation':p.get('explanation',''),'choices':p.get('choices',[]),'available':bool(p)}
@router.put('/questions/{id}/favorite')
def favorite(id:str,body:Favorite,user=Depends(require_learner)):
    with engine.begin() as c:
        lock_user(c,user);question(c,id,True);put(c,r,[r.c.user_id==user['id'],r.c.question_id==id],{'user_id':user['id'],'question_id':id},{'favorite':body.favorite},{})
    return {'favorite':body.favorite}
@router.put('/cards/{id}/record')
def card_record(id:str,body:CardPatch,user=Depends(require_learner)):
    values=body.model_dump(exclude_none=True,exclude={'revision'})
    if not values:raise HTTPException(422,'변경할 항목이 없습니다.')
    with engine.begin() as c:
        lock_user(c,user);card=f.get(c,id,True)
        if card['status']!='PUBLISHED' or not f.refs(c,id):raise HTTPException(404,'공개 카드가 아닙니다.')
        if body.revision is not None and body.revision!=card['revision']:raise HTTPException(409,'카드가 변경되었습니다. 다시 조회하세요.')
        put(c,cr,[cr.c.user_id==user['id'],cr.c.card_id==id],{'user_id':user['id'],'card_id':id},values,{'favorite':False})
        result=None
        if body.rating:
            result=rep.apply(c,user['id'],id,card['revision'],body.rating,now())
            event(c,user,{'kind':'card','id':id,'rating':body.rating})
    return {'status':'ok','schedule':result}
@router.get('/records')
def records(user=Depends(require_learner)):
    from . import mock_exams as ex
    with engine.begin() as c:
        lock_user(c,user);ex.settle(c,user['id'],now());running=ex.active(c,user['id'])
        rows=c.execute(select(r,b.q.c.year,b.q.c.number,b.q.c.revision,b.q.c.status).join(b.q,b.q.c.id==r.c.question_id).where(r.c.user_id==user['id'])).mappings().all()
        favorites=[];latest={}
        for row in rows:
            id=public_id(row)
            if row['favorite']:favorites.append(id)
            if row['status']=='PUBLISHED' and row['question_revision']==row['revision'] and row['choice'] is not None:latest[id]={'choice':row['choice'],'correct':row['correct']}
        cards={x['card_id']:{'favorite':x['favorite'],'rating':x['rating']} for x in c.execute(select(cr).where(cr.c.user_id==user['id'])).mappings()}
        events=c.execute(select(e.c.at,e.c.payload).where(e.c.user_id==user['id']).order_by(e.c.at.desc(),e.c.id.desc()).limit(5001)).mappings().all()
        return {'study':{'favorites':favorites,'records':latest},'exam':ex.latest_records(c,user['id']),'activeExam':running['id'] if running else None,'cards':cards,'history':{'events':[dict(x['payload'],at=int(x['at'].replace(tzinfo=timezone.utc).timestamp()*1000)) for x in reversed(events[:5000])],'truncated':len(events)>5000}}

@router.get('/repetition')
def repetition(user=Depends(require_learner)):
    from . import mock_exams as ex
    today=rep.local_day(now());uid=user['id']
    with engine.begin() as c:
        lock_user(c,user);ex.settle(c,uid,now())
        valid=f.valid_links().subquery()
        cards=c.execute(select(f.f.c.id,f.f.c.revision,f.f.c.term,f.f.c.category,f.f.c.year).where(f.f.c.status=='PUBLISHED',f.f.c.id.in_(select(valid.c.card_id))).order_by(f.f.c.year.desc(),f.f.c.category,f.f.c.term,f.f.c.id)).mappings().all()
        schedules={x['card_id']:x for x in c.execute(select(rep.schedule).where(rep.schedule.c.user_id==uid)).mappings()}
        items=[]
        for card in cards:
            row=schedules.get(card['id']);row=row if row and row['card_revision']==card['revision'] else None
            items.append({**dict(card),'state':('new' if row is None else 'due' if row['due_date']<=today else 'scheduled'),'due_date':row['due_date'] if row else None,'interval_days':row['interval_days'] if row else 0,'repetitions':row['repetitions'] if row else 0,'lapses':row['lapses'] if row else 0,'ease_x100':row['ease_x100'] if row else 250})
        items.sort(key=lambda x:(0 if x['state']=='due' else 1 if x['state']=='new' else 2,x['due_date'] or today,x['category'],x['term'],x['id']))
        wrong=[]
        for row in c.execute(select(r.c.question_id,r.c.question_revision,r.c.updated_at).where(r.c.user_id==uid,r.c.correct==False).order_by(r.c.updated_at,r.c.question_id)).mappings():
            try:q,_=question(c,row['question_id'])
            except HTTPException as ex:
                if ex.status_code==404:continue
                raise
            if q['revision']==row['question_revision']:wrong.append(public_id(q))
        for pid,row in ex.latest_records(c,uid).items():
            if row['choice'] is not None and not row['correct'] and pid not in wrong:wrong.append(pid)
        return {'today':today,'items':items,'wrong_ids':wrong}

@router.get('/repetition/history')
def repetition_history(limit:int=Query(100,ge=1,le=500),user=Depends(require_learner)):
    with engine.connect() as c:
        rows=c.execute(select(rep.history).where(rep.history.c.user_id==user['id']).order_by(rep.history.c.at.desc(),rep.history.c.id.desc()).limit(limit)).mappings().all()
        return {'items':[{k:v for k,v in row.items() if k!='user_id'} for row in rows]}
