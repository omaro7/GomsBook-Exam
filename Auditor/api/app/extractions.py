import hashlib
from threading import Lock
_pdf_preview_lock=Lock()
import json
import re
import uuid
from pathlib import Path, PurePath
from fastapi.responses import FileResponse
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from .db import create_db_engine
from .admin_auth import require_admin

router=APIRouter(prefix='/v1/extractions',tags=['extraction'],dependencies=[Depends(require_admin)])
engine=create_db_engine()
MAX=10*1024*1024
META='id,year,filename,answer_filename,source_sha,status,revision,error,created_at,updated_at'

class Choice(BaseModel):
    number:int=Field(ge=1,le=10)
    text:str=Field(max_length=20000)
class Question(BaseModel):
    id:str=Field(max_length=64)
    year:int=Field(ge=1900,le=2100)
    number:int=Field(ge=1,le=9999)
    subject:str=Field(default='',max_length=255)
    question:str=Field(max_length=50000)
    choices:list[Choice]=Field(max_length=10)
    answer:list[int]=Field(max_length=10)
    source:dict=Field(default_factory=dict)
class Review(BaseModel):
    revision:int=Field(ge=0)
    questions:list[Question]=Field(max_length=2000)
class Approve(BaseModel):
    revision:int=Field(ge=0)
    confirm_source:bool=False

def validate(items,expected_year):
    issues=[];seen=set()
    for index,q in enumerate(items):
        n=q['number']; choices=q['choices']; nums=[c['number'] for c in choices]; ans=q['answer']; reasons=[]
        if not 1<=n<=9999: reasons.append('INVALID_NUMBER')
        if q['year']!=expected_year: reasons.append('YEAR_MISMATCH')
        if n in seen: reasons.append('DUPLICATE_NUMBER')
        seen.add(n)
        if not q['question'].strip(): reasons.append('EMPTY_QUESTION')
        if len(q['question'])>50000 or len(q.get('subject',''))>255 or any(len(c['text'])>20000 for c in choices): reasons.append('FIELD_TOO_LONG')
        if not 2<=len(choices)<=10 or len(set(nums))!=len(nums) or any(not c['text'].strip() for c in choices): reasons.append('INVALID_CHOICES')
        if sorted(nums)!=list(range(1,len(nums)+1)): reasons.append('NONCONTIGUOUS_CHOICES')
        if not ans or len(set(ans))!=len(ans) or not set(ans)<=set(nums): reasons.append('INVALID_ANSWER')
        if reasons: issues.append({'index':index,'number':n,'codes':reasons})
    if not items: issues.append({'index':-1,'number':0,'codes':['NO_QUESTIONS']})
    return issues

def decode(v): return json.loads(v) if isinstance(v,(str,bytes)) else v

def get_job(conn,job_id,lock=False):
    row=conn.execute(text(f'SELECT {META},result FROM extraction_job WHERE id=:id'+(' FOR UPDATE' if lock else '')),{'id':job_id}).mappings().first()
    if not row: raise HTTPException(404,'Job not found')
    out=dict(row);out['result']=decode(out['result']);return out

def check_review(job,revision):
    if job['status']!='REVIEW_REQUIRED' or job['revision']!=revision: raise HTTPException(409,'상태 또는 revision 변경됨. 다시 조회하세요.')

def restored_index(sha, folder='/restored'):
    if not re.fullmatch('[0-9a-f]{64}', sha or ''):
        return {}
    try:
        return json.loads((Path(folder) / sha / 'index.json').read_text())
    except (OSError, ValueError):
        return {}


@router.get('/{job_id}/restored/{number}/{slot}')
def restored_image(job_id: str, number: int, slot: int):
    return proof_image(job_id, number, slot, '/restored')


@router.get('/{job_id}/learning-proof/{number}/{slot}')
def learning_proof(job_id: str, number: int, slot: int):
    return proof_image(job_id, number, slot, '/learning')


