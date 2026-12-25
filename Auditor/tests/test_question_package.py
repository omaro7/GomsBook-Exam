import io, json, os, unittest, zipfile
from pathlib import Path
from sqlalchemy import text
from test_question_bank import BankTest
from test_admin import app, auth
from app.question_package import parse_package
from fastapi import HTTPException

class PackageTest(BankTest):
    # Inherit setup/teardown only; existing bank tests remain independently discovered.
    def setUp(self):
        super().setUp()
        with self.engine.begin() as conn:
            conn.execute(text('ALTER TABLE extraction_job ADD COLUMN source_blob BLOB'))
            conn.execute(text('ALTER TABLE extraction_job ADD COLUMN dedup_key TEXT'))
            conn.execute(text('CREATE UNIQUE INDEX uq_dedup ON extraction_job(dedup_key)'))
    def upload(self,raw,name='questions.json'):
        return self.client.post('/v1/extractions/package',files={'file':(name,raw)},headers=self.header)
    def sample(self):
        return dict(questionId='AUDITOR-2026-A-099',year=2026,examType='A',category='시스템 구조',questionNo=99,question='Question?',options=['one','two','three','four'],answer=2,answerStatus='PROVISIONAL',sourcePage=20,assets=[])
    def test_json_and_final(self):
        raw=json.dumps([self.sample()]).encode();r=self.upload(raw);self.assertEqual(r.status_code,201,r.text);id=r.json()['id'];self.assertTrue(self.upload(raw).json()['duplicate'])
        detail=self.client.get(f'/v1/extractions/{id}').json();self.assertEqual(detail['result']['questions'][0]['source']['question_id'],'AUDITOR-2026-A-099')
        r=self.client.post(f'/v1/extractions/{id}/approve',json={'revision':0,'confirm_source':True},headers=self.header);self.assertEqual(r.status_code,200,r.text);self.assertEqual(self.imp(id).status_code,200)
        url=self.base+'/2026-099';self.assertEqual(self.client.post(url+'/status',json={'revision':1,'status':'PUBLISHED'},headers=self.header).status_code,422)
        r=self.client.post(url+'/final-answer',json={'revision':1,'answer':[2],'evidence':'Test official document'},headers=self.header);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['source']['answer_status'],'FINAL')
        self.assertEqual(self.client.post(url+'/status',json={'revision':2,'status':'PUBLISHED'},headers=self.header).status_code,200)
    def test_invalid_package(self):
        q=self.sample();q['examType']='B';self.assertEqual(self.upload(json.dumps([q]).encode()).status_code,422)
        q=self.sample();q['answer']=5;self.assertEqual(self.upload(json.dumps([q]).encode()).status_code,422)
        q=self.sample();self.assertEqual(self.upload(json.dumps([q,q]).encode()).status_code,422)
        z=io.BytesIO()
        with zipfile.ZipFile(z,'w') as f:f.writestr('../evil.txt','x');f.writestr('questions.json',json.dumps([q]))
        self.assertEqual(self.upload(z.getvalue(),'questions.zip').status_code,422)
    @unittest.skipUnless(os.getenv('AUDITOR_2026_PACKAGE'),'Set AUDITOR_2026_PACKAGE')
    def test_real_package(self):
        p=Path(os.environ['AUDITOR_2026_PACKAGE']);raw=p.read_bytes();r=self.upload(raw,p.name);self.assertEqual(r.status_code,201,r.text);id=r.json()['id']
        d=self.client.get(f'/v1/extractions/{id}').json();qs=d['result']['questions'];self.assertEqual([x['number'] for x in qs],list(range(1,121)));self.assertEqual(sum(len(x['source']['assets']) for x in qs),35)
        for i in range(5):self.assertEqual(self.client.get(f'/v1/extractions/{id}/assets/28/{i}').status_code,200)
        # Source references cannot be tampered with in review.
        qs[27]['source']={};r=self.client.put(f'/v1/extractions/{id}/review',json={'revision':0,'questions':qs},headers=self.header);self.assertEqual(r.status_code,200,r.text);self.assertEqual(len(r.json()['result']['questions'][27]['source']['assets']),5)
        r=self.client.post(f'/v1/extractions/{id}/approve',json={'revision':1,'confirm_source':True},headers=self.header);self.assertEqual(r.status_code,200,r.text);r=self.imp(id);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['imported'],120)
        self.assertEqual(self.client.get(self.base).json()['total'],120);self.assertEqual(self.client.get(self.base+'/2026-099').json()['answer'],[2]);self.assertEqual(self.client.get(self.base+'/2026-028').json()['answer'],[3]);self.assertEqual(self.client.get(self.base+'/2026-118').json()['choices'][3]['text'],'생략')
        self.assertEqual(self.client.post(self.base+'/2026-028/status',json={'revision':1,'status':'PUBLISHED'},headers=self.header).status_code,422)
        candidates=os.getenv('AUDITOR_2026_CANDIDATES')
        if candidates:
            files=sorted(Path(candidates).glob('*-full-candidate.png'));self.assertEqual(len(files),31)
            for f in files:
                qid=f.name.removesuffix('-full-candidate.png');base=self.base+'/'+qid+'/learning'
                r=self.client.put(base,json={'revision':1,'layout':'FULL_IMAGE'},headers=self.header);self.assertEqual(r.status_code,200,r.text)
                r=self.client.post(base+'/assets/full',data={'revision':2},files={'file':(f.name,f.read_bytes())},headers=self.header);self.assertEqual(r.status_code,200,r.text)
                self.assertNotIn('learning_review',r.json()['question']['source']);self.assertEqual(self.client.get(base+'/assets/full').status_code,200)
                self.assertEqual(self.client.post(self.base+'/'+qid+'/status',json={'revision':3,'status':'PUBLISHED'},headers=self.header).status_code,422)
        app.dependency_overrides.clear();self.assertEqual(self.client.get(f'/v1/extractions/{id}/assets/28/1').status_code,401)

# Do not rediscover imported BankTest or inherited tests.
for name in list(BankTest.__dict__):
    if name.startswith('test_'):setattr(PackageTest,name,None)
del BankTest
