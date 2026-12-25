import json, unittest, sys
from pathlib import Path
from unittest.mock import patch
from sqlalchemy import create_engine, event, insert, update, select
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from test_admin import app, auth
from app import knowledge as k, question_bank as b
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'worker'))
import knowledge_worker as w

class KnowledgeTest(unittest.TestCase):
    def setUp(self):
        self.engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
        @event.listens_for(self.engine,'before_cursor_execute',retval=True)
        def locks(conn,cursor,statement,parameters,context,executemany):return statement.removesuffix(' FOR UPDATE SKIP LOCKED').removesuffix(' FOR UPDATE'),parameters
        b.md.create_all(self.engine);self.patch=patch.object(k,'engine',self.engine);self.patch.start()
        app.dependency_overrides[auth.require_admin]=lambda:{'id':1,'username':'tester'}
        self.client=TestClient(app);self.base='/v1/admin/knowledge';self.id='2026-099';self.url=self.base+'/'+self.id
        with self.engine.begin() as c:
            c.execute(insert(b.q).values(id=self.id,year=2026,number=99,subject='시스템 구조',question='모델 파라미터 효율화?',status='DRAFT',revision=1,source_job_id='test',source={'answer_status':'PROVISIONAL'},updated_at=b.now()))
            c.execute(insert(b.c),[dict(question_id=self.id,number=i,text=x,is_correct=int(i==2)) for i,x in enumerate(['RLHF','LoRA','RAG','Few-shot'],1)])
        self.content={'explanation':'가답안 기준 LoRA','choices':[{'number':i,'explanation':f'설명 {i}'} for i in range(1,5)],'terms':[{'name':'LoRA','english':'Low-Rank Adaptation','definition':'저랭크 적응','related':['PEFT']}]}
    def tearDown(self):
        app.dependency_overrides.clear();self.patch.stop();self.engine.dispose()
    def save(self,revision=0):return self.client.put(self.url,json={'revision':revision,'question_revision':1,'content':self.content})
    def test_manual_approval_terms_stale(self):
        self.assertEqual(self.save().status_code,200)
        self.assertEqual(self.client.get(self.base+'/terms').json(),[])
        r=self.client.post(self.url+'/approve',json={'revision':1,'question_revision':1,'verified':True});self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self.client.get(self.base+'/terms?keyword=LoRA').json()[0]['name'],'LoRA')
        self.assertEqual(self.client.get(self.url+'/history').json()[0]['revision'],2)
        with self.engine.begin() as c:c.execute(update(b.q).values(revision=2))
        self.assertEqual(self.client.get(self.url).json()['knowledge']['status'],'STALE');self.assertEqual(self.client.get(self.base+'/terms').json(),[])
    def test_validation_conflicts(self):
        self.content['choices'].pop();self.assertEqual(self.save().status_code,422)
        self.content['choices'].append({'number':4,'explanation':'설명'});self.assertEqual(self.save().status_code,200);self.assertEqual(self.save().status_code,409)
        self.assertEqual(self.client.post(self.url+'/approve',json={'revision':1,'question_revision':1,'verified':False}).status_code,409)
    def test_queue_worker_mock(self):
        r=self.client.post(self.base+'/generate',json={'ids':[self.id,self.id]});self.assertEqual(r.json()['queued'],[self.id]);self.assertEqual(self.client.post(self.base+'/generate',json={'ids':[self.id]}).json()['queued'],[])
        job=w.claim(self.engine);self.assertIsNotNone(job)
        with patch.object(w,'generate',return_value=self.content),patch.object(w,'config',return_value=('http://localhost:11434','test-model')):w.process(self.engine,job)
        rec=self.client.get(self.url).json()['knowledge'];self.assertEqual(rec['status'],'REVIEW_REQUIRED');self.assertEqual(rec['payload'],self.content);self.assertEqual(rec['model'],'test-model')
        self.assertEqual(self.client.post(self.url+'/approve',json={'revision':rec['revision'],'question_revision':1,'verified':True}).status_code,200)
    def test_worker_failed_retry(self):
        self.client.post(self.base+'/generate',json={'ids':[self.id]});job=w.claim(self.engine)
        with patch.object(w,'generate',side_effect=ValueError('bad JSON')),patch.object(w,'config',return_value=('http://localhost:11434','test-model')):w.process(self.engine,job)
        self.assertEqual(self.client.get(self.url).json()['knowledge']['status'],'FAILED')
        self.assertEqual(self.client.post(self.base+'/generate',json={'ids':[self.id]}).json()['queued'],[self.id])
    def test_model_json_response(self):
        from io import BytesIO
        from unittest.mock import MagicMock
        snapshot={'question':'test','choices':[{'number':i} for i in range(1,5)],'answer':[2]}
        def response(data):
            opener=MagicMock();opener.open.return_value.__enter__.return_value=BytesIO(json.dumps({'message':{'content':json.dumps(data)}}).encode());return opener
        with patch.object(w.urllib.request,'build_opener',return_value=response(self.content)):
            self.assertEqual(w.generate(snapshot,'http://localhost:11434','test-model'),self.content)
        invalid=dict(self.content,choices=[{'number':1,'explanation':'a'}])
        with patch.object(w.urllib.request,'build_opener',return_value=response(invalid)):
            with self.assertRaises(ValueError):w.generate(snapshot,'http://localhost:11434','test-model')
    def test_visual_skip(self):
        with self.engine.begin() as c:c.execute(update(b.q).values(source={'assets':[{'type':'SOURCE_PREVIEW'}]}))
        self.assertEqual(self.client.post(self.base+'/generate',json={'ids':[self.id]}).json()['queued'],[])
    def test_auth(self):
        app.dependency_overrides.clear();self.assertEqual(self.client.get(self.url).status_code,401);self.assertEqual(self.client.post(self.base+'/generate',json={'ids':[self.id]}).status_code,401)
