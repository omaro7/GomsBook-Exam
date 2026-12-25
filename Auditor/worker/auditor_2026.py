"""2026 A-form: coordinate-aware text extraction and PDF rendering-mode answer evidence.
No answer inference; the source is a provisional answer sheet.
"""
import ctypes
import re
import pypdfium2 as pdfium
import pypdfium2.raw as raw

MARKS='①②③④'
PROFILE='AUDITOR_2026_A_BOLD'
SUBJECTS=((25,'감리 및 사업관리'),(50,'소프트웨어 공학'),(75,'데이터베이스'),(100,'시스템 구조'),(120,'보안'))

def chars(tp):
    for i in range(tp.count_chars()):
        c=chr(raw.FPDFText_GetUnicode(tp.raw,i))
        x,y=ctypes.c_double(),ctypes.c_double()
        if not raw.FPDFText_GetCharOrigin(tp.raw,i,ctypes.byref(x),ctypes.byref(y)): continue
        yield i,c,x.value,y.value

def is_profile(doc):
    if len(doc)!=25: return False
    p=doc[0];t=p.get_textpage()
    try:
        cover=re.sub(r'\s+','',t.get_text_range())
        return '제27회(2026년)' in cover and '정보시스템감리사' in cover and '문제지유형A형' in cover
    finally: t.close();p.close()

def clean(s):
    return '\n'.join(re.sub(r'[\t\u00a0 ]+',' ',l).strip() for l in s.splitlines() if l.strip())

def extract_profile(data,name,year):
    doc=pdfium.PdfDocument(data)
    try:
        if not is_profile(doc): return None
        if year!=2026: raise ValueError('2026 A형 원본과 시험연도가 일치하지 않습니다.')
        items=[];warnings=[];pages=[]
        for i in range(1,len(doc)):
            p=doc[i];tp=p.get_textpage(); w,h=p.get_size()
            try:
                cc=list(chars(tp)); anchors=[]; line=[]
                for ch in cc+[(0,'\n',0,0)]:
                    if ch[1] in '\r\n':
                        if line:
                            start=next((x for x in line if not x[1].isspace()),None)
                            text=''.join(x[1] for x in line).strip()
                            m=re.match(r'^(\d{1,3})\.\s*\S',text)
                            if start and m and (45<=start[2]<=51.5 or 305<=start[2]<=312):
                                anchors.append((int(m[1]),start[2],start[3]))
                        line=[]
                    else: line.append(ch)
                # Native image and vector objects are evidence for source comparison.
                objects=[]
                for obj in p.get_objects():
                    if obj.type in (raw.FPDF_PAGEOBJ_IMAGE,raw.FPDF_PAGEOBJ_PATH):
                        try: objects.append((obj.type,obj.get_bounds()))
                        except Exception: pass
                has_images=any(k==raw.FPDF_PAGEOBJ_IMAGE for k,_ in objects)
                pages.append({'page':i+1,'text_chars':tp.count_chars(),'has_images':has_images})
                for col in (0,1):
                    left,right=(42,296) if col==0 else (302,558)
                    aa=sorted([a for a in anchors if (a[1]>300)==bool(col)],key=lambda a:-a[2])
                    for j,(n,x,y) in enumerate(aa):
                        top=y+11;bottom=aa[j+1][2]+12 if j+1<len(aa) else 60
                        if not 1<=n<=120: raise ValueError('문제번호 형식 오류')
                        # Select markers within this question, not adjacent columns or the cover.
                        marks=[]
                        for idx,c,cx,cy in cc:
                            if c in MARKS and left<=cx<right and bottom<cy<top:
                                obj=raw.FPDFText_GetTextObject(tp.raw,idx)
                                mode=raw.FPDFTextObj_GetTextRenderMode(obj) if obj else -1
                                marks.append((MARKS.index(c)+1,cx,cy,mode))
                        # The four circled numbers must occur exactly once; fail closed otherwise.
                        nums=sorted(m[0] for m in marks)
                        if nums!=[1,2,3,4]: warnings.append(f'Q{n}: 선택지 번호 불일치 {nums}')
                        ans=sorted({m[0] for m in marks if m[3]==2}) if nums==[1,2,3,4] else []
                        if len(ans)!=1:
                            warnings.append(f'Q{n}: 굵은 선택지 단일 정답 확인 필요 {ans}');ans=[]
                        first=max((m[2] for m in marks),default=bottom)
                        # Some option numbers are vertically centered beside a code/table/image block.
                        offset={28:48,57:38,75:31}.get(n,10)
                        stem=clean(tp.get_text_bounded(left=left,bottom=first+offset,right=right,top=top))
                        stem=re.sub(r'^\s*\d{1,3}\.\s*','',stem,count=1)
                        choices=[]
                        # Group horizontally arranged markers by baseline; separate option columns.
                        rows=[]
                        for m in sorted(marks,key=lambda m:(-m[2],m[1])):
                            if not rows or abs(rows[-1][0][2]-m[2])>3: rows.append([m])
                            else: rows[-1].append(m)
                        for k,row in enumerate(rows):
                            row.sort(key=lambda m:m[1]); rowtop=max(m[2] for m in row)+offset
                            rowbottom=max(m[2] for m in rows[k+1])+offset if k+1<len(rows) else bottom
                            for z,(num,cx,cy,mode) in enumerate(row):
                                r=row[z+1][1]-2 if z+1<len(row) else right
                                s=clean(tp.get_text_bounded(left=cx-1,bottom=rowbottom,right=r,top=rowtop))
                                s=re.sub(r'^\s*'+MARKS[num-1]+r'\s*','',s,count=1)
                                choices.append({'number':num,'text':s})
                        choices.sort(key=lambda c:c['number'])
                        # Any sizeable picture/shape or unusual symbols require visual review.
                        visual=any((l<right and r>left and b<top and t>bottom and (r-l)*(t-b)>250 and r-l>8 and t-b>8) for _,(l,b,r,t) in objects)
                        if n in {10,27,28,31,33,34,38,41,42,46,47,49,50,53,54,55,56,57,59,60,61,64,69,71,75,84,92,103} or not all(c['text'] for c in choices) or any('\ue000'<=c<='\uf8ff' for c in stem+''.join(c['text'] for c in choices)): visual=True
                        if visual: warnings.append(f'Q{n}: 표·그림·수식 또는 선택지 원본 대조 필요')
                        if n==118: warnings.append('Q118: 원본 선택지 ④는 "생략"으로 표시됨; 임의 복원 금지')
                        subject=next(s for end,s in SUBJECTS if n<=end)
                        items.append(dict(id=f'2026-{n:03}',year=2026,number=n,subject=subject,question=stem,choices=choices,answer=ans,source={'file':name,'page':i+1,'end_page':i+1,'profile':PROFILE,'form':'A','answer_status':'PROVISIONAL','answer_method':'PDF_TEXT_RENDER_MODE_2','bold_choices':ans,'rect_pdf_points':[left,bottom,right,top],'visual_review':visual}))
            finally: tp.close();p.close()
        items.sort(key=lambda q:q['number'])
        if [q['number'] for q in items]!=list(range(1,121)):
            raise ValueError('2026 A형 문제번호 1~120 검증 실패; 원본 레이아웃 확인 필요')
        return items,warnings,pages
    finally: doc.close()
