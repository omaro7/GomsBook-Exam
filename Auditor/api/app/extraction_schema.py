from sqlalchemy import text
DDL = '''CREATE TABLE IF NOT EXISTS extraction_job (
 id CHAR(36) PRIMARY KEY, year SMALLINT NOT NULL, filename VARCHAR(255) NOT NULL,
 source_sha CHAR(64) NOT NULL, source_blob LONGBLOB NOT NULL,
 answer_filename VARCHAR(255) NULL, answer_blob LONGBLOB NULL,
 dedup_key CHAR(64) NOT NULL UNIQUE,
 status VARCHAR(24) NOT NULL DEFAULT 'QUEUED', revision INT NOT NULL DEFAULT 0,
 result JSON NULL, error VARCHAR(500) NULL, claim_token CHAR(36) NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 INDEX idx_job_queue (status,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci'''

def migrate(engine):
    with engine.begin() as conn:
        conn.execute(text(DDL))
        conn.execute(text("UPDATE schema_metadata SET version='0.2.0' WHERE name='auditor' AND version='0.1.0'"))
