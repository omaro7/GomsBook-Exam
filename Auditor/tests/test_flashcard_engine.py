import unittest
from unittest.mock import patch
from sqlalchemy import create_engine,insert,update,delete,text,event
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from test_admin import app,auth
from app import flashcards as f, question_bank as b, knowledge as k

class FlashcardEngineTest(unittest.TestCase):
    def setUp(self):
        self.db=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
        @event.listens_for(self.db,'before_cursor_execute',retval=True)
        def locks(conn,cursor,statement,parameters,context,executemany):return statement.removesuffix(' FOR UPDATE'),parameters
        b.md.create_all(self.db);self.patch=patch.object(f,'engine',self.db);self.patch.start()
        app.dependency_overrides[auth.require_admin]=lambda:{'username':'tester'}
        self.client=TestClient(app);self.url='/v1/admin/flashcards';self.pub='/v1/flashcards'
        with self.db.begin() as c:
            for n in (98,99,100):
                qid=f'2026-{n}';c.execute(insert(b.q).values(id=qid,year=2026,number=n,subject='시스템 구조',question='test',status='PUBLISHED' if n!=100 else 'DRAFT',revision=1,source_job_id='test',source={},updated_at=b.now()))
                c.execute(insert(k.k).values(question_id=qid,revision=2,question_revision=1,status='APPROVED',payload={},actor='test',updated_at=b.now()))
                c.execute(insert(k.t).values(question_id=qid,term_key='term',name='LoRA' if n!=99 else 'ＬｏＲＡ',english='Low-Rank Adaptation',definition='저랭크 적응',related=['PEFT']))
    def tearDown(self):app.dependency_overrides.clear();self.patch.stop();self.db.dispose()
    def gen(self):return self.client.post(self.url+'/generate',json={'year':2026}).json()
    def rows(self):return self.client.get(self.url).json()['items']
    def state(self,row,status):return self.client.post(self.url+'/'+row['id']+'/status',json={'revision':row['revision'],'status':status})
    def test_dedup_links_and_public_gate(self):
        self.assertEqual(self.gen(),{'created':1,'linked':3,'unchanged':0,'conflicts':0});self.assertEqual(self.gen()['created'],0)
        row=self.rows()[0];self.assertEqual(len(row['questions']),3);self.assertEqual(self.client.get(self.pub).json()['total'],0)
        self.assertEqual(self.state(row,'PUBLISHED').status_code,200)
        data=self.client.get(self.pub).json();self.assertEqual(data['total'],1);self.assertEqual(data['items'][0]['questionNos'],[98,99]);self.assertNotIn('actor',data['items'][0]);self.assertNotIn('answer',data['items'][0]);self.assertEqual(self.client.get(self.pub+'?year=2025').json()['total'],0)
    def test_stale_links_hidden(self):
        self.gen();self.state(self.rows()[0],'PUBLISHED')
        with self.db.begin() as c:c.execute(update(k.k).values(revision=3))
        self.assertEqual(self.client.get(self.pub).json()['total'],0)
        self.assertEqual(self.gen()['linked'],3);self.assertEqual(self.rows()[0]['status'],'DRAFT');self.assertEqual(self.client.get(self.pub).json()['total'],0)
    def test_conflicting_definition_not_overwritten(self):
        self.gen();row=self.rows()[0]
        with self.db.begin() as c:c.execute(update(k.t).where(k.t.c.question_id=='2026-99').values(definition='different'))
        self.assertEqual(self.gen()['conflicts'],1);self.assertEqual(self.rows()[0]['definition'],row['definition'])
    def test_manual_edit_archive_and_revision(self):
        body={'question_id':'2026-98','term':'OSPF','definition':'링크 상태 라우팅'}
        r=self.client.post(self.url,json=body);self.assertEqual(r.status_code,200,r.text);row=r.json();self.assertEqual(self.client.post(self.url,json=body).status_code,409)
        self.assertEqual(self.state(row,'PUBLISHED').status_code,200);self.assertEqual(self.state(row,'ARCHIVED').status_code,409)
        row=self.rows()[0];r=self.client.put(self.url+'/'+row['id'],json={'revision':row['revision'],'term':'OSPF','definition':'새로운 설명'});self.assertEqual(r.status_code,200);self.assertEqual(self.client.get(self.pub).json()['total'],0)
        self.assertEqual(self.state(r.json(),'ARCHIVED').status_code,200);self.assertEqual(self.rows()[0]['status'],'ARCHIVED')
    def test_manual_relink_and_publish(self):
        row=self.client.post(self.url,json={'question_id':'2026-100','term':'X','definition':'Y'}).json();self.assertEqual(self.state(row,'PUBLISHED').status_code,409)
        with self.db.begin() as c:c.execute(update(b.q).where(b.q.c.id=='2026-100').values(status='PUBLISHED',revision=2))
        r=self.client.post(self.url+'/'+row['id']+'/link',json={'revision':row['revision'],'question_id':'2026-100'});self.assertEqual(r.status_code,200);self.assertEqual(self.state(r.json(),'PUBLISHED').status_code,200)
    def test_admin_auth_and_draft_public(self):
        self.gen();app.dependency_overrides.clear();self.assertEqual(self.client.get(self.url).status_code,401);self.assertEqual(self.client.post(self.url+'/generate',json={'year':2026}).status_code,401);self.assertEqual(self.client.get(self.pub).json()['items'],[])
    def test_mysql_ddl(self):
        from sqlalchemy.schema import CreateTable
        from sqlalchemy.dialects.mysql import dialect
        for t in (f.f,f.l):self.assertIn('CREATE TABLE',str(CreateTable(t).compile(dialect=dialect())))
