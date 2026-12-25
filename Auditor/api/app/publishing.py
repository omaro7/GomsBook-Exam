"""Administrator-only, synchronous PDF export of a consistent published question snapshot."""
import io, os, threading, re
from xml.sax.saxutils import escape
from typing import Literal
from datetime import datetime
from zoneinfo import ZoneInfo
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy import select, text
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, LongTable, TableStyle, CondPageBreak
from . import learners as l, question_bank as b, learning_media as m
from .admin_auth import require_admin

router=APIRouter(prefix='/v1/admin/publishing',tags=['publishing'],dependencies=[Depends(require_admin)])
SUBJECTS=('전체 과목','감리 및 사업관리','소프트웨어 공학','데이터베이스','시스템 구조','보안')
Kind=Literal['QUESTIONS','SOLUTIONS']
FONT_PATH='/usr/share/fonts/truetype/nanum/NanumGothic.ttf'
_render_lock=threading.Lock() # ReportLab font registry / bounded per-process renderer
MAX_MEDIA=48*1024*1024

def migrate_publishing(engine):
    with engine.begin() as c:c.execute(text("UPDATE schema_metadata SET version='0.10.0' WHERE name='auditor' AND version='0.8.0'"))

def snapshot(year,subject,kind,with_media=True):
    if subject not in SUBJECTS:raise HTTPException(422,'지원하지 않는 과목입니다.')
    rows=[];size=0;excluded=0
    with b.engine.begin() as c:
        stmt=select(b.q.c.id).where(b.q.c.year==year)
        if subject!=SUBJECTS[0]:stmt=stmt.where(b.q.c.subject==subject)
        ids=c.execute(stmt.order_by(b.q.c.number)).scalars().all()
        for id in ids:
            try:q,assets=l.question(c,id,True)
            except HTTPException as ex:
                if ex.status_code!=404:raise
                excluded+=1;continue
            if len(rows)>=120:raise HTTPException(422,'한 발행 범위는 최대 120문항입니다.')
            knowledge=l.approved(c,q) if kind=='SOLUTIONS' else {}
            images={}
            if with_media:
                for a in assets:
                    data=c.execute(select(m.media.c.data).where(m.media.c.question_id==id,m.media.c.slot==a['slot'])).scalar_one()
                    size+=len(data)
                    if size>MAX_MEDIA:raise HTTPException(413,'이미지 용량이 48MiB를 초과했습니다. 과목별로 발행하세요.')
                    images[a['slot']]=data
            rows.append({'number':q['number'],'category':q['subject'],'revision':q['revision'],'question':q['question'],'choices':q['choices'],'rich':q['source'].get('rich_content',{}),'images':images,'answer':q['answer'][0] if kind=='SOLUTIONS' else None,'knowledge':knowledge,'answer_status':q['source'].get('answer_status','UNSPECIFIED')})
    return rows,excluded

def summary(rows,excluded,kind):
    return {'count':len(rows),'excluded':excluded,'approved_explanations':sum(bool(r['knowledge']) for r in rows) if kind=='SOLUTIONS' else None,'unverified_answer_status':sum(r['answer_status']!='FINAL' for r in rows),'numbers':[r['number'] for r in rows]}

def font():
    if 'AuditorKorean' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('AuditorKorean',os.getenv('AUDITOR_PDF_FONT',FONT_PATH)))
    return 'AuditorKorean'

