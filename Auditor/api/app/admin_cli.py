"""Run interactively inside API container. Create or reset an admin."""
import argparse
import getpass
import re
from sqlalchemy import text
from .admin_auth import engine, password_hash

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['create','reset']);p.add_argument('username');a=p.parse_args()
    username=a.username.lower()
    if not re.fullmatch(r'[a-z0-9_.-]{3,64}',username): p.error('Username: 3-64 ASCII letters, numbers, _, ., -')
    password=getpass.getpass('Password (at least 12 characters): ')
    if not 12<=len(password)<=256 or password!=getpass.getpass('Confirm password: '): p.error('Password length or confirmation invalid')
    hashed=password_hash(password)
    with engine.begin() as c:
        row=c.execute(text('SELECT id FROM admin_user WHERE username=:u FOR UPDATE'),{'u':username}).first()
        if a.action=='create':
            if row: p.error('Account exists. Use reset.')
            c.execute(text('INSERT INTO admin_user(username,password_hash) VALUES (:u,:h)'),dict(u=username,h=hashed))
        else:
            if not row: p.error('Account not found')
            c.execute(text('UPDATE admin_user SET password_hash=:h,failed_attempts=0,locked_until=NULL WHERE id=:id'),dict(h=hashed,id=row[0]))
            c.execute(text('DELETE FROM admin_session WHERE admin_id=:id'),dict(id=row[0]))
    print('OK:',username)
if __name__=='__main__': main()
