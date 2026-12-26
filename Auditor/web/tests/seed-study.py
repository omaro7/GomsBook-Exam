"""Copy only the selected exam into the disposable study-check database."""
import json
from pathlib import Path
import subprocess as sp

sha = json.loads(Path('../api/app/practice_sources.json').read_text())['2026']
for table, condition in [
    ('extraction_job', f"source_sha='{sha}'"),
    ('bank_question', 'year=2026'),
    ('bank_choice', 'question_id in (select id from bank_question where year=2026)')
]:
    data = sp.check_output(['docker','exec','gomsbook-auditor-db-1','sh','-c',
        'MYSQL_PWD="$MYSQL_PASSWORD" exec mysqldump -u auditor --single-transaction --no-tablespaces --no-create-info --skip-triggers --skip-add-locks --insert-ignore --set-gtid-purged=OFF auditor "$1" --where="$2"',
        'dump',table,condition])
    sp.run(['docker','exec','-i','auditor-study-check-db-1','sh','-c',
        'MYSQL_PWD="$MYSQL_PASSWORD" exec mysql -u auditor auditor'],input=data,check=True)

sp.run(['docker','exec','-i','-e','STUDY_TEST_PASSWORD','auditor-study-check-api-1','python','-'],input=b"""
from app.learners import engine, u, owner, password_hash, now, insert, os
with engine.begin() as c:
    c.execute(insert(u).values(id='study-test',username='localstudy@example.test',
        password_hash=password_hash(os.environ['STUDY_TEST_PASSWORD']),failed_attempts=0,created_at=now()))
    c.execute(insert(owner).values(slot=1,user_id='study-test'))
""",check=True)
