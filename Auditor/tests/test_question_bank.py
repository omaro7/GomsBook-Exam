import json, unittest, uuid
from unittest.mock import patch
from sqlalchemy import create_engine,text,event
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
# Shared app is loaded by test_admin with the DB engine factory stubbed.
from test_admin import app, auth
from app import question_bank as b, extractions as e
from test_extraction import extract
from pathlib import Path

class BankTest(unittest.TestCase):
    def setUp(self):
        self.engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
        @event.listens_for(self.engine,"before_cursor_execute",retval=True)
        def strip_mysql_lock(conn,cursor,statement,parameters,context,executemany):
            return statement.removesuffix(" FOR UPDATE"),parameters
        b.md.create_all(self.engine)
        with self.engine.begin() as conn:
            conn.execute(text('CREATE TABLE extraction_job(id TEXT PRIMARY KEY,year INT,filename TEXT,answer_filename TEXT,source_sha TEXT,status TEXT,revision INT,error TEXT,created_at TEXT,updated_at TEXT,result TEXT)'))
        self.patches=[patch.object(b,'engine',self.engine),patch.object(e,'engine',self.engine)]
        for p in self.patches:p.start()
        app.dependency_overrides[auth.require_admin]=lambda:{'id':1,'username':'tester'}
        self.client=TestClient(app);self.base='/v1/admin/questions';self.header={'X-Admin-Request':'1'}
    def tearDown(self):
        app.dependency_overrides.clear()
        for p in self.patches:p.stop()
        self.engine.dispose()
    def item(self,n,subject='감리'):
        return dict(id=f'2026-{n:03}',year=2026,number=n,subject=subject,question=f'감리 question {n}',choices=[{'number':1,'text':'a'},{'number':2,'text':'b'}],answer=[1],source={'file':'test.pdf','page':1})
    def job(self,items,status='APPROVED'):
        id=str(uuid.uuid4())
        with self.engine.begin() as conn:
            conn.execute(text('INSERT INTO extraction_job(id,year,filename,source_sha,status,revision,result) VALUES(:id,2026,:file,:sha,:status,1,:result)'),dict(id=id,file='test.pdf',sha='a'*64,status=status,result=json.dumps({'questions':items,'warnings':[],'pages':[]})))
        return id
    def imp(self,id):return self.client.post(f'{self.base}/import/{id}',headers=self.header)
    def test_import_idempotent_and_filter(self):
        job=self.job([self.item(1),self.item(2,'DB')]);r=self.imp(job);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['imported'],2);self.assertTrue(self.imp(job).json()['duplicate']);self.assertTrue(self.client.get(f'{self.base}/import/{job}').json()['registered']);self.assertEqual(self.client.get(self.base,params={'year':2026,'subject':'DB','status':'DRAFT'}).json()['total'],1);self.assertEqual(self.client.get(self.base,params={'keyword':'감리','limit':1}).json()['total'],2);self.assertEqual(self.client.get(f'{self.base}/2026-001').json()['answer'],[1]);self.assertEqual(self.client.get(f'{self.base}/facets').json()['years'],[2026])
    def test_conflict_atomic(self):
        self.assertEqual(self.imp(self.job([self.item(2)])).status_code,200);job=self.job([self.item(1),self.item(2)]);r=self.imp(job);self.assertEqual(r.status_code,409,r.text);self.assertEqual(self.client.get(self.base).json()['total'],1);self.assertFalse(self.client.get(f'{self.base}/import/{job}').json()['registered'])
    def test_validation_and_unapproved(self):
        self.assertEqual(self.imp(self.job([self.item(1)],'REVIEW_REQUIRED')).status_code,409);self.assertEqual(self.imp(self.job([self.item(1,'')])).status_code,422);self.assertEqual(self.imp(self.job([self.item(1),self.item(1)])).status_code,422);self.assertEqual(self.client.get(self.base).json()['total'],0)
    def test_revision_status_and_history(self):
        self.imp(self.job([self.item(1)]));url=f'{self.base}/2026-001';old=self.client.get(url).json();res=self.client.post(url+'/status',json={'revision':1,'status':'PUBLISHED'},headers=self.header);self.assertEqual(res.status_code,200,res.text);self.assertEqual(res.json()['revision'],2);old['question']='updated';self.assertEqual(self.client.put(url,json=old,headers=self.header).status_code,409);old['revision']=2;old['answer']=[1,2];res=self.client.put(url,json=old,headers=self.header);self.assertEqual(res.status_code,200,res.text);self.assertEqual(res.json()['status'],'DRAFT');self.assertEqual(res.json()['answer'],[1,2]);hist=self.client.get(url+'/history').json();self.assertEqual([h['action'] for h in hist],['EDIT','STATUS','IMPORT']);self.assertEqual(hist[2]['snapshot']['question'],'감리 question 1');self.assertEqual(hist[0]['actor'],'tester')
    def test_archived_restore(self):
        self.imp(self.job([self.item(1)]));url=f'{self.base}/2026-001';r=self.client.post(url+'/status',json={'revision':1,'status':'ARCHIVED'},headers=self.header);self.assertEqual(r.status_code,200);self.assertEqual(self.client.post(url+'/status',json={'revision':2,'status':'PUBLISHED'},headers=self.header).status_code,409);self.assertEqual(self.client.post(url+'/status',json={'revision':2,'status':'DRAFT'},headers=self.header).status_code,200)
    def test_pdf_fixture_to_bank(self):
        fixtures=Path(__file__).parent/'fixtures';items=extract((fixtures/'sample-questions.pdf').read_bytes(),'sample-questions.pdf',2026,(fixtures/'sample-answers.pdf').read_bytes(),'sample-answers.pdf')['questions'];self.assertEqual(len(items),2)
        for item in items:item['subject']='테스트 과목'
        r=self.imp(self.job(items));self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['imported'],2);self.assertEqual(self.client.get(f'{self.base}/2026-001').json()['source']['page'],1)
    def test_unauthorized(self):
        app.dependency_overrides.clear()
        for method,suffix in [('GET',''),('GET','/facets'),('GET','/2026-001'),('POST','/import/x'),('GET','/import/x'),('PUT','/2026-001'),('POST','/2026-001/status'),('GET','/2026-001/history')]:
            self.assertEqual(self.client.request(method,self.base+suffix,headers=self.header).status_code,401)
    def test_reopen_unregistered(self):
        job=self.job([self.item(1)]);r=self.client.post(f'/v1/extractions/{job}/reopen',json={'revision':1},headers=self.header);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['status'],'REVIEW_REQUIRED');job2=self.job([self.item(2)]);self.imp(job2);self.assertEqual(self.client.post(f'/v1/extractions/{job2}/reopen',json={'revision':1},headers=self.header).status_code,409)
