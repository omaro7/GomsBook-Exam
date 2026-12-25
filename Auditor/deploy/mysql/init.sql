CREATE TABLE IF NOT EXISTS schema_metadata (
    name VARCHAR(80) PRIMARY KEY,
    version VARCHAR(32) NOT NULL,
    installed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
INSERT INTO schema_metadata (name, version) VALUES ('auditor', '0.1.0')
ON DUPLICATE KEY UPDATE name = 'auditor';
CREATE TABLE IF NOT EXISTS worker_heartbeat (
    worker_id VARCHAR(80) PRIMARY KEY,
    last_seen DATETIME(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
