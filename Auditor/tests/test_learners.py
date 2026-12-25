import unittest,io
from unittest.mock import patch
from sqlalchemy import create_engine,event,insert,update,select
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from PIL import Image
from test_admin import app,auth
from app import learners as l, question_bank as b, knowledge as k, learning_media as m, flashcards as f
class LearnerTest(unittest.TestCase):
    def setUp(self):
        self.db=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
        @event.listens_for(self.db,'before_cursor_execute',retval=True)
        def locks(conn,cursor,statement,parameters,context,executemany):return statement.removesuffix(' FOR UPDATE'),parameters
        b.md.create_all(self.db);self.p=patch.object(l,'engine',self.db);self.p.start();self.env=patch.dict('os.environ',{'LEARNER_COOKIE_SECURE':'false'});self.env.start()
        self.client=TestClient(app);self.other=TestClient(app);self.url='/auditor/api/v1/learner';self.h={'X-Learner-Request':'1'}
        self.qid='2026-099';self.qurl=self.url+'/questions/'+self.qid
        with self.db.begin() as c:
            for n,status,src in [(99,'PUBLISHED',{'answer_status':'FINAL','page':20}),(98,'DRAFT',{}),(97,'PUBLISHED',{'answer_status':'PROVISIONAL'}),(96,'PUBLISHED',{'visual_review':True})]:
                qid=f'2026-{n:03}';c.execute(insert(b.q).values(id=qid,year=2026,number=n,subject='시스템 구조',question='Question?',status=status,revision=2,source_job_id='test',source=src,updated_at=b.now()));b.save_choices(c,qid,{'choices':[{'number':1,'text':'A'},{'number':2,'text':'B'}],'answer':[2]})
            c.execute(insert(k.k).values(question_id=self.qid,revision=1,question_revision=2,status='APPROVED',payload={'explanation':'approved','choices':[{'number':1,'explanation':'wrong'},{'number':2,'explanation':'right'}],'terms':[{'name':'LoRA','definition':'definition'}]},actor='test',updated_at=b.now()))
    def tearDown(self):self.p.stop();self.env.stop();self.db.dispose()
    def register(self,client=None,name='learner1'):
        client=client or self.client;body={'username':name,'password':'long-password-123'};self.assertEqual(client.post(self.url+'/auth/register',json=body,headers=self.h).status_code,201);r=client.post(self.url+'/auth/login',json=body,headers=self.h);self.assertEqual(r.status_code,200,r.text);return r
    def test_auth_isolation(self):
        self.assertEqual(self.client.get(self.url+'/questions').status_code,401);r=self.register();self.assertIn('HttpOnly',r.headers['set-cookie']);self.assertIn('SameSite=strict',r.headers['set-cookie']);self.assertEqual(self.client.get('/v1/admin/auth/me').status_code,401);self.assertEqual(self.client.get(self.url+'/auth/me').json()['username'],'learner1');self.assertEqual(self.client.post(self.url+'/auth/logout').status_code,403);self.assertEqual(self.client.post(self.url+'/auth/logout',headers=self.h).status_code,200);self.assertEqual(self.client.get(self.url+'/records').status_code,401)
    def test_catalog_and_grade_gate(self):
        self.register();r=self.client.get(self.url+'/questions');self.assertEqual(r.status_code,200,r.text);q=r.json()['items'];self.assertEqual(len(q),1);self.assertNotIn('answer',q[0]);self.assertNotIn('source',q[0]);self.assertNotIn('explanation',q[0]);self.assertEqual(q[0]['terms'][0]['name'],'LoRA');self.assertEqual(r.headers['cache-control'],'no-store');self.assertEqual(self.client.get(self.qurl+'/explanation?revision=2').status_code,403)
        for body,status in [({'revision':1,'choice':2},409),({'revision':2,'choice':3},422),({'revision':2,'choice':2},200)]:
            r=self.client.post(self.qurl+'/grade',json=body,headers=self.h);self.assertEqual(r.status_code,status,r.text)
        self.assertEqual(r.json()['answer'],2);self.assertTrue(r.json()['correct']);self.assertEqual(self.client.get(self.qurl+'/explanation?revision=2').json()['explanation'],'approved');self.assertEqual(self.client.get(self.url+'/records').json()['study']['records']['AUDITOR-2026-A-099']['choice'],2)
    def test_cross_account_records_and_revision(self):
        self.register();self.register(self.other,'learner2');self.assertEqual(self.client.put(self.qurl+'/favorite',json={'favorite':True},headers=self.h).status_code,200);self.client.post(self.qurl+'/grade',json={'revision':2,'choice':1},headers=self.h);self.assertEqual(self.other.get(self.url+'/records').json()['study'],{'favorites':[],'records':{}});self.assertEqual(self.other.get(self.qurl+'/explanation?revision=2').status_code,403)
        with self.db.begin() as c:c.execute(update(b.q).where(b.q.c.id==self.qid).values(revision=3))
        state=self.client.get(self.url+'/records').json();self.assertEqual(state['study']['favorites'],['AUDITOR-2026-A-099']);self.assertEqual(state['study']['records'],{});self.assertEqual(len(state['history']['events']),1);self.assertEqual(self.client.get(self.qurl+'/explanation?revision=3').status_code,403);self.assertEqual(self.client.get(self.url+'/questions').json()['items'][0]['terms'],[])
    def test_media_access(self):
        self.register();buf=io.BytesIO();Image.new('RGB',(10,10),'white').save(buf,'PNG');raw=buf.getvalue();from hashlib import sha256
        with self.db.begin() as c:
            c.execute(insert(m.media).values(question_id=self.qid,slot='full',sha256=sha256(raw).hexdigest(),data=raw));src={'answer_status':'FINAL','rich_content':{'layout':'FULL_IMAGE','stem':[],'options':{}},'learning_review':{'approved':True,'assets':m.describe(c,self.qid)}};c.execute(update(b.q).where(b.q.c.id==self.qid).values(source=src))
        url=self.qurl+'/media/full?revision=2';self.assertEqual(self.client.get(url).content,raw);self.assertEqual(self.client.get(self.qurl+'/media/full?revision=1').status_code,404);self.assertEqual(self.other.get(url).status_code,401)
        with self.db.begin() as c:c.execute(update(b.q).where(b.q.c.id==self.qid).values(status='DRAFT'))
        self.assertEqual(self.client.get(url).status_code,404)
    def test_card_records(self):
        self.register();cid='AUDITOR-FC-test'
        with self.db.begin() as c:
            c.execute(insert(f.f).values(id=cid,year=2026,category='시스템 구조',term_key='x',term='LoRA',english='',definition='definition',related=[],status='PUBLISHED',revision=1,actor='test',updated_at=b.now()));c.execute(insert(f.l).values(card_id=cid,question_id=self.qid,question_revision=2))
        url=self.url+'/cards/'+cid+'/record';self.assertEqual(self.client.put(url,json={'favorite':True},headers=self.h).status_code,200);self.assertEqual(self.client.put(url,json={'rating':'hard'},headers=self.h).status_code,200);self.assertEqual(self.client.get(self.url+'/records').json()['cards'][cid],{'favorite':True,'rating':'hard'});self.assertEqual(self.client.put(url,json={'favorite':False},headers=self.h).status_code,200);self.assertEqual(self.client.get(self.url+'/records').json()['cards'][cid]['rating'],'hard');self.assertEqual(len(self.client.get(self.url+'/records').json()['history']['events']),1)
    def test_stale_account_header(self):
        self.register();headers={**self.h,"X-Learner-Account":"another-user"};self.assertEqual(self.client.get(self.url+"/records",headers=headers).status_code,409);self.assertEqual(self.client.put(self.qurl+"/favorite",json={"favorite":True},headers=headers).status_code,409);self.assertEqual(self.client.get(self.url+"/records").json()["study"]["favorites"],[])
    def test_mysql_ddl(self):
        from sqlalchemy.schema import CreateTable
        from sqlalchemy.dialects.mysql import dialect
        for t in (l.u,l.s,l.r,l.cr,l.e):self.assertIn('CREATE TABLE',str(CreateTable(t).compile(dialect=dialect())))
