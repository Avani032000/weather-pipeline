import sqlite3
import json
from datetime import datetime
from config import DB_PATH

CREATE_AUDIT_SQL = """
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    run_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status       TEXT NOT NULL,      -- 'success' | 'partial' | 'failed'
    summary      TEXT,               -- JSON blob with per-location stats
    error_msg    TEXT
);
"""

def init_audit_table():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(CREATE_AUDIT_SQL)

def log_run(status: str, summary: list = None, error: str = None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO pipeline_runs (run_at, status, summary, error_msg) VALUES (?, ?, ?, ?)",
            (
                datetime.utcnow().isoformat(),
                status,
                json.dumps(summary) if summary else None,
                error,
            ),
        )