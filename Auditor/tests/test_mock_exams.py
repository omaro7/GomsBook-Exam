import unittest
from unittest.mock import patch
from datetime import timedelta
from sqlalchemy import select,update,insert
import test_learners
from app import mock_exams as ex, learners as l, question_bank as b
# Reuse fixture without repeating inherited tests in discovery.
class ExamTest(unittest.TestCase):
    setUp=test_learners.LearnerTest.setUp;tearDown=test_learners.LearnerTest.tearDown;register=test_learners.LearnerTest.register
    def start(self,**kw):
        r=self.client.post(self.url+'/exams',json={'minutes':10,**kw},headers=self.h);self.assertEqual(r.status_code,200,r.text);return r.json()
    def item(self,x,**kw):return self.client.put(self.url+'/exams/'+x['id']+'/items/1',json={'revision':x['revision'],**kw},headers=self.h)
    def submit(self,x):return self.client.post(self.url+'/exams/'+x['id']+'/submit',headers=self.h)
    def test_snapshot_and_grading(self):
        self.register();x=self.start();self.assertEqual(len(x['items']),1);self.assertNotIn('answer',x['items'][0]);self.assertNotIn('knowledge',x['items'][0]);self.assertNotIn('terms',x['items'][0]);self.assertEqual(self.start()['id'],x['id']);self.assertEqual(self.client.get(self.url+'/questions').json()['items'][0]['terms'],[]);self.assertEqual(self.client.post(self.qurl+'/grade',json={'revision':2,'choice':2},headers=self.h).status_code,409);self.assertEqual(self.client.get(self.qurl+'/explanation?revision=2').status_code,409)
        r=self.item(x,choice=2,marked=True);self.assertEqual(r.status_code,200,r.text);y=r.json();self.assertEqual(self.item(x,choice=1).status_code,409);self.assertEqual(self.client.get(self.url+'/exams/current').json()['exam']['items'][0]['choice'],2)
        with self.db.begin() as c:c.execute(update(b.q).where(b.q.c.id==self.qid).values(revision=3,question='changed'));c.execute(update(b.c).where(b.c.c.question_id==self.qid).values(is_correct=0));c.execute(update(b.c).where(b.c.c.question_id==self.qid,b.c.c.number==1).values(is_correct=1))
        z=self.submit(y).json();self.assertEqual(z['result']['score'],100);self.assertEqual(z['items'][0]['answer'],2);self.assertEqual(z['items'][0]['knowledge']['explanation'],'approved');self.assertEqual(z['items'][0]['question'],'Question?');self.assertEqual(self.submit(z).json()['revision'],z['revision']);self.assertEqual(len(self.client.get(self.url+'/records').json()['history']['events']),1);self.assertEqual(self.client.get(self.url+'/records').json()['exam'],{})
    def test_timeout_and_isolation(self):
        self.register();self.register(self.other,'learner2');x=self.start();url=self.url+'/exams/'+x['id'];self.assertEqual(self.other.get(url).status_code,404);self.assertEqual(self.other.post(url+'/submit',headers=self.h).status_code,404)
        with self.db.begin() as c:c.execute(update(ex.EX).where(ex.EX.c.id==x['id']).values(deadline=l.now()-timedelta(seconds=1)))
        r=self.item(x,choice=2);self.assertEqual(r.status_code,200,r.text);z=r.json();self.assertEqual(z['reason'],'TIMEOUT');self.assertEqual(z['result']['unanswered'],1);self.assertIsNone(z['items'][0]['choice']);self.assertEqual(z['submitted_at'],z['deadline']);self.assertEqual(self.client.get(self.url+'/records').json()['exam']['AUDITOR-2026-A-099']['choice'],None)
    def test_random_clear_and_history(self):
        self.register();r=self.client.post(self.url+'/exams',json={'minutes':5,'mode':'RANDOM','count':2},headers=self.h);self.assertEqual(r.status_code,422);x=self.start(mode='RANDOM',count=1);self.assertEqual(self.item(x,choice=3).status_code,422);y=self.item(x,choice=1).json();z=self.item(y,choice=None).json();self.assertIsNone(z['items'][0]['choice']);self.submit(z);h=self.client.get(self.url+'/exams').json()['items'];self.assertEqual(len(h),1);self.assertEqual(h[0]['mode'],'RANDOM');a=self.start();self.assertEqual(self.client.get(self.url+'/exams/'+x['id']).status_code,409);self.assertEqual(self.item(z,choice=2).status_code,409);self.assertEqual(self.submit(x).status_code,409);self.submit(a)
    def test_mysql_ddl(self):
        from sqlalchemy.schema import CreateTable
        from sqlalchemy.dialects.mysql import dialect
        for t in (ex.EX,ex.ITEM,ex.MEDIA):self.assertIn('CREATE TABLE',str(CreateTable(t).compile(dialect=dialect())))
    def test_image_snapshot(self):
        import io,hashlib
        from PIL import Image
        from app import learning_media as m
        self.register();buf=io.BytesIO();Image.new('RGB',(10,10),'white').save(buf,'PNG');raw=buf.getvalue()
        with self.db.begin() as c:
            c.execute(insert(m.media).values(question_id=self.qid,slot='full',sha256=hashlib.sha256(raw).hexdigest(),data=raw));src={'answer_status':'FINAL','rich_content':{'layout':'FULL_IMAGE','stem':[],'options':{}},'learning_review':{'approved':True,'assets':m.describe(c,self.qid)}};c.execute(update(b.q).where(b.q.c.id==self.qid).values(source=src))
        x=self.start();url=self.url+'/exams/'+x['id']+'/items/1/media/full';self.assertEqual(self.client.get(url).content,raw);self.assertEqual(self.other.get(url).status_code,401)
        with self.db.begin() as c:c.execute(update(m.media).where(m.media.c.question_id==self.qid).values(data=b'changed'));c.execute(update(b.q).where(b.q.c.id==self.qid).values(status='DRAFT'))
        self.assertEqual(self.client.get(url).content,raw);self.assertEqual(self.submit(x).status_code,200)
    def test_full_exam_120_synthetic(self):
        self.register()
        with self.db.begin() as c:
            from sqlalchemy import delete
            for n in range(1,121):
                qid=f'2026-{n:03}'
                if n in (96,97,98,99):c.execute(update(b.q).where(b.q.c.id==qid).values(status='PUBLISHED',source={'answer_status':'FINAL'}))
                else:
                    c.execute(insert(b.q).values(id=qid,year=2026,number=n,subject=ex.CATEGORIES[min((n-1)//25+1,5)],question=f'Question {n}',status='PUBLISHED',revision=1,source_job_id='test',source={'answer_status':'FINAL'},updated_at=b.now()));b.save_choices(c,qid,{'choices':[{'number':1,'text':'A'},{'number':2,'text':'B'}],'answer':[2]})
        x=self.start();self.assertEqual(len(x['items']),120);self.assertEqual([v['questionNo'] for v in x['items']],list(range(1,121)));self.assertEqual(self.submit(x).json()['result']['unanswered'],120)
        z=self.start(mode='RANDOM',count=20);self.assertEqual(len({v['questionNo'] for v in z['items']}),20)
    def test_relogin_and_wrong_queue(self):
        self.register();x=self.start();y=self.item(x,choice=1,marked=True).json();self.client.post(self.url+'/auth/logout',headers=self.h);r=self.client.post(self.url+'/auth/login',json={'username':'learner1','password':'long-password-123'},headers=self.h);self.assertEqual(r.status_code,200);z=self.client.get(self.url+'/exams/current').json()['exam'];self.assertEqual(z['id'],y['id']);self.assertEqual(z['items'][0]['choice'],1);self.assertTrue(z['items'][0]['marked']);self.submit(z);self.assertIn('AUDITOR-2026-A-099',self.client.get(self.url+'/repetition').json()['wrong_ids'])
    def test_periodic_expiry_idempotent(self):
        self.register();x=self.start()
        with self.db.begin() as c:c.execute(update(ex.EX).where(ex.EX.c.id==x['id']).values(deadline=l.now()-timedelta(seconds=1)))
        self.assertEqual(ex.expire_due(),1);self.assertEqual(ex.expire_due(),0)
        with self.db.connect() as c:
            row=c.execute(select(ex.EX).where(ex.EX.c.id==x['id'])).mappings().one();self.assertEqual(row['status'],'SUBMITTED');self.assertEqual(row['reason'],'TIMEOUT');self.assertEqual(row['deadline'],row['submitted_at']);self.assertEqual(len(c.execute(select(l.e)).all()),1)
