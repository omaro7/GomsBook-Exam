"""Database-backed administrator sessions; no default administrator."""
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import text
from .db import create_db_engine

engine = create_db_engine()
router = APIRouter(prefix='/v1/admin/auth', tags=['admin-auth'])
COOKIE = 'auditor_admin_session'
COOKIE_PATH = '/auditor/'
TTL = 8 * 3600
ITERATIONS = 600_000

def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
def digest(token): return hashlib.sha256(token.encode()).hexdigest()
def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    value = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), ITERATIONS).hex()
    return f'pbkdf2_sha256${ITERATIONS}${salt}${value}'
def verify_password(password, stored):
    try:
        algo, rounds, salt, value = stored.split('$')
        if algo != 'pbkdf2_sha256' or int(rounds) != ITERATIONS: return False
        return hmac.compare_digest(password_hash(password, salt).split('$')[-1], value)
    except (ValueError, TypeError): return False

DDL = [ '''CREATE TABLE IF NOT EXISTS admin_user (
 id BIGINT PRIMARY KEY AUTO_INCREMENT, username VARCHAR(64) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL, enabled BOOLEAN NOT NULL DEFAULT TRUE,
 failed_attempts INT NOT NULL DEFAULT 0, locked_until DATETIME(6) NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci''',
'''CREATE TABLE IF NOT EXISTS admin_session (
 token_hash CHAR(64) PRIMARY KEY, admin_id BIGINT NOT NULL,
 expires_at DATETIME(6) NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (admin_id) REFERENCES admin_user(id) ON DELETE CASCADE,
 INDEX idx_session_expiry (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''']

def migrate_admin(engine):
    with engine.begin() as c:
        for ddl in DDL: c.execute(text(ddl))
        c.execute(text("UPDATE schema_metadata SET version='0.2.1' WHERE name='auditor' AND version='0.2.0'"))

def csrf(request: Request):
    # Browsers cannot send this non-simple header cross-origin without CORS approval.
    if request.method not in ('GET','HEAD','OPTIONS') and request.headers.get('X-Admin-Request') != '1':
        raise HTTPException(403, 'Missing admin request header')

def require_admin(request: Request):
    token = request.cookies.get(COOKIE, '')
    if len(token) != 43: raise HTTPException(401, '관리자 로그인이 필요합니다.')
    with engine.connect() as c:
        user = c.execute(text('SELECT u.id,u.username FROM admin_session s JOIN admin_user u ON u.id=s.admin_id WHERE s.token_hash=:hash AND s.expires_at>:now AND u.enabled=TRUE'),dict(hash=digest(token),now=now())).mappings().first()
    if not user: raise HTTPException(401, '관리자 로그인이 필요합니다.')
    csrf(request)
    return dict(user)

class Login(BaseModel):
    username: str = Field(min_length=1,max_length=64)
    password: str = Field(min_length=1,max_length=256)

DUMMY = password_hash(secrets.token_hex(16))
@router.post('/login')
def login(body: Login, request: Request, response: Response):
    csrf(request)
    current = now(); token = None
    with engine.begin() as c:
        user = c.execute(text('SELECT * FROM admin_user WHERE username=:name FOR UPDATE'),{'name':body.username.strip().lower()}).mappings().first()
        valid = verify_password(body.password, user['password_hash'] if user else DUMMY)
        if user and user['enabled'] and not (user['locked_until'] and user['locked_until']>current):
            if valid:
                c.execute(text('UPDATE admin_user SET failed_attempts=0,locked_until=NULL WHERE id=:id'),{'id':user['id']})
                c.execute(text('DELETE FROM admin_session WHERE expires_at<=:now'),{'now':current})
                old=request.cookies.get(COOKIE,'')
                if len(old)==43: c.execute(text('DELETE FROM admin_session WHERE token_hash=:hash'),{'hash':digest(old)})
                token=secrets.token_urlsafe(32)
                c.execute(text('INSERT INTO admin_session(token_hash,admin_id,expires_at) VALUES (:hash,:id,:expires)'),dict(hash=digest(token),id=user['id'],expires=current+timedelta(seconds=TTL)))
            else:
                count=(0 if user['locked_until'] else user['failed_attempts'])+1
                c.execute(text('UPDATE admin_user SET failed_attempts=:count,locked_until=:until WHERE id=:id'),dict(count=count,until=current+timedelta(minutes=15) if count>=5 else None,id=user['id']))
    if token is None: raise HTTPException(401,'로그인 실패. 계정과 비밀번호를 확인하세요. 반복 실패 시 15분 후 다시 시도하세요.')
    response.set_cookie(COOKIE,token,max_age=TTL,httponly=True,secure=os.getenv('ADMIN_COOKIE_SECURE','true').lower()!='false',samesite='strict',path=COOKIE_PATH)
    response.headers['Cache-Control']='no-store'
    return {'username':user['username']}

@router.get('/me')
def me(response: Response, user=Depends(require_admin)):
    response.headers['Cache-Control']='no-store'
    return {'username':user['username']}

@router.post('/logout')
def logout(request: Request, response: Response):
    csrf(request)
    token=request.cookies.get(COOKIE,'')
    if len(token)==43:
        with engine.begin() as c: c.execute(text('DELETE FROM admin_session WHERE token_hash=:hash'),{'hash':digest(token)})
    response.delete_cookie(COOKIE,path=COOKIE_PATH,httponly=True,samesite='strict',secure=os.getenv('ADMIN_COOKIE_SECURE','true').lower()!='false')
    response.headers['Cache-Control']='no-store'
    return {'status':'ok'}
