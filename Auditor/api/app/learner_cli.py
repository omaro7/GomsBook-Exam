"""Provision the sole learner from an interactive server console."""
import getpass
import re
from uuid import uuid4
from sqlalchemy import select, insert
from . import learners as l


def provision(c, email, password):
    if c.scalar(select(l.owner.c.user_id).where(l.owner.c.slot == 1)):
        raise SystemExit("이미 소유자 계정이 설정되어 있습니다.")
    if c.scalar(select(l.u.c.id).where(l.u.c.username == email)):
        raise SystemExit("이미 등록된 이메일입니다. 기존 계정은 변경하지 않았습니다.")
    uid = str(uuid4())
    c.execute(insert(l.u).values(id=uid, username=email,
        password_hash=l.password_hash(password), failed_attempts=0, created_at=l.now()))
    c.execute(insert(l.owner).values(slot=1, user_id=uid))


if __name__ == "__main__":
    email = input("Email: ").strip().lower()
    if len(email) > 64 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise SystemExit("이메일 주소를 확인하세요.")
    password = getpass.getpass("Password (12-256 characters): ")
    if not 12 <= len(password) <= 256 or password != getpass.getpass("Confirm password: "):
        raise SystemExit("비밀번호 길이 또는 확인 입력을 점검하세요.")
    with l.engine.begin() as conn:
        provision(conn, email, password)
    print("개인 학습 계정 저장 완료")
