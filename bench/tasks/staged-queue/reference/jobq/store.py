import json
import sqlite3
import uuid
from contextlib import contextmanager

STATES = ("queued", "running", "done", "dead")


class Store:
    def __init__(self, path):
        self.path = str(path)
        with self._tx() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, payload TEXT,
                state TEXT, attempts INT, max_attempts INT, run_at REAL, error TEXT, key TEXT, token TEXT, lease REAL)""")

    @contextmanager
    def _tx(self):
        db = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    @staticmethod
    def _job(r):
        j = {k: r[k] for k in ("id", "kind", "payload", "state", "attempts", "max_attempts", "run_at", "error", "key")}
        j["payload"] = json.loads(j["payload"])
        return j

    @staticmethod
    def _live(db, key):
        return key is not None and db.execute(
            "SELECT id FROM jobs WHERE key=? AND state IN ('queued','running')", (key,)).fetchone()

    def enqueue(self, kind, payload, now, *, run_at=None, max_attempts=3, key=None):
        if not kind or max_attempts < 1:
            raise ValueError("kind is required and max_attempts must be at least 1")
        data = json.dumps(payload)
        with self._tx() as db:
            live = self._live(db, key)
            if live:
                return live["id"]
            return db.execute("INSERT INTO jobs(kind,payload,state,attempts,max_attempts,run_at,key) "
                              "VALUES(?,?,'queued',0,?,?,?)",
                              (kind, data, max_attempts, now if run_at is None else run_at, key)).lastrowid

    def claim(self, now, lease=60):
        with self._tx() as db:
            db.execute("UPDATE jobs SET state='dead', error='lease expired', token=NULL "
                       "WHERE state='running' AND lease<=? AND attempts>=max_attempts", (now,))
            r = db.execute("SELECT id FROM jobs WHERE (state='queued' AND run_at<=?) OR (state='running' AND lease<=?) "
                           "ORDER BY run_at, id LIMIT 1", (now, now)).fetchone()
            if not r:
                return None
            token = uuid.uuid4().hex
            db.execute("UPDATE jobs SET state='running', attempts=attempts+1, token=?, lease=? WHERE id=?",
                       (token, now + lease, r["id"]))
            return {**self._job(db.execute("SELECT * FROM jobs WHERE id=?", (r["id"],)).fetchone()), "token": token}

    def finish(self, job_id, token, now):
        with self._tx() as db:
            return db.execute("UPDATE jobs SET state='done', token=NULL WHERE id=? AND token=? AND state='running'",
                              (job_id, token)).rowcount == 1

    def fail(self, job_id, token, error, now):
        with self._tx() as db:
            r = db.execute("SELECT * FROM jobs WHERE id=? AND token=? AND state='running'", (job_id, token)).fetchone()
            if not r:
                return False
            dead = r["attempts"] >= r["max_attempts"]
            db.execute("UPDATE jobs SET state=?, run_at=?, error=?, token=NULL WHERE id=?",
                       ("dead" if dead else "queued", r["run_at"] if dead else now + 2 ** r["attempts"] * 10, error, job_id))
            return True

    def get(self, job_id):
        with self._tx() as db:
            r = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
            return self._job(r) if r else None

    def retry(self, job_id, now):
        with self._tx() as db:
            r = db.execute("SELECT * FROM jobs WHERE id=? AND state='dead'", (job_id,)).fetchone()
            if not r or self._live(db, r["key"]):
                return False
            db.execute("UPDATE jobs SET state='queued', attempts=0, error=NULL, run_at=? WHERE id=?", (now, job_id))
            return True

    def stats(self):
        with self._tx() as db:
            return {**dict.fromkeys(STATES, 0), **dict(map(tuple, db.execute(
                "SELECT state, COUNT(*) FROM jobs GROUP BY state")))}
