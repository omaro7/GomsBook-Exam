import io
import os
import sys
import unittest
from pathlib import Path
from openpyxl import Workbook
from reportlab.pdfgen import canvas
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'worker'),str(ROOT/'api')]
os.environ.setdefault('DB_USER','test');os.environ.setdefault('DB_PASSWORD','test');os.environ.setdefault('DB_NAME','test')
from extraction import extract
from app import db
from sqlalchemy import create_engine
# Stub the engine factory only: no live DB is used by these unit tests.
db.create_db_engine=lambda: create_engine("sqlite://")
from app.extractions import validate

def pdf(lines):
    out=io.BytesIO();c=canvas.Canvas(out);t=c.beginText(50,780)
    for line in lines:t.textLine(line)
    c.drawText(t);c.showPage();c.save();return out.getvalue()

def excel(rows,answers=None):
    b=Workbook();s=b.active;s.title='Questions'
    for row in rows:s.append(row)
    if answers:
        s=b.create_sheet('Answers')
        for row in answers:s.append(row)
    out=io.BytesIO();b.save(out);return out.getvalue()

PDF=pdf(['1. Which protocol is used for web traffic?','(1) HTTP (2) SMTP','2. Select a database.','(1) MySQL','(2) CSS'])
KEY=pdf(['1: 1  2: 1'])
XLSX=excel([['문제번호','문제','선택지1','선택지2','정답'],[1,'테스트 문제','보기 A','보기 B',2],[2,'두 번째 문제','보기 A','보기 B',None]],[['번호','정답'],[2,1]])
class Tests(unittest.TestCase):
    def test_pdf(self):
        result=extract(PDF,'test.pdf',2026,KEY,'key.pdf');q=result['questions'];self.assertEqual(len(q),2);self.assertEqual(q[0]['choices'][1]['text'],'SMTP');self.assertEqual(q[1]['answer'],[1]);self.assertEqual(q[0]['source']['page'],1);self.assertEqual(validate(q,2026),[])
    def test_excel(self):
        q=extract(XLSX,'test.xlsx',2026)['questions'];self.assertEqual([x['answer'] for x in q],[[2],[1]]);self.assertEqual(q[1]['source']['row'],3);self.assertEqual(validate(q,2026),[])
    def test_conflict(self):
        key=excel([['number','answer'],[1,1]]);r=extract(XLSX,'test.xlsx',2026,key,'key.xlsx');self.assertEqual(r['questions'][0]['answer'],[]);self.assertIn('INVALID_ANSWER',validate(r['questions'],2026)[0]['codes'])
    def test_duplicates(self):
        data=excel([['number','question','choice1','choice2','answer'],[1,'a','x','y',1],[1,'b','x','y',2]]);r=extract(data,'test.xlsx',2026);self.assertIn('DUPLICATE_NUMBER',validate(r['questions'],2026)[0]['codes'])
    def test_no_text(self):
        r=extract(pdf([]),'blank.pdf',2026);self.assertEqual(r['questions'],[]);self.assertTrue(any('NO_TEXT' in w for w in r['warnings']));self.assertTrue(validate([],2026))
    def test_api_openapi(self):
        from app.main import app
        spec=app.openapi();self.assertEqual(spec['info']['version'],'0.10.0');self.assertIn('/v1/extractions/{job_id}/approve',spec['paths'])
if __name__=='__main__':
    if '--fixtures' in sys.argv:
        target=ROOT/'tests'/'fixtures';target.mkdir(exist_ok=True);(target/'sample-questions.pdf').write_bytes(PDF);(target/'sample-answers.pdf').write_bytes(KEY);(target/'sample-questions.xlsx').write_bytes(XLSX)
    else: unittest.main()
