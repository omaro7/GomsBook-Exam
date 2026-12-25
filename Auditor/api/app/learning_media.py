"""Rich question content and independently reviewed learning assets. Admin only in Stage 02-C."""
import hashlib, io, re
from typing import Literal
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Table, Column, String, ForeignKey, LargeBinary, select, delete, insert, update
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from PIL import Image
from . import question_bank as b
from .admin_auth import require_admin

router=APIRouter(prefix='/v1/admin/questions', tags=['learning-media'],dependencies=[Depends(require_admin)])
media=Table('bank_learning_asset',b.md,Column('question_id',String(64),ForeignKey('bank_question.id',ondelete='CASCADE'),primary_key=True),Column('slot',String(24),primary_key=True),Column('sha256',String(64),nullable=False),Column('data',LargeBinary().with_variant(MEDIUMBLOB(),'mysql'),nullable=False),mysql_charset='utf8mb4')

class Block(BaseModel):
    type:Literal['text','code','math','table']
    text:str=Field(default='',max_length=20000)
    language:Literal['plain','java','sql','python','javascript','typescript']= 'plain'
    rows:list[list[str]]=Field(default_factory=list,max_length=100)
    @model_validator(mode='after')
    def valid(self):
        if self.type=='table':
            if not self.rows or not 1<=len(self.rows[0])<=20 or any(len(r)!=len(self.rows[0]) or any(len(c)>2000 for c in r) for r in self.rows): raise ValueError('Invalid table dimensions')
        elif not self.text.strip() or self.rows: raise ValueError('Text required; rows only for table')
        return self
class Rich(BaseModel):
    revision:int=Field(ge=1)
    layout:Literal['BLOCKS','FULL_IMAGE']='BLOCKS'
    stem:list[Block]=Field(default_factory=list,max_length=30)
    options:dict[str,list[Block]]=Field(default_factory=dict,max_length=10)
class Review(BaseModel):
    revision:int=Field(ge=1)
    source_checked:bool
    no_answer_marks:bool
    note:str=Field(min_length=5,max_length=1000)


def describe(conn,id):
    return [dict(x) for x in conn.execute(select(media.c.slot,media.c.sha256).where(media.c.question_id==id).order_by(media.c.slot)).mappings()]
def slot_check(slot,old):
    if slot in ('question','full'): return
    if not re.fullmatch(r'option-(?:[1-9]|10)',slot) or int(slot.split('-')[1]) not in [x['number'] for x in old['choices']]: raise HTTPException(422,'Invalid media slot')
def edit_guard(conn,id,revision):
    old=b.guard(conn,id,revision)
    if old['status']=='ARCHIVED': raise HTTPException(409,'보관 문항은 먼저 초안으로 복구하세요.')
    return old

def finish(conn,old,src,actor,action):
    conn.execute(update(b.q).where(b.q.c.id==old['id']).values(source=src,status='DRAFT',revision=old['revision']+1,updated_at=b.now()))
    new=b.fetch(conn,old['id']);b.history(conn,new,action,actor);return {'question':new,'media':describe(conn,old['id'])}
def invalidate(src):
    src=dict(src);src.pop('learning_review',None);return src

def normalize_image(raw):
    if not raw or len(raw)>4*1024*1024: raise HTTPException(413,'Maximum image 4MiB')
    try:
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in ('PNG','JPEG') or im.width*im.height>12_000_000 or getattr(im,'n_frames',1)!=1: raise ValueError('unsupported image')
            im.load();out=io.BytesIO();im.convert('RGB').save(out,format='PNG');data=out.getvalue()
        if len(data)>4*1024*1024: raise ValueError('normalized PNG too large')
        return data
    except Exception as exc: raise HTTPException(422,'Invalid PNG/JPEG or dimensions') from exc