def proof_image(job_id, number, slot, folder):
    with engine.connect() as conn:
        sha = conn.execute(text('SELECT source_sha FROM extraction_job WHERE id=:id'),
                           {'id': job_id}).scalar_one_or_none()
    entry = restored_index(sha, folder).get(str(number))
    if not entry or not 0 <= slot <= entry[1]:
        raise HTTPException(404, 'Image unavailable')
    path = Path(folder) / sha / f'{number}-{slot}.png'
    if not path.is_file():
        raise HTTPException(404, 'Image unavailable')
    return FileResponse(path, media_type='image/png', headers={
        'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff'})


def describe(job):
    job['proofs'] = restored_index(job.get('source_sha'), '/learning')
    job['restored'] = restored_index(job.get('source_sha'))
    if job['result'] is not None:
        job['issues']=validate(job['result']['questions'],job['year'])
        number_set={q['number'] for q in job['result']['questions'] if 1<=q['number']<=9999}
        job['number_gaps']=[n for n in range(1,max(number_set)+1) if n not in number_set][:2000] if number_set and not all(q.get('source',{}).get('type')=='manual' for q in job['result']['questions']) else []
    return job

async def read_file(file):
    name=PurePath((file.filename or '').replace('\\','/')).name
    suffix=PurePath(name).suffix.lower()
    data=await file.read(MAX+1)
    if len(name)>255 or not name or suffix not in ('.pdf','.xlsx'): raise HTTPException(400,'PDF 또는 XLSX만 지원합니다.')
    if not data or len(data)>MAX: raise HTTPException(413,'파일별 최대 10MiB')
    if suffix=='.pdf' and not data.startswith(b'%PDF-') or suffix=='.xlsx' and not data.startswith(b'PK\x03\x04'): raise HTTPException(400,'파일 형식 불일치')
    return name,data

@router.post('',status_code=202)
async def upload(year:int=Form(...,ge=1900,le=2100),file:UploadFile=File(...),answer_file:UploadFile|None=File(None)):
    name,data=await read_file(file); aname,adata=await read_file(answer_file) if answer_file else (None,None)
    sha=hashlib.sha256(data).hexdigest(); key=hashlib.sha256(f'{year}:{sha}:{hashlib.sha256(adata or b"").hexdigest()}'.encode()).hexdigest(); job_id=str(uuid.uuid4())
    with engine.begin() as conn:
        try:
            conn.execute(text('INSERT INTO extraction_job (id,year,filename,source_sha,source_blob,answer_filename,answer_blob,dedup_key) VALUES (:id,:year,:name,:sha,:data,:aname,:adata,:key)'),dict(id=job_id,year=year,name=name,sha=sha,data=data,aname=aname,adata=adata,key=key))
        except IntegrityError:
            row=conn.execute(text('SELECT id,status FROM extraction_job WHERE dedup_key=:key'),{'key':key}).mappings().first()
            if not row: raise
            return {**dict(row),'duplicate':True}
    return {'id':job_id,'status':'QUEUED','duplicate':False}

@router.post('/manual',status_code=201)
def manual(body: Question):
    item=body.model_dump();item['id']=f'{body.year}-{body.number:03}';item['source']={'type':'manual','file':'manual.json'}
    if validate([item],body.year): raise HTTPException(422,'문제, 선택지 및 정답을 확인하세요.')
    raw=json.dumps(item,ensure_ascii=False,sort_keys=True).encode();sha=hashlib.sha256(raw).hexdigest();key=hashlib.sha256(('manual:'+sha).encode()).hexdigest();job_id=str(uuid.uuid4())
    result=json.dumps({'questions':[item],'warnings':[],'pages':[]},ensure_ascii=False)
    with engine.begin() as conn:
        try:
            conn.execute(text("INSERT INTO extraction_job (id,year,filename,source_sha,source_blob,dedup_key,status,result) VALUES (:id,:year,:name,:sha,:data,:key,'REVIEW_REQUIRED',:result)"),dict(id=job_id,year=body.year,name='manual.json',sha=sha,data=raw,key=key,result=result))
        except IntegrityError:
            row=conn.execute(text('SELECT id,status FROM extraction_job WHERE dedup_key=:key'),{'key':key}).mappings().first()
            if not row: raise
            return {**dict(row),'duplicate':True}
    return {'id':job_id,'status':'REVIEW_REQUIRED','duplicate':False}

