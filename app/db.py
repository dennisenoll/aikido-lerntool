"""SQLite-Layer für Attempts und Sessions (kein Inhaltsspiegel — der liegt in terms.json)."""
from __future__ import annotations
import sqlite3
import json
import time
from contextlib import contextmanager
from pathlib import Path
from flask import Flask, g, current_app


SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at REAL NOT NULL,
    ended_at REAL,
    mode TEXT NOT NULL,
    level INTEGER,
    category TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
    ts REAL NOT NULL,
    mode TEXT NOT NULL,
    term_id TEXT,
    question TEXT,
    user_answer TEXT,
    verdict TEXT,
    score REAL,
    meta TEXT
);

CREATE INDEX IF NOT EXISTS idx_attempts_term ON attempts(term_id);
CREATE INDEX IF NOT EXISTS idx_attempts_ts ON attempts(ts);
"""


def init_app(app: Flask) -> None:
    app.teardown_appcontext(_close_db)
    with app.app_context():
        _ensure_schema(Path(app.config["DB_FILE"]))


def _ensure_schema(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        conn = sqlite3.connect(current_app.config["DB_FILE"])
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def _close_db(_exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


@contextmanager
def standalone(db_file: str | Path):
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def start_session(mode: str, level: int | None = None, category: str | None = None,
                  notes: str | None = None) -> int:
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO sessions (started_at, mode, level, category, notes) VALUES (?, ?, ?, ?, ?)",
        (time.time(), mode, level, category, notes),
    )
    conn.commit()
    return cur.lastrowid


def end_session(session_id: int) -> None:
    conn = get_db()
    conn.execute("UPDATE sessions SET ended_at = ? WHERE id = ?", (time.time(), session_id))
    conn.commit()


def log_attempt(session_id: int | None, mode: str, term_id: str | None,
                question: str, user_answer: str, verdict: str, score: float,
                meta: dict | None = None) -> int:
    conn = get_db()
    cur = conn.execute(
        """INSERT INTO attempts (session_id, ts, mode, term_id, question, user_answer,
                                  verdict, score, meta)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (session_id, time.time(), mode, term_id, question, user_answer, verdict, score,
         json.dumps(meta) if meta else None),
    )
    conn.commit()
    return cur.lastrowid


def stats_by_term() -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        """SELECT term_id, COUNT(*) AS n, AVG(score) AS avg_score,
                  SUM(CASE WHEN verdict='correct' THEN 1 ELSE 0 END) AS n_correct
           FROM attempts WHERE term_id IS NOT NULL
           GROUP BY term_id
           ORDER BY avg_score ASC, n DESC""").fetchall()
    return [dict(r) for r in rows]


def weakest_terms(limit: int = 10, min_attempts: int = 2) -> list[str]:
    conn = get_db()
    rows = conn.execute(
        """SELECT term_id FROM attempts
           WHERE term_id IS NOT NULL
           GROUP BY term_id
           HAVING COUNT(*) >= ?
           ORDER BY AVG(score) ASC, COUNT(*) DESC
           LIMIT ?""", (min_attempts, limit)).fetchall()
    return [r["term_id"] for r in rows]


def recent_attempts(limit: int = 50) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM attempts ORDER BY ts DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


def overall_stats() -> dict:
    conn = get_db()
    n = conn.execute("SELECT COUNT(*) AS n FROM attempts").fetchone()["n"]
    if not n:
        return {"attempts": 0, "avg_score": None, "sessions": 0}
    avg = conn.execute("SELECT AVG(score) AS a FROM attempts").fetchone()["a"]
    s = conn.execute("SELECT COUNT(*) AS n FROM sessions").fetchone()["n"]
    return {"attempts": n, "avg_score": avg, "sessions": s}
