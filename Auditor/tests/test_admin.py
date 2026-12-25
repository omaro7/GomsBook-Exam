import sys
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from sqlalchemy import create_engine, text, event
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'api'))
from app import db
engine = create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
@event.listens_for(engine,"before_cursor_execute",retval=True)
def sqlite_no_row_lock(conn,cursor,statement,parameters,context,executemany):
    # SQLite supports the data operations, not MySQL row-level locking.
    return statement.removesuffix(" FOR UPDATE"),parameters

with patch.object(db,'create_db_engine',return_value=engine):
    from app import admin_auth as auth
    from app.main import app

class AdminTest(unittest.TestCase):
    def setUp(self):
        with engine.begin() as c:
            c.execute(text('CREATE TABLE IF NOT EXISTS admin_user(id INTEGER PRIMARY KEY,username TEXT,enabled BOOLEAN,password_hash TEXT,failed_attempts INTEGER,locked_until DATETIME)'))
            c.execute(text('CREATE TABLE IF NOT EXISTS admin_session(token_hash TEXT PRIMARY KEY,admin_id INTEGER,expires_at DATETIME)'))
            c.execute(text('DELETE FROM admin_session'));c.execute(text('DELETE FROM admin_user'))
            c.execute(text("INSERT INTO admin_user VALUES(1,'admin',1,:hash,0,NULL)"),dict(hash=auth.password_hash("test-password-123")))
            c.execute(text("CREATE TABLE IF NOT EXISTS extraction_job(id TEXT PRIMARY KEY,year INTEGER,filename TEXT,source_sha TEXT,source_blob BLOB,dedup_key TEXT UNIQUE,status TEXT,result TEXT)"))
            c.execute(text("DELETE FROM extraction_job"))
            self.token='a'*43
            c.execute(text('INSERT INTO admin_session VALUES(:h,1,:t)'),dict(h=auth.digest(self.token),t=auth.now()+timedelta(hours=1)))
        self.client=TestClient(app)
    def test_password(self):
        hashed=auth.password_hash('test-password-123');self.assertTrue(auth.verify_password('test-password-123',hashed));self.assertFalse(auth.verify_password('incorrect',hashed));self.assertNotEqual(hashed,auth.password_hash('test-password-123'))
    def test_anonymous_extraction_endpoints(self):
        for method,path in [('GET',''),('GET','/missing'),('GET','/missing/source'),('GET','/missing/export'),('POST','/missing/retry'),('POST','/manual'),('POST',''),('PUT','/missing/review'),('POST','/missing/approve')]:
            response=self.client.request(method,'/v1/extractions'+path,headers={'X-Admin-Request':'1'});self.assertEqual(response.status_code,401,(method,path,response.text))
    def test_session_and_logout(self):
        self.client.cookies.set(auth.COOKIE,self.token)
        self.assertEqual(self.client.get('/v1/admin/auth/me').json(),{'username':'admin'})
        self.assertEqual(self.client.post('/v1/extractions/missing/retry').status_code,403)
        self.assertEqual(self.client.post('/v1/admin/auth/logout',headers={'X-Admin-Request':'1'}).status_code,200)
        self.assertEqual(self.client.get('/v1/admin/auth/me',headers={'Cookie':f'{auth.COOKIE}={self.token}'}).status_code,401)
    def test_expired_session(self):
        with engine.begin() as c:c.execute(text('UPDATE admin_session SET expires_at=:t'),{'t':auth.now()-timedelta(hours=1)})
        self.client.cookies.set(auth.COOKIE,self.token)
        self.assertEqual(self.client.get('/v1/admin/auth/me').status_code,401)
    def test_login(self):
        with patch.dict('os.environ',{'ADMIN_COOKIE_SECURE':'false'}):
            r=self.client.post('/v1/admin/auth/login',json={'username':'admin','password':'test-password-123'},headers={'X-Admin-Request':'1'})
        self.assertEqual(r.status_code,200,r.text);self.assertIn('HttpOnly',r.headers['set-cookie']);self.assertIn('SameSite=strict',r.headers['set-cookie']);self.assertIn('Path=/auditor/',r.headers['set-cookie']);self.assertEqual(self.client.get('/auditor/api/v1/admin/auth/me').status_code,200)
    def test_manual_registration(self):
        self.client.cookies.set(auth.COOKIE,self.token)
        body=dict(id='manual',year=2026,number=12,subject='test',question='Question?',choices=[dict(number=1,text='a'),dict(number=2,text='b')],answer=[1])
        r=self.client.post('/v1/extractions/manual',json=body,headers={'X-Admin-Request':'1'});self.assertEqual(r.status_code,201,r.text);self.assertEqual(r.json()['status'],'REVIEW_REQUIRED')
        dup=self.client.post('/v1/extractions/manual',json=body,headers={'X-Admin-Request':'1'});self.assertEqual(dup.json()['id'],r.json()['id']);self.assertTrue(dup.json()['duplicate'])
        body['answer']=[3];self.assertEqual(self.client.post('/v1/extractions/manual',json=body,headers={'X-Admin-Request':'1'}).status_code,422)
    def test_login_requires_custom_header(self):
        self.assertEqual(self.client.post('/v1/admin/auth/login',json={'username':'admin','password':'test'}).status_code,403)

if __name__=='__main__': unittest.main()