@router.get('')
def jobs(mode: str='all', offset: int=0):
    if mode not in ('all','manual','file') or offset<0: raise HTTPException(422,'Invalid filter')
    where={'all':'','manual':" WHERE filename='manual.json'",'file':" WHERE filename<>'manual.json'"}[mode]
    with engine.connect() as conn: return [dict(r) for r in conn.execute(text(f'SELECT {META} FROM extraction_job{where} ORDER BY created_at DESC LIMIT 100 OFFSET :offset'),{'offset':offset}).mappings()]

@router.get('/catalog')
def catalog():
    """List review metadata without loading original PDF blobs."""
    rows = []
    sql = text('SELECT id, year, status, revision, source_sha, result FROM extraction_job '
               'WHERE result IS NOT NULL ORDER BY year DESC, created_at DESC, id')
    with engine.connect() as conn:
        for job in conn.execute(sql).mappings():
            proofs = restored_index(job['source_sha'], '/learning')
            restored = restored_index(job['source_sha'])
            items = decode(job['result']).get('questions', [])
            issues = {i['index']: i['codes'] for i in validate(items, job['year'])}
            for index, q in enumerate(items):
                source = q.get('source') or {}
                rows.append(dict(job=job['id'], revision=job['revision'], index=index,
                                 year=job['year'], status=job['status'], number=q['number'],
                                 subject=q['subject'].strip(), question=q['question'],
                                 answer=q['answer'], provisional=source.get('answer_status') == 'PROVISIONAL',
                                 proof=proofs.get(str(q['number'])), restored=restored.get(str(q['number'])),
                                 visual=bool(source.get('visual_review')), errors=issues.get(index, [])))
    return rows


@router.get('/{job_id}')
def detail(job_id:str):
    with engine.connect() as conn: return describe(get_job(conn,job_id))

@router.get('/{job_id}/source')
def source(job_id:str,answer:bool=False):
    field='answer_blob' if answer else 'source_blob'; namefield='answer_filename' if answer else 'filename'
    with engine.connect() as conn: row=conn.execute(text(f'SELECT {field},{namefield} FROM extraction_job WHERE id=:id'),{'id':job_id}).first()
    if not row or row[0] is None: raise HTTPException(404,'Source not found')
    from urllib.parse import quote
    return Response(content=row[0],media_type='application/octet-stream',headers={'Content-Disposition':"attachment; filename*=UTF-8''"+quote(row[1],safe=''),'X-Content-Type-Options':'nosniff'})

@router.get('/{job_id}/preview/{number}')
def preview(job_id:str,number:int):
    import io
    import pypdfium2 as pdfium
    with engine.connect() as conn:
        job=get_job(conn,job_id)
        q=next((q for q in (job.get('result') or {}).get('questions',[]) if q['number']==number),None)
        if not q or q.get('source',{}).get('profile')!='AUDITOR_2026_A_BOLD': raise HTTPException(404,'Preview not available')
        blob=conn.execute(text('SELECT source_blob FROM extraction_job WHERE id=:id'),{'id':job_id}).scalar_one()
    src=q['source']
    with _pdf_preview_lock:
        return render_preview(blob,src)

