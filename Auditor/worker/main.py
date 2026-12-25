import logging
import os
import time
from pathlib import Path
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
engine = create_engine(URL.create("mysql+pymysql", username=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], host=os.getenv("DB_HOST", "db"), database=os.environ["DB_NAME"], query={"charset": "utf8mb4"}), pool_pre_ping=True, connect_args={"connect_timeout": 3, "read_timeout": 3, "write_timeout": 3})


import tempfile
import subprocess
import sys
import threading
import uuid
import knowledge_worker


def heartbeat():
    while True:
        try:
            with engine.begin() as conn:
                conn.execute(text("INSERT INTO worker_heartbeat (worker_id,last_seen) VALUES ('auditor-worker',UTC_TIMESTAMP(6)) ON DUPLICATE KEY UPDATE last_seen=UTC_TIMESTAMP(6)"))
            Path('/tmp/worker-heartbeat').touch()
        except SQLAlchemyError:
            logging.warning('Heartbeat DB unavailable')
        time.sleep(10)


def claim():
    with engine.begin() as conn:
        conn.execute(text("UPDATE extraction_job SET status='FAILED',error='Worker lease expired; retry manually',claim_token=NULL,revision=revision+1 WHERE status='RUNNING' AND updated_at < NOW(6)-INTERVAL 10 MINUTE"))
        row=conn.execute(text("SELECT id,year,filename,source_blob,answer_filename,answer_blob FROM extraction_job WHERE status='QUEUED' ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED")).mappings().first()
        if row is None: return None
        job=dict(row);job['token']=str(uuid.uuid4())
        conn.execute(text("UPDATE extraction_job SET status='RUNNING',claim_token=:token,revision=revision+1 WHERE id=:id"),{'id':job['id'],'token':job['token']})
        return job


def process(job):
    try:
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);src=root/'source';src.write_bytes(job['source_blob']);out=root/'result.json'
            cmd=[sys.executable,str(Path(__file__).with_name('extraction.py')),str(src),job['filename'],str(job['year']),str(out)]
            if job['answer_blob'] is not None:
                key=root/'answer';key.write_bytes(job['answer_blob']);cmd.extend([str(key),job['answer_filename']])
            proc=subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=120)
            if proc.returncode!=0: raise ValueError('Parser failed: check original file format, encryption or resource limits')
            if out.stat().st_size>5*1024*1024: raise ValueError('Extraction exceeds 5MiB')
            result=out.read_text(encoding='utf-8')
        status='REVIEW_REQUIRED';error=None
    except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
        status='FAILED';error=str(exc)[:500];result=None
    with engine.begin() as conn:
        conn.execute(text('UPDATE extraction_job SET status=:status,result=:result,error=:error,claim_token=NULL,revision=revision+1 WHERE id=:id AND claim_token=:token'),dict(status=status,result=result,error=error,id=job['id'],token=job['token']))


def run():
    logging.info('Auditor Worker 0.4.0 started')
    threading.Thread(target=heartbeat,daemon=True).start()
    while True:
        try:
            job=claim()
            if job: process(job);continue
            job=knowledge_worker.claim(engine)
            if job: knowledge_worker.process(engine,job);continue
        except SQLAlchemyError:
            logging.warning('Extraction DB unavailable; retrying')
        time.sleep(2)

if __name__=='__main__': run()