def issues(item,slots):
    rich=item['source'].get('rich_content',{});layout=rich.get('layout','BLOCKS');opts=rich.get('options',{});slots=set(slots)
    if layout=='FULL_IMAGE': return [] if 'full' in slots else ['전체 문항 학습 이미지가 필요합니다.']
    required=[]
    for c in item['choices']:
        n=c['number']
        if re.fullmatch(r'\[그림 선택지 \d+\]',c['text']) and f'option-{n}' not in slots: required.append(f'선택지 {n} 이미지 필요')
    for a in item['source'].get('assets',[]):
        if a.get('type')=='OPTION_IMAGE' and f"option-{a.get('optionNo')}" not in slots: required.append(f"선택지 {a.get('optionNo')} 이미지 필요")
        if a.get('type')=='QUESTION_IMAGE' and 'question' not in slots: required.append('문제 이미지 필요')
    # Source previews can contain arbitrary missing content; the reviewer must supply a reconstructed stem or image.
    if (item['source'].get('visual_review') or item['source'].get('assets')) and not rich.get('stem') and 'question' not in slots and not any(a.get('type')=='OPTION_IMAGE' for a in item['source'].get('assets',[])): required.append('표·그림 문항의 구조화 본문 또는 학습 이미지 필요')
    return list(dict.fromkeys(required))

@router.get('/{id}/learning')
def get_learning(id:str):
    with b.engine.connect() as conn:
        item=b.fetch(conn,id);assets=describe(conn,id)
        return {'question':item,'media':assets,'issues':issues(item,[a['slot'] for a in assets])}

@router.put('/{id}/learning')
def put_learning(id:str,body:Rich,admin=Depends(require_admin)):
    with b.engine.begin() as conn:
        old=edit_guard(conn,id,body.revision)
        if any(k not in {str(c['number']) for c in old['choices']} for k in body.options): raise HTTPException(422,'Invalid option key')
        src=invalidate(old['source']);src['rich_content']=body.model_dump(exclude={'revision'})
        return finish(conn,old,src,admin['username'],'RICH_EDIT')

@router.post('/{id}/learning/assets/{slot}')
def upload(id:str,slot:str,revision:int=Form(...),file:UploadFile=File(...),admin=Depends(require_admin)):
    data=normalize_image(file.file.read(4*1024*1024+1));sha=hashlib.sha256(data).hexdigest()
    with b.engine.begin() as conn:
        old=edit_guard(conn,id,revision);slot_check(slot,old)
        conn.execute(delete(media).where(media.c.question_id==id,media.c.slot==slot));conn.execute(insert(media).values(question_id=id,slot=slot,sha256=sha,data=data))
        return finish(conn,old,invalidate(old['source']),admin['username'],'MEDIA_UPLOAD')
@router.delete('/{id}/learning/assets/{slot}')
def remove(id:str,slot:str,revision:int,admin=Depends(require_admin)):
    with b.engine.begin() as conn:
        old=edit_guard(conn,id,revision);slot_check(slot,old)
        conn.execute(delete(media).where(media.c.question_id==id,media.c.slot==slot));return finish(conn,old,invalidate(old['source']),admin['username'],'MEDIA_DELETE')
@router.get('/{id}/learning/assets/{slot}')
def image(id:str,slot:str):
    with b.engine.connect() as conn:
        data=conn.execute(select(media.c.data).where(media.c.question_id==id,media.c.slot==slot)).scalar_one_or_none()
        if data is None: raise HTTPException(404,'Learning image not found')
        return Response(data,media_type='image/png',headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
@router.post('/{id}/learning/review')
def review(id:str,body:Review,admin=Depends(require_admin)):
    with b.engine.begin() as conn:
        old=edit_guard(conn,id,body.revision);assets=describe(conn,id);missing=issues(old,[a['slot'] for a in assets])
        if missing or not body.source_checked or not body.no_answer_marks or len(body.note.strip())<5: raise HTTPException(422,{'message':'원본 충실도 및 정답 노출 검토 필요','issues':missing})
        src=dict(old['source']);src['learning_review']={'approved':True,'actor':admin['username'],'at':b.now().isoformat(),'note':body.note.strip(),'assets':assets}
        return finish(conn,old,src,admin['username'],'MEDIA_REVIEW')
