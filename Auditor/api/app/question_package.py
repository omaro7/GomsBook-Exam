"""Bounded administrator-only import of the canonical question JSON and PNG assets."""
import hashlib, io, json, re, uuid, zipfile
from pathlib import PurePosixPath
from typing import Literal
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from PIL import Image
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from .admin_auth import require_admin
from . import extractions as e

router=APIRouter(prefix='/v1/extractions',tags=['question-package'],dependencies=[Depends(require_admin)])
MAX=10*1024*1024
MAX_EXPANDED=50*1024*1024
class Asset(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    type:Literal['SOURCE_PREVIEW','OPTION_IMAGE','QUESTION_IMAGE']
    path:str=Field(max_length=180,pattern=r'^assets/[A-Za-z0-9_-]+\.png$')
    sourcePage:int=Field(ge=1,le=250)
    optionNo:int|None=Field(default=None,ge=1,le=10)
    adminOnly:bool
    containsAnswerMark:bool
class Canonical(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    questionId:str=Field(max_length=64)
    year:int=Field(ge=1900,le=2100)
    examType:Literal['A']  # existing year/number unique key; no B silently colliding
    category:str=Field(min_length=1,max_length=255)
    questionNo:int=Field(ge=1,le=9999)
    question:str=Field(min_length=1,max_length=50000)
    options:list[str]=Field(min_length=2,max_length=10)
    answer:int=Field(ge=1,le=10)
    answerStatus:Literal['PROVISIONAL','FINAL']
    sourcePage:int=Field(ge=1,le=250)
    assets:list[Asset]=Field(max_length=20)

def fail(msg): raise HTTPException(422,msg)
def members(z):
    infos=z.infolist()
    if len(infos)>1000 or sum(i.file_size for i in infos)>MAX_EXPANDED: fail('ZIP expanded size or member count exceeds limit')
    names=set()
    for i in infos:
        n=i.filename;p=PurePosixPath(n)
        if n in names or '\\' in n or ':' in n or p.is_absolute() or '..' in p.parts or (i.external_attr>>16)&0o170000==0o120000 or i.flag_bits&1: fail('Unsafe ZIP member')
        names.add(n)
    return names

def image_check(data):
    if len(data)>4*1024*1024: fail('PNG exceeds 4MiB')
    try:
        with Image.open(io.BytesIO(data)) as im:
            if im.format!='PNG' or im.width*im.height>12_000_000 or getattr(im,'n_frames',1)!=1: fail('Invalid PNG format or dimensions')
            im.verify()
        with Image.open(io.BytesIO(data)) as im: im.load()
    except HTTPException: raise
    except Exception: fail('Invalid PNG')

def parse_package(raw,name):
    z=None
    try:
        if name.lower().endswith('.zip'):
            z=zipfile.ZipFile(io.BytesIO(raw)); names=members(z)
            manifests=[n for n in names if re.fullmatch(r'Auditor-\d{4}-A-Questions\.json|questions\.json',n,re.I)]
            if len(manifests)!=1: fail('Exactly one root question JSON is required')
            payload=z.read(manifests[0])
        elif name.lower().endswith('.json'): payload=raw;names=set()
        else: fail('JSON / ZIP only')
        if len(payload)>5*1024*1024: fail('JSON exceeds 5MiB')
        values=json.loads(payload.decode('utf-8-sig'))
        if not isinstance(values,list) or not 1<=len(values)<=2000: fail('Question array required (1–2000)')
        rows=[Canonical.model_validate(x) for x in values];years={x.year for x in rows};ids=set();paths=set();items=[]
        if len(years)!=1: fail('One exam year per package')
        year=rows[0].year
        for x in rows:
            expected=f'AUDITOR-{x.year}-A-{x.questionNo:03}'
            if x.questionId!=expected or expected in ids: fail('Invalid or duplicate questionId')
            ids.add(expected)
            if x.answer>len(x.options) or not x.category.strip(): fail('Invalid answer or category')
            option_assets=set();assets=[]
            for a in x.assets:
                if not a.path.startswith('assets/'+expected+'-') or a.path in paths or a.sourcePage!=x.sourcePage: fail('Invalid asset association')
                if a.type=='OPTION_IMAGE':
                    if a.optionNo is None or a.optionNo>len(x.options) or a.optionNo in option_assets: fail('Invalid option image number')
                    option_assets.add(a.optionNo)
                elif a.optionNo is not None: fail('Unexpected option number')
                if not z or a.path not in names: fail('Referenced image missing; upload the ZIP package')
                image_check(z.read(a.path));paths.add(a.path)
                # Import never makes any asset publicly accessible, regardless of submitted flags.
                assets.append({**a.model_dump(exclude_none=True),'adminOnly':True})
            for i,s in enumerate(x.options,1):
                if re.fullmatch(r'\[그림 선택지 \d+\]',s) and i not in option_assets: fail('Image option has no associated image')
            src={'file':name,'type':'canonical-package','question_id':expected,'exam_type':'A','page':x.sourcePage,'answer_status':'PROVISIONAL','declared_answer_status':x.answerStatus,'original_answer':[x.answer],'assets':assets,'visual_review':bool(assets)}
            items.append({'id':f'{year}-{x.questionNo:03}','year':year,'number':x.questionNo,'subject':x.category,'question':x.question,'choices':[{'number':i,'text':s} for i,s in enumerate(x.options,1)],'answer':[x.answer],'source':src})
        issues=e.validate(items,year)
        if issues: raise HTTPException(422,{'message':'Question validation failed','issues':issues})
        return year,{'questions':items,'warnings':['정답은 가답안으로 등록됩니다. 이미지 원본은 관리자 전용입니다.'],'pages':[],'profile':'CANONICAL_A'}
    except (ValueError,UnicodeError,ValidationError,zipfile.BadZipFile,RuntimeError,NotImplementedError) as ex:
        fail('Invalid question package: '+str(ex)[:400])
    finally:
        if z:z.close()

@router.post('/package',status_code=201)
async def upload_package(file:UploadFile=File(...)):
    name=PurePosixPath((file.filename or '').replace('\\','/')).name
    raw=await file.read(MAX+1)
    if not raw or len(raw)>MAX: raise HTTPException(413,'Maximum 10MiB')
    if not name or len(name)>255: fail('Invalid filename')
    from starlette.concurrency import run_in_threadpool
    year,result=await run_in_threadpool(parse_package,raw,name)
    sha=hashlib.sha256(raw).hexdigest();key=hashlib.sha256(('canonical:'+sha).encode()).hexdigest();id=str(uuid.uuid4())
    with e.engine.begin() as conn:
        try:
            conn.execute(text("INSERT INTO extraction_job (id,year,filename,source_sha,source_blob,dedup_key,status,revision,result) VALUES (:id,:year,:name,:sha,:data,:key,'REVIEW_REQUIRED',0,:result)"),dict(id=id,year=year,name=name,sha=sha,data=raw,key=key,result=json.dumps(result,ensure_ascii=False)))
        except IntegrityError:
            row=conn.execute(text('SELECT id,status FROM extraction_job WHERE dedup_key=:key'),{'key':key}).mappings().first()
            if not row: raise
            return {**dict(row),'duplicate':True}
    return {'id':id,'status':'REVIEW_REQUIRED','duplicate':False}

@router.get('/{job_id}/assets/{number}/{index}')
def asset(job_id:str,number:int,index:int):
    with e.engine.connect() as conn:
        job=e.get_job(conn,job_id)
        item=next((x for x in (job.get('result') or {}).get('questions',[]) if x['number']==number),None)
        assets=(item or {}).get('source',{}).get('assets',[])
        if not 0<=index<len(assets): raise HTTPException(404,'Asset not found')
        raw=conn.execute(text('SELECT source_blob FROM extraction_job WHERE id=:id'),{'id':job_id}).scalar_one()
    with zipfile.ZipFile(io.BytesIO(raw)) as z: data=z.read(assets[index]['path'])
    return Response(data,media_type='image/png',headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
