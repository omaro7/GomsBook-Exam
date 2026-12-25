from datetime import date,datetime,timedelta
import unittest
from unittest.mock import patch
from sqlalchemy import insert,update,select
from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects.mysql import dialect
import test_learners as fixture
from app import repetition as rep
from app import learners as l, flashcards as f

class AlgorithmTest(unittest.TestCase):
    def test_seoul_midnight(self):
        self.assertEqual(rep.local_day(datetime(2026,12,21,14,59)),date(2026,12,21))
        self.assertEqual(rep.local_day(datetime(2026,12,21,15)),date(2026,12,22))
    def test_first_intervals(self):
        day=date(2026,12,21)
        for rating,interval,ef in [('hard',1,218),('normal',1,250),('easy',3,260)]:
            row,applied=rep.advance(None,rating,day,1);self.assertTrue(applied);self.assertEqual(row['due_date'],day+timedelta(days=interval));self.assertEqual(row['ease_x100'],ef)
    def test_due_growth_and_early_repeat(self):
        day=date(2026,12,21);a,_=rep.advance(None,'normal',day,1);b,applied=rep.advance(a,'easy',day,1);self.assertFalse(applied);self.assertEqual(a,b)
        b,_=rep.advance(a,'normal',a['due_date'],1);self.assertEqual(b['interval_days'],6)
        c,_=rep.advance(b,'normal',b['due_date'],1);self.assertEqual(c['interval_days'],15)
    def test_lapse_and_revision_reset(self):
        day=date(2026,12,21);a,_=rep.advance(None,'easy',day,1);b,_=rep.advance(a,'hard',day,1);self.assertEqual((b['repetitions'],b['lapses'],b['interval_days']),(0,1,1));c,applied=rep.advance(b,'hard',day,1);self.assertFalse(applied);self.assertEqual(b,c)
        d,_=rep.advance(c,'easy',day,2);self.assertEqual((d['card_revision'],d['lapses'],d['interval_days']),(2,0,3))
    def test_ddl(self):
        for t in (rep.schedule,rep.history):self.assertIn('CREATE TABLE',str(CreateTable(t).compile(dialect=dialect())))

# Reuse existing isolated account fixture without inheriting unrelated tests.
class RepetitionAPI(unittest.TestCase):
    setUp=fixture.LearnerTest.setUp;tearDown=fixture.LearnerTest.tearDown;register=fixture.LearnerTest.register
    def test_schedule_history_and_isolation(self):
        self.register();self.register(self.other,'learner2');cid='AUDITOR-FC-test'
        with self.db.begin() as c:
            c.execute(insert(f.f).values(id=cid,year=2026,category='시스템 구조',term_key='x',term='LoRA',english='',definition='definition',related=[],status='PUBLISHED',revision=1,actor='test',updated_at=l.now()));c.execute(insert(f.l).values(card_id=cid,question_id=self.qid,question_revision=2))
        endpoint=self.url+'/repetition';rating=self.url+'/cards/'+cid+'/record'
        self.assertEqual(self.client.get(endpoint).json()['items'][0]['state'],'new')
        self.assertEqual(self.client.put(rating,json={'favorite':True},headers=self.h).status_code,200)
        self.assertEqual(self.client.get(endpoint).json()['items'][0]['state'],'new')
        self.assertEqual(self.client.put(rating,json={'rating':'easy','revision':2},headers=self.h).status_code,409)
        a=self.client.put(rating,json={'rating':'easy','revision':1},headers=self.h);self.assertEqual(a.status_code,200,a.text);self.assertEqual(a.json()['schedule']['interval_days'],3)
        self.assertEqual(self.client.get(endpoint).json()['items'][0]['state'],'scheduled');self.assertEqual(self.other.get(endpoint).json()['items'][0]['state'],'new')
        self.assertEqual(len(self.client.get(endpoint+'/history').json()['items']),1);self.assertEqual(self.other.get(endpoint+'/history').json()['items'],[])
        self.client.post(self.qurl+'/grade',json={'revision':2,'choice':1},headers=self.h)
        self.assertEqual(self.client.get(endpoint).json()['wrong_ids'],['AUDITOR-2026-A-099'])
        with self.db.begin() as c:c.execute(update(rep.schedule).values(due_date=rep.local_day(l.now())-timedelta(days=1)))
        self.assertEqual(self.client.get(endpoint).json()['items'][0]['state'],'due')
        with self.db.begin() as c:c.execute(update(f.f).values(revision=2))
        self.assertEqual(self.client.get(endpoint).json()['items'][0]['state'],'new')
        with self.db.begin() as c:c.execute(update(f.f).values(status='DRAFT'))
        self.assertEqual(self.client.get(endpoint).json()['items'],[])
        self.assertEqual(self.client.put(rating,json={'rating':'hard'},headers=self.h).status_code,404)
