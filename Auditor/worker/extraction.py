"""Deterministic extraction of text PDFs and row-oriented XLSX; no answer guessing."""
import re
import io
import json
import sys
from pathlib import Path
from pypdf import PdfReader
from openpyxl import load_workbook

CIRCLED = '①②③④⑤⑥⑦⑧⑨⑩'
Q = re.compile(r'^\s*(?:문제\s*)?(\d{1,4})\s*[.．]\s*(.+)$')
OPT = re.compile(r'([①②③④⑤⑥⑦⑧⑨⑩]|(?<!\S)\([1-9]\d?\))\s*')
KEY = re.compile(r'(?:^|\s)(\d{1,4})\s*[:=.]\s*([①②③④⑤⑥⑦⑧⑨⑩1-9](?:\s*[,/]\s*[①②③④⑤⑥⑦⑧⑨⑩1-9])*)(?=\s|$)')

def answer_numbers(value):
    s = str(value or '').strip().translate(str.maketrans({c:str(i+1) for i,c in enumerate(CIRCLED)}))
    if not re.fullmatch(r'\d+(?:\s*[,/; ]\s*\d+)*',s): return []
    return sorted(set(map(int,re.findall(r'\d+',s))))

def draft(year, number, filename, **loc):
    return dict(id=f'{year}-{number:03}',year=year,number=number,subject='',question='',choices=[],answer=[],source={'file':filename,**loc})

def pdf_pages(data):
    reader=PdfReader(io.BytesIO(data))
    if reader.is_encrypted: raise ValueError('암호화 PDF는 지원하지 않습니다.')
    if len(reader.pages)>250: raise ValueError('PDF 최대 250페이지')
    for i,page in enumerate(reader.pages,1):
        yield i,page.extract_text() or '', bool(page.images)

def pdf_questions(data, name, year):
    items=[]; warnings=[]; current=None; choice=None; page_info=[]
    for page,raw,images in pdf_pages(data):
        page_info.append({'page':page,'text_chars':len(raw.strip()),'has_images':images})
        if not raw.strip(): warnings.append(f'PAGE_{page}_NO_TEXT: 스캔 또는 텍스트 추출 실패')
        if images: warnings.append(f'PAGE_{page}_IMAGES: 원본 이미지/표를 직접 확인하세요')
        for line in raw.splitlines():
            line=line.strip()
            if not line: continue
            m=Q.match(line)
            if m:
                current=draft(year,int(m[1]),name,page=page,end_page=page);items.append(current);choice=None; line=m[2]
            if current is None: continue
            current['source']['end_page']=page
            if line.startswith(('정답:', '정답 :')):
                current['answer']=answer_numbers(line.split(':',1)[1]);continue
            marks=list(OPT.finditer(line))
            def append(s):
                if not s.strip(): return
                if choice is None: current['question']=(current['question']+' '+s.strip()).strip()
                else: choice['text']=(choice['text']+' '+s.strip()).strip()
            if not marks: append(line);continue
            append(line[:marks[0].start()])
            for j,mark in enumerate(marks):
                token=mark[1];n=CIRCLED.index(token)+1 if token in CIRCLED else int(token[1:-1]);choice={'number':n,'text':''};current['choices'].append(choice)
                append(line[mark.end():marks[j+1].start() if j+1<len(marks) else len(line)])
    return items,warnings,page_info

def norm(v): return re.sub(r'[\s_\-]+','',str(v or '')).lower()
def cell(v): return '' if v is None else str(v).strip()
ALIASES={'number':['number','문제번호','번호','문항번호'],'question':['question','문제','문제내용','질문'],'answer':['answer','정답','정답번호'],'subject':['subject','과목','영역']}
def headers(row):
    h={}
    for i,v in enumerate(row):
        key=norm(v)
        for k,values in ALIASES.items():
            if key in values: h[k]=i
        for n in range(1,11):
            if key in (f'choice{n}',f'선택지{n}',f'보기{n}',CIRCLED[n-1]): h[f'choice{n}']=i
    return h

def xlsx_rows(data):
    book=load_workbook(io.BytesIO(data),read_only=True,data_only=True,keep_links=False)
    try:
        if len(book.worksheets)>30: raise ValueError('Excel 최대 30개 시트')
        for sheet in book.worksheets:
            if sheet.max_row and sheet.max_row>10001 or sheet.max_column and sheet.max_column>100: raise ValueError('Excel 시트 최대 10000 데이터행, 100열')
            rows=sheet.iter_rows(min_row=1,max_col=min(sheet.max_column or 100,100),values_only=True)
            h=headers(next(rows,()))
            yield sheet.title,h,rows
    finally: book.close()

