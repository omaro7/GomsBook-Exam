"""Register local Auditor exam drafts without approving or publishing source jobs."""
import json
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone
from sqlalchemy import select, insert, text
from . import question_bank as b

YEARS = set(range(2004, 2027)) - {2015}
ACTOR = "local-draft-import"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def verify(conn, expected):
    saved = {row['id']: dict(row) for row in conn.execute(
        select(b.q).where(b.q.c.year.in_(YEARS))).mappings()}
    require(saved.keys() == expected.keys(), 'Question IDs differ')
    for row in saved.values():
        row.update(choices=[], answer=[])
    for ch in conn.execute(select(b.c).where(b.c.c.question_id.in_(
            select(b.q.c.id).where(b.q.c.year.in_(YEARS)))).order_by(b.c.c.number)).mappings():
        row = saved[ch['question_id']]
        row['choices'].append(dict(number=ch['number'], text=ch['text']))
        if ch['is_correct']:
            row['answer'].append(ch['number'])
    for key, item in expected.items():
        require(all(saved[key][k] == item[k] for k in item if k != 'updated_at'), key)
    return Counter(item['year'] for item in saved.values())


def main():
    expected, choices, history, receipts = {}, [], [], []
    with b.engine.begin() as conn:
        jobs = conn.execute(text('SELECT id,year,status,revision,source_sha,result FROM extraction_job '
                                 'WHERE year BETWEEN 2004 AND 2026 ORDER BY year FOR UPDATE')).mappings().all()
        require([j['year'] for j in jobs] == list(range(2004,2027)), 'Unexpected exam sources')
        require(not conn.execute(select(b.q.c.id).where(b.q.c.year.in_(YEARS)).limit(1)).first(),
                'Existing bank entries, nothing changed')
        stamp = b.now()
        for j in jobs:
            y = j['year']
            if y not in YEARS:
                continue
            require(j['status']=='REVIEW_REQUIRED', 'Review state changed')
            items = json.loads(j['result'])['questions']
            b.check_items(items, y)
            require(sorted(i['number'] for i in items)==list(range(1,101 if y<2010 else 121)), str(y))
            for item in items:
                key = f"{y}-{item['number']:03}"
                require(key==item['id'] and key not in expected, key)
                src = dict(item['source'], draft_source_revision=j['revision'])
                question = dict(id=key, year=y, number=item['number'], subject=item['subject'].strip(),
                                question=item['question'], source=src, status='DRAFT', revision=1,
                                source_job_id=j['id'], updated_at=stamp)
                for ch in item['choices']:
                    choices.append(dict(question_id=key, number=ch['number'], text=ch['text'],
                                        is_correct=int(ch['number'] in item['answer'])))
                expected[key] = dict(question, choices=sorted(item['choices'],key=lambda x:x['number']),
                                     answer=sorted(item['answer']))
                history.append(dict(question_id=key,revision=1,action='DRAFT_IMPORT',actor=ACTOR,
                                    created_at=stamp,snapshot=dict(expected[key],updated_at=stamp.isoformat())))
            receipts.append(dict(job_id=j['id'],question_count=len(items),actor=ACTOR,created_at=stamp))
        require(len(expected)==2520 and len(choices)==10129, 'Unexpected counts')
        out = Path('/backup') / datetime.now(timezone.utc).strftime('bank-%Y%m%dT%H%M%SZ')
        out.mkdir()
        (out/'sources.json').write_text(json.dumps([dict(j,result=json.loads(j['result'])) for j in jobs],
                                                  ensure_ascii=False),encoding='utf8')
        questions = [{k:v for k,v in item.items() if k not in ('choices','answer')}
                     for item in expected.values()]
        for table, rows in [(b.q,questions),(b.c,choices),(b.h,history),(b.r,receipts)]:
            for i in range(0,len(rows),100):
                conn.execute(insert(table),rows[i:i+100])
        verify(conn,expected)
    with b.engine.connect() as conn:
        years=verify(conn,expected)
        require(len(conn.execute(select(b.h.c.question_id).where(b.h.c.actor==ACTOR)).all())==2520,
                'History mismatch')
        require(len(conn.execute(select(b.r.c.job_id).where(b.r.c.actor==ACTOR)).all())==22,'Receipt mismatch')
    totals = dict(years=dict(years),drafts=len(expected),choices=len(choices),histories=len(history),
                  receipts=len(receipts),answers=Counter(i['source']['answer_status'] for i in expected.values()),
                  multiple=sum(len(i['answer'])>1 for i in expected.values()))
    (out/'verified.json').write_text(json.dumps(totals,indent=2))
    print(out,totals,flush=True)


if __name__ == '__main__':
    main()
