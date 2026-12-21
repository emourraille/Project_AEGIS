"""Bounded SQLite event metadata; deliberately excludes prompt, output, and credentials."""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import json
from contextlib import contextmanager

class AuditStore:
    def __init__(self, path, limit):
        self.path, self.limit = path, limit
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT, request_id TEXT NOT NULL,
                timestamp TEXT NOT NULL, role TEXT NOT NULL, context_id TEXT NOT NULL,
                decision TEXT NOT NULL, reasons TEXT NOT NULL, latency_ms INTEGER NOT NULL
            )""")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            with db:
                yield db
        finally:
            db.close()

    def record(self, request_id, role, context_id, decision, reasons, latency_ms):
        with self.connect() as db:
            db.execute("INSERT INTO events(request_id,timestamp,role,context_id,decision,reasons,latency_ms) VALUES(?,?,?,?,?,?,?)",
                       (request_id, datetime.now(timezone.utc).isoformat(), role, context_id, decision, json.dumps(reasons), latency_ms))
            db.execute("DELETE FROM events WHERE id <= (SELECT MAX(id) FROM events) - ?", (self.limit,))

    def recent(self, limit=100):
        with self.connect() as db:
            db.row_factory = sqlite3.Row
            rows = [dict(r) for r in db.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))]
        for row in rows:
            row["reasons"] = json.loads(row["reasons"])
        return rows
