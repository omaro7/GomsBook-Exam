"""Public image practice for the explicitly selected local exam collection."""
import json, re, hashlib
from io import BytesIO
from PIL import Image
from fastapi.responses import Response
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import text
from .learners import engine

router = APIRouter(prefix="/practice")
sources = json.loads(Path(__file__).with_name("practice_sources.json").read_text())


# Keep the complete paper out of study until every item has a registered key.
def ready_2015(conn):
    numbers = conn.execute(text("""
        SELECT DISTINCT q.number
        FROM bank_question q JOIN extraction_job j ON j.id=q.source_job_id
        JOIN bank_choice c ON c.question_id=q.id AND c.is_correct=1
        WHERE q.year=2015 AND j.source_sha=:sha AND q.status!='ARCHIVED'
          AND (j.status='APPROVED' OR JSON_CONTAINS_PATH(q.source,'one','$.draft_source_revision'))
          AND JSON_UNQUOTE(JSON_EXTRACT(q.source,'$.answer_status')) IN ('FINAL','PROVISIONAL')
    """),dict(sha=sources.get('2015'))).scalars()
    return set(numbers)==set(range(1,121))

def study_years(conn):
    return sorted((int(y) for y in sources if y!='2015' or ready_2015(conn)),reverse=True)

@router.get('/years')
def years():
    with engine.connect() as conn:
        return study_years(conn)

def rows(year, with_text=False):
    sha = sources.get(str(year))
    if not sha:
        raise HTTPException(404)
    with engine.connect() as conn:
        if year == 2015 and not ready_2015(conn):
            raise HTTPException(404)
        data = conn.execute(text("""
            SELECT q.number, q.subject, JSON_UNQUOTE(JSON_EXTRACT(q.source,'$.answer_status')),
                   c.number, c.is_correct, q.question, c.text,
                   JSON_EXTRACT(q.source,'$.page'), JSON_EXTRACT(q.source,'$.visual_review')
            FROM bank_question q JOIN extraction_job j ON j.id=q.source_job_id
            JOIN bank_choice c ON c.question_id=q.id
            WHERE q.year=:year AND j.source_sha=:sha AND q.status!='ARCHIVED'
              AND (JSON_CONTAINS_PATH(q.source,'one','$.draft_source_revision') OR (q.year=2015 AND j.status='APPROVED'))
            ORDER BY q.number,c.number
        """),dict(year=year,sha=sha))
        items = {}
        for n,subject,status,option,correct,stem,label,page,visual in data:
            item = items.setdefault(n,dict(subject=subject,select_all=bool(re.search(r"개선택|모두고르|2선택|두개|2개고르","".join(stem.split()))),status=status,options=[],answers=[]))
            if with_text:
                item.update(stem=stem, page=int(page) if str(page).isdigit() else None,
                            visual=str(visual).lower() in ('true','1'))
                item.setdefault('labels',[]).append(label)
            item["options"].append(option)
            if correct:
                item["answers"].append(option)
        return items

def multiple(q):
    return q.get("select_all") and 1 < len(q["answers"]) < len(q["options"])

@router.get("/")
def page():
    return FileResponse(Path(__file__).with_name("practice.html"))

def study_text(year, number, item):
    stem=item['stem'].strip()
    labels=[label.strip() for label in item['labels']]
    content=' '.join([stem,*labels])
    # Prevent printed answer keys or editing annotations from reaching the reader.
    if re.search(r'(?:정답|가답안|답안|해설)\s*[:：]|정답\s*[①-⑩]|[✔✓☑]',content):
        return dict(imageFirst=True,stem='',labels=[],page=item['page'],code=False)
    code=bool(re.search(r'\b(?:SELECT\b.+?\bFROM|public static|printf|System\.out|def \w+\(|class \w+\s*\{)|[{};]\s*$',content,re.I))
    incomplete=any(not label or re.search(r'\[(?:그림|이미지|선택지|원문|수동)|�|□|[①-⑩]',label) for label in labels)
    complex_stem=bool(re.search(r'그림|도표|다이어그램|다음\s*(?:표|조건|자료|사례|예시|코드|상황|보기|설명|내용)|아래|다음과\s*같|수식|[{}∑√∫≤≥→]|\d+\s*[×÷=]|\(\s*\)|[①-⑩]|�',stem))
    simple=stem.endswith('?') and len(stem)>10 and not stem.startswith('?') and not complex_stem
    # Earlier imports carry a paper-wide review flag; favour the image for ambiguous items.
    fallback=code or incomplete or not simple or year in (2004,2005,2010,2025) or (year==2026 and item['visual'])
    if year==2026 and number==1:
        stem=stem.replace('」에\n서','」에서')
    cards=not incomplete and len(set(labels))==len(labels) and not any(
        re.search(r'이미지|그림 선택지|원본 참조|^보기\s*\d+$|^선택지\s*\d+$|[{};]|\bSELECT\b',v,re.I) for v in labels)
    return dict(imageFirst=fallback or not cards,stem=stem,labels=labels,page=item['page'],code=code,
                cards=cards and (not fallback or (year>=2011 and year!=2025 and max(map(len,labels))<=110)))