def render_preview(blob,src):
    import io
    import pypdfium2 as pdfium
    doc=pdfium.PdfDocument(blob)
    try:
        p=doc[int(src['page'])-1]
        try:
            w,h=p.get_size();l,b,r,t=map(float,src['rect_pdf_points'])
            if not (0<=l<r<=w and 0<=b<t<=h and w<=1500 and h<=1500): raise HTTPException(422,'Invalid preview region')
            bitmap=p.render(scale=2,crop=(l,b,w-r,h-t))
            try:
                out=io.BytesIO();bitmap.to_pil().save(out,format='PNG')
                return Response(out.getvalue(),media_type='image/png',headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
            finally: bitmap.close()
        finally: p.close()
    finally: doc.close()

@router.put('/{job_id}/review')
def review(job_id:str,body:Review):
    with engine.begin() as conn:
        job=get_job(conn,job_id,True);check_review(job,body.revision);result=job['result'];items=[]
        # Source references are immutable for existing rows; reviewer-created rows use file-level provenance.
        originals={q['number']:q['source'] for q in result['questions']}
        if result.get('profile')=='CANONICAL_A' and sorted(q.number for q in body.questions)!=sorted(originals): raise HTTPException(422,'패키지 문항번호 변경 또는 삭제는 지원하지 않습니다.')
        for q in body.questions:
            item=q.model_dump();item['id']=f'{q.year}-{q.number:03}'
            item['source']=originals.get(q.number,{'file':job['filename']})
            if result.get('profile')=='CANONICAL_A':
                for asset in item['source'].get('assets',[]):
                    if asset.get('optionNo',0)>len(item['choices']): raise HTTPException(422,'이미지 선택지를 삭제할 수 없습니다.')
                if len(item['answer'])!=1: raise HTTPException(422,'표준 JSON은 단일 정답만 지원합니다.')
            items.append(item)
        result['questions']=items; payload=json.dumps(result,ensure_ascii=False)
        if len(payload.encode())>5*1024*1024: raise HTTPException(413,'Review exceeds 5MiB')
        conn.execute(text('UPDATE extraction_job SET result=:r,revision=revision+1 WHERE id=:id'),dict(r=payload,id=job_id))
        return describe(get_job(conn,job_id))

@router.post('/{job_id}/approve')
def approve(job_id:str,body:Approve):
    with engine.begin() as conn:
        job=get_job(conn,job_id,True);check_review(job,body.revision);issues=validate(job['result']['questions'],job['year'])
        if job['result'].get('profile')=='AUDITOR_2026_A_BOLD' and sorted(q['number'] for q in job['result']['questions'])!=list(range(1,121)): raise HTTPException(422,'2026 A형 1~120번 전체 확인이 필요합니다.')
        if issues or any(not x['subject'].strip() for x in job['result']['questions']) or not body.confirm_source: raise HTTPException(422,'문제 오류 수정, 과목 지정 및 원본 대조 확인이 필요합니다.')
        conn.execute(text("UPDATE extraction_job SET status='APPROVED',revision=revision+1 WHERE id=:id"),{'id':job_id})
        return describe(get_job(conn,job_id))

@router.post('/{job_id}/reopen')
def reopen(job_id:str,body:Approve):
    with engine.begin() as conn:
        job=get_job(conn,job_id,True)
        if job['status']!='APPROVED' or job['revision']!=body.revision: raise HTTPException(409,'상태 또는 revision 변경됨')
        if conn.execute(text('SELECT job_id FROM bank_import WHERE job_id=:id'),{'id':job_id}).first(): raise HTTPException(409,'문제은행에 등록된 작업은 다시 열 수 없습니다.')
        conn.execute(text("UPDATE extraction_job SET status='REVIEW_REQUIRED',revision=revision+1 WHERE id=:id"),{'id':job_id})
        return describe(get_job(conn,job_id))

@router.post('/{job_id}/retry')
def retry(job_id:str):
    with engine.begin() as conn:
        job=get_job(conn,job_id,True)
        if job['status']!='FAILED': raise HTTPException(409,'FAILED 작업만 재시도할 수 있습니다.')
        conn.execute(text("UPDATE extraction_job SET status='QUEUED',error=NULL,claim_token=NULL,revision=revision+1 WHERE id=:id"),{'id':job_id})
    return {'id':job_id,'status':'QUEUED'}

@router.get('/{job_id}/export')
def export(job_id:str):
    with engine.connect() as conn: job=get_job(conn,job_id)
    if job['status']!='APPROVED': raise HTTPException(409,'승인된 작업만 내보낼 수 있습니다.')
    payload=json.dumps({'schema_version':'0.2.0','job_id':job_id,'source_sha':job['source_sha'],'questions':job['result']['questions']},ensure_ascii=False,indent=2)
    return Response(payload,media_type='application/json',headers={'Content-Disposition':f'attachment; filename="auditor-{job_id}.json"'})
