import io, unittest
from unittest.mock import patch
from sqlalchemy import create_engine,event,insert,update
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from pypdf import PdfReader
from PIL import Image
from hashlib import sha256
from test_admin import app,auth
from app import publishing as pub,question_bank as b,knowledge as k,learning_media as m

class PublishingTest(unittest.TestCase):
    def setUp(self):
        self.db=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
        @event.listens_for(self.db,'before_cursor_execute',retval=True)
        def locks(conn,cursor,statement,parameters,context,executemany):return statement.removesuffix(' FOR UPDATE'),parameters
        b.md.create_all(self.db);self.p=patch.object(b,'engine',self.db);self.p.start()
        self.client=TestClient(app);self.url='/v1/admin/publishing';self.h={'X-Admin-Request':'1'}
        with self.db.begin() as c:
            for n,status,source in [(1,'PUBLISHED',{'answer_status':'FINAL'}),(2,'DRAFT',{}),(3,'PUBLISHED',{'answer_status':'PROVISIONAL'}),(4,'PUBLISHED',{'visual_review':True})]:
                id=f'2026-{n:03}';c.execute(insert(b.q).values(id=id,year=2026,number=n,subject='시스템 구조',question=f'문제 {n}: 개념을 고르시오.',status=status,revision=1,source_job_id='test',source=source,updated_at=b.now()));b.save_choices(c,id,{'choices':[{'number':1,'text':'첫 번째 선택지'},{'number':2,'text':'두 번째 선택지'}],'answer':[2]})
            c.execute(insert(k.k).values(question_id='2026-001',revision=1,question_revision=1,status='APPROVED',payload={'explanation':'검토된 해설 문장','choices':[{'number':1,'explanation':'오답 해설'},{'number':2,'explanation':'정답 해설'}],'terms':[{'name':'LoRA','definition':'저랭크 행렬'}]},actor='test',updated_at=b.now()))
    def tearDown(self):app.dependency_overrides.clear();self.p.stop();self.db.dispose()
    def login(self):app.dependency_overrides[auth.require_admin]=lambda:{'id':1,'username':'tester'}
    def text(self,response):
        self.assertEqual(response.status_code,200,response.text if response.status_code!=200 else '');self.assertEqual(response.headers['content-type'],'application/pdf');return '\n'.join(p.extract_text() for p in PdfReader(io.BytesIO(response.content)).pages)
    def test_admin_and_preview(self):
        self.assertEqual(self.client.get(self.url+'/preview').status_code,401);self.assertEqual(self.client.post(self.url+'/pdf').status_code,401);self.login();r=self.client.get(self.url+'/preview?kind=SOLUTIONS').json();self.assertEqual(r['count'],1);self.assertEqual(r['excluded'],3);self.assertEqual(r['approved_explanations'],1);self.assertEqual(r['numbers'],[1])
    def test_question_answer_separation(self):
        self.login();t=self.text(self.client.post(self.url+'/pdf?kind=QUESTIONS',headers=self.h));self.assertIn('첫 번째 선택지',t);self.assertNotIn('정답: 2번',t);self.assertNotIn('검토된 해설 문장',t);self.assertNotIn('문제 2:',t)
        t=self.text(self.client.post(self.url+'/pdf?kind=SOLUTIONS',headers=self.h));self.assertIn('정답: 2번',t);self.assertIn('검토된 해설 문장',t)
    def test_strict_empty_and_stale(self):
        self.login();self.assertEqual(self.client.post(self.url+'/pdf?require_complete=true',headers=self.h).status_code,422);self.assertEqual(self.client.post(self.url+'/pdf?year=2025',headers=self.h).status_code,422)
        with self.db.begin() as c:c.execute(update(b.q).where(b.q.c.id=='2026-001').values(revision=2))
        t=self.text(self.client.post(self.url+'/pdf?kind=SOLUTIONS',headers=self.h));self.assertIn('승인된 해설 없음',t);self.assertNotIn('검토된 해설 문장',t)
    def test_reviewed_image(self):
        self.login();buf=io.BytesIO();Image.new('RGB',(40,40),'white').save(buf,'PNG');data=buf.getvalue()
        with self.db.begin() as c:
            c.execute(insert(m.media).values(question_id='2026-001',slot='full',sha256=sha256(data).hexdigest(),data=data));c.execute(update(b.q).where(b.q.c.id=='2026-001').values(source={'answer_status':'FINAL','rich_content':{'layout':'FULL_IMAGE'},'learning_review':{'approved':True,'assets':m.describe(c,'2026-001')}}))
        r=self.client.post(self.url+'/pdf',headers=self.h);self.text(r);self.assertTrue(any(len(p.images)>0 for p in PdfReader(io.BytesIO(r.content)).pages))
    def test_render_rich(self):
        row={'number':1,'category':'시스템 구조','question':'문제','choices':[{'number':1,'text':'A'},{'number':2,'text':'B'}],'rich':{'stem':[{'type':'table','rows':[['항목','값'],['가','나']]},{'type':'code','text':'SELECT *\n  FROM T;'}, {'type':'math','text':r'A\land B'}]},'images':{},'answer':2,'knowledge':{},'answer_status':'FINAL'}
        data=pub.render([row],2026,'시스템 구조','QUESTIONS',0);t='\n'.join(p.extract_text() for p in PdfReader(io.BytesIO(data)).pages);self.assertIn('항목',t);self.assertIn('SELECT',t);self.assertIn('LaTeX',t)