def render(rows,year,subject,kind,excluded,issued=None,demo=False):
    # Fail rather than silently generate missing glyphs. Keep raw LaTeX as explicitly labelled text.
    f=font();face=pdfmetrics.getFont(f).face
    navy=colors.HexColor('#19334d'); muted=colors.HexColor('#52677b'); line=colors.HexColor('#d9e2eb')
    def style(name,size,leading,**kw):return ParagraphStyle(name,fontName=f,fontSize=size,leading=leading,wordWrap='CJK',splitLongWords=1,**kw)
    body=style('body',10.5,17,textColor=navy,spaceAfter=5)
    small=style('small',9,14,textColor=muted,spaceAfter=5)
    heading=style('heading',14,22,textColor=navy,spaceBefore=8,spaceAfter=9,keepWithNext=True)
    cover=style('cover',28,43,textColor=navy,spaceAfter=14)
    code=style('code',9,14,textColor=navy,backColor=colors.HexColor('#f0f4f8'),borderPadding=5,spaceAfter=8)
    cell=style('cell',9,14,textColor=navy)
    def p(value,sty=body):
        value=str(value).replace('\r\n','\n').replace('\r','\n').expandtabs(4)
        # Reject control chars and missing font characters; avoid hidden data loss.
        bad={ch for ch in value if ch!='\n' and (ord(ch)<32 or ord(ch) not in face.charWidths)}
        if bad:raise ValueError('지원하지 않는 PDF 글꼴 문자: '+', '.join(f'U+{ord(x):04X}' for x in sorted(bad)[:8]))
        safe=escape(value).replace(' ','&#160;' if sty is code else ' ').replace('\n','<br/>')
        # Some Korean fonts draw U+005C as a won sign. Use a standard font for that character.
        safe=safe.replace(chr(92), '<font name="Helvetica">'+chr(92)+'</font>')
        return Paragraph(safe,sty)
    out=io.BytesIO();doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=44,leftMargin=44,topMargin=55,bottomMargin=50,title=f'Auditor {year} {kind}',author='GomsBook')
    width=doc.width-12;story=[]
    def image(raw):
        im=Image(io.BytesIO(raw));scale=min(width/im.imageWidth,480/im.imageHeight,1);im.drawWidth=im.imageWidth*scale;im.drawHeight=im.imageHeight*scale;im.hAlign='LEFT';story.extend([im,Spacer(1,8)])
    def blocks(bs,fallback):
        if not bs:
            if fallback:story.append(p(fallback))
            return
        for block in bs:
            t=block['type']
            if t=='table':
                rs=block['rows'];n=len(rs[0]);tab=LongTable([[p(v,cell) for v in r] for r in rs],colWidths=[width/n]*n,repeatRows=1,splitByRow=1,splitInRow=1)
                tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9eff6')),('GRID',(0,0),(-1,-1),.4,line),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]));story.extend([tab,Spacer(1,8)])
            elif t=='math':story.append(p('수식 (LaTeX 원문): '+block['text'],code))
            else:story.append(p(block['text'],code if t=='code' else body))
    title='기출문제집' if kind=='QUESTIONS' else '정답 및 해설집'
    issued=issued or datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat()
    story.extend([Spacer(1,90),p('GOMSBOOK / EXAM',heading),p('정보시스템 감리사',cover),p(title,cover),p(('기능 검증용 샘플 | ' if demo else '')+f'{year}년 A형 | {subject}',heading),p(f'수록 {len(rows)}문항 · 제외 {excluded}문항',body),p(f'발행일 {issued} | 발행 엔진 v0.10.0',small),Spacer(1,24),p('공개 가능 문항 및 검토된 학습 이미지 기준. 공식 시험 원본과 별도 편집본입니다.',body)])
    if kind=='SOLUTIONS':story.append(p(f'승인 해설 {sum(bool(r["knowledge"]) for r in rows)}/{len(rows)}문항. 미승인 또는 미등록 해설은 표시하지 않습니다.',body))
    if any(r['answer_status']!='FINAL' for r in rows):story.append(p('일부 수록 문항의 공식 확정 정답 상태가 명시되지 않았습니다.',small))
    story.append(PageBreak());last=None
    for r in rows:
        if r['category']!=last:
            if last is not None:story.append(PageBreak())
            last=r['category'];story.append(p(last,heading))
        story.extend([CondPageBreak(95),p(f'{r["number"]:03d}. 문제',heading)])
        rich=r['rich'];ims=r['images']
        if rich.get('layout')=='FULL_IMAGE':image(ims['full'])
        else:
            blocks(rich.get('stem'),r['question'])
            if 'question' in ims:image(ims['question'])
            for ch in r['choices']:
                n=ch['number'];slot=f'option-{n}';ob=rich.get('options',{}).get(str(n))
                if not ob and slot not in ims:story.append(p(f'{n}) {ch["text"]}'))
                else:
                    story.append(p(f'{n})',small))
                    blocks(ob,'' if slot in ims and re.match(r'^\[그림 선택지',ch['text']) else ch['text'])
                if slot in ims:image(ims[slot])
        if kind=='SOLUTIONS':
            story.append(p(f'정답: {r["answer"]}번 ({r["answer_status"]})',heading));k=r['knowledge']
            if k:
                story.append(p(k['explanation']))
                for ch in k.get('choices',[]):story.append(p(f'{ch["number"]}번 해설: {ch["explanation"]}'))
                for term in k.get('terms',[]):story.append(p(f'용어: {term["name"]} {term.get("english", "")} - {term["definition"]}'))
            else:story.append(p('승인된 해설 없음',small))
    def page(canvas,doc):
        canvas.saveState();canvas.setFont(f,9);canvas.setFillColor(muted);canvas.drawString(44, A4[1]-31,'GomsBook EXAM  /  Auditor');canvas.drawRightString(A4[0]-44,A4[1]-31,title);canvas.setStrokeColor(line);canvas.line(44,A4[1]-39,A4[0]-44,A4[1]-39);canvas.drawString(44,29,f'{year}년 A형  |  {subject}');canvas.drawRightString(A4[0]-44,29,str(doc.page));canvas.restoreState()
    doc.build(story,onFirstPage=page,onLaterPages=page)
    return out.getvalue()

@router.get('/preview')
def preview(year:int=Query(2026,ge=1900,le=2100),subject:str=SUBJECTS[0],kind:Kind='QUESTIONS'):
    rows,excluded=snapshot(year,subject,kind,False);return summary(rows,excluded,kind)

@router.post('/pdf')
def export(year:int=Query(2026,ge=1900,le=2100),subject:str=SUBJECTS[0],kind:Kind='QUESTIONS',require_complete:bool=False):
    if not _render_lock.acquire(blocking=False):raise HTTPException(429,'다른 PDF 발행 중입니다. 완료 후 다시 요청하세요.')
    try:
        rows,excluded=snapshot(year,subject,kind)
        if not rows:raise HTTPException(422,'발행 가능한 공개 문항이 없습니다.')
        stats=summary(rows,excluded,kind)
        if require_complete and (excluded or stats['unverified_answer_status'] or (kind=='SOLUTIONS' and stats['approved_explanations']!=len(rows))):raise HTTPException(422,'미공개 문항, 확정 상태 미표시 정답 또는 미승인 해설이 있습니다.')
        try:data=render(rows,year,subject,kind,excluded)
        except (ValueError, KeyError) as exc:raise HTTPException(422,f'PDF 콘텐츠 확인 필요: {exc}') from exc
        except Exception as exc:raise HTTPException(500,'PDF 생성 실패. 서버 글꼴 및 콘텐츠를 확인하세요.') from exc
        return Response(data,media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="Auditor-{year}-A-{kind.lower()}.pdf"','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Published-Count':str(len(rows))})
    finally:_render_lock.release()