layouts = json.loads(Path(__file__).with_name("reader_layout.json").read_text(encoding="utf8"))

def matched_layout(year, number, q):
    entry = layouts.get(f"{year}-{number}", {})
    digest = hashlib.sha256('\0'.join([q['stem'], *q['labels']]).encode()).hexdigest()
    return entry if entry.get('sig') == digest else {}

def reader_text(year, number, item):
    q = study_text(year, number, item)
    entry = matched_layout(year, number, q)
    if entry:
        q.update(imageFirst=entry['image'], cards=entry['cards'], figure=bool(entry.get('box')),
                 displayStem=entry.get('text'), displayLabels=entry.get('options'),
                 material=entry.get('material'), materialType=entry.get('style'),
                 optionTypes=entry.get('styles', []), choiceFigures=bool(entry.get('choiceBoxes')))
    return q

@router.get("/{year}/{number}/figure")
def figure(year:int, number:int, choice:int=0):
    item = rows(year, with_text=True).get(number)
    if not item:
        raise HTTPException(404)
    layout = matched_layout(year, number, study_text(year, number, item))
    choices = layout.get('choiceBoxes', [])
    if not 0 <= choice <= len(choices):
        raise HTTPException(404)
    box = choices[choice-1] if choice else layout.get('box')
    path = Path("/learning") / sources[str(year)] / f"{number}-0.png"
    if not box or not path.is_file():
        raise HTTPException(404)
    with Image.open(path) as im:
        x, top, right, bottom = box
        if not (0 <= x < right <= im.width and 0 <= top < bottom <= im.height):
            raise HTTPException(404)
        buf = BytesIO()
        im.crop(tuple(box)).save(buf, format='PNG')
        return Response(buf.getvalue(), media_type='image/png')

@router.get("/{year:int}")
def catalog(year:int):
    return [dict(number=n,count=len(q["answers"]) if multiple(q) else 1,subject=q["subject"],status=q["status"],options=q["options"],**reader_text(year,n,q))
            for n,q in rows(year,with_text=True).items()]

@router.get("/{year}/{number}/image")
def image(year:int,number:int):
    if number not in rows(year):
        raise HTTPException(404)
    path = Path("/learning") / sources[str(year)] / f"{number}-0.png"
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path,media_type="image/png")

# Keep imported explanations out of the question catalogue and exam payload.
v17 = json.loads(Path(__file__).with_name('study_2026_v17.json').read_text(encoding='utf8'))

def supplement(year, number, view, answers):
    source = v17.get(str(number)) if year == 2026 else None
    if not source or answers != [source['answer']]:
        return None
    if matched_layout(year,number,view).get('sig') != source['sig']:
        return None
    return dict(number=number, explanation=source['explanation'], terms=source['terms'])

@router.get("/{year}/{number}/answer")
def answer(year:int,number:int,choice:str):
    q = rows(year,with_text=True).get(number)
    if not re.fullmatch(r"[0-9]{1,2}(,[0-9]{1,2}){0,9}",choice):
        raise HTTPException(422)
    chosen = set(map(int,choice.split(",")))
    if not q or not chosen.issubset(q["options"]) or len(chosen)!=(len(q["answers"]) if multiple(q) else 1):
        raise HTTPException(404)
    return dict(correct=chosen.issubset(q["answers"]),answers=q["answers"],
                supplement=supplement(year,number,study_text(year,number,q),q['answers']))