def excel_questions(data,name,year):
    items=[];warnings=[];keys={};matched=False
    for title,h,rows in xlsx_rows(data):
        if 'number' not in h or ('question' not in h and 'answer' not in h):
            warnings.append(f'SHEET_SKIPPED: {title} (헤더 미인식)');continue
        matched=True
        for rowno,row in enumerate(rows,2):
            if rowno>10001: raise ValueError('Excel 최대 10000 데이터행')
            if not any(v is not None for v in row): continue
            get=lambda k: row[h[k]] if k in h else None
            try: n=int(cell(get('number')));assert 1<=n<=9999
            except (ValueError,AssertionError): warnings.append(f'{title}:{rowno} 문제번호 오류');continue
            if 'question' not in h:
                add_key(keys,n,answer_numbers(get('answer')),warnings);continue
            q=draft(year,n,name,sheet=title,row=rowno);q['question']=cell(get('question'));q['subject']=cell(get('subject'));q['answer']=answer_numbers(get('answer'))
            q['choices']=[{'number':i,'text':cell(get(f'choice{i}'))} for i in range(1,11) if cell(get(f'choice{i}'))];items.append(q)
    if not matched: warnings.append('NO_RECOGNIZED_HEADER')
    return items,warnings,[],keys

def add_key(keys,n,a,warnings):
    if not a: warnings.append(f'ANSWER_INVALID: {n}');return
    if n in keys and keys[n]!=a: warnings.append(f'ANSWER_CONFLICT: {n}');keys[n]=[]
    else: keys[n]=a

def external_keys(data,name,warnings):
    keys={}
    if name.lower().endswith('.pdf'):
        for page,raw,_ in pdf_pages(data):
            if not raw.strip(): warnings.append(f'ANSWER_PAGE_{page}_NO_TEXT')
            for line in raw.splitlines():
                for m in KEY.finditer(line): add_key(keys,int(m[1]),answer_numbers(m[2]),warnings)
    else:
        for title,h,rows in xlsx_rows(data):
            if 'number' not in h or 'answer' not in h: continue
            for rowno,row in enumerate(rows,2):
                if rowno>10001: raise ValueError('Excel 최대 10000 데이터행')
                try: n=int(cell(row[h['number']]))
                except ValueError: continue
                add_key(keys,n,answer_numbers(row[h['answer']]),warnings)
    if not keys: warnings.append('ANSWER_KEY_NOT_RECOGNIZED')
    return keys

def extract(data,name,year,key_data=None,key_name=None):
    if name.lower().endswith('.pdf'):
        from auditor_2026 import extract_profile
        profile_result=extract_profile(data,name,year)
        items,warnings,pages=profile_result if profile_result is not None else pdf_questions(data,name,year)
        keys={}
    else: items,warnings,pages,keys=excel_questions(data,name,year)
    if key_data:
        for n,a in external_keys(key_data,key_name,warnings).items():
            if not a: keys[n]=[]
            else: add_key(keys,n,a,warnings)
    found={q['number'] for q in items}
    for q in items:
        if q['number'] in keys:
            a=keys[q['number']]
            if not a or q['answer'] and q['answer']!=a:
                warnings.append(f'ANSWER_CONFLICT: {q["number"]}');q['answer']=[]
            else: q['answer']=a
    for n in sorted(set(keys)-found): warnings.append(f'ANSWER_WITHOUT_QUESTION: {n}')
    if not items: warnings.append('NO_QUESTIONS')
    if len(items)>2000: raise ValueError('한 작업 최대 2000문항')
    return {'questions':items,'warnings':warnings[:500],'pages':pages,'answer_file':key_name,**({'profile':'AUDITOR_2026_A_BOLD','expected_count':120} if items and items[0].get('source',{}).get('profile')=='AUDITOR_2026_A_BOLD' else {})}

if __name__=='__main__':
    source,name,year,target,*answer=sys.argv[1:]
    result=extract(Path(source).read_bytes(),name,int(year),Path(answer[0]).read_bytes() if answer else None,answer[1] if answer else None)
    Path(target).write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
