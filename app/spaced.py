"""Spaced Repetition (SM-2 Algorithmus).

Pro Begriff wird der Lernfortschritt mit ease_factor, interval und repetitions
verfolgt. Bei jeder Antwort wird das Schedule aktualisiert (next_review = jetzt + interval).

Quality-Mapping aus dem Grading:
    correct → 5
    close   → 3
    wrong   → 1
    empty   → nicht geloggt
"""
from __future__ import annotations
import time
import sqlite3
from typing import Any


SECONDS_PER_DAY = 86400


def quality_from_verdict(verdict: str) -> int | None:
    return {"correct": 5, "close": 3, "wrong": 1, "empty": None}.get(verdict, None)


def sm2_update(ease_factor: float, interval_days: float, repetitions: int,
               quality: int) -> tuple[float, float, int]:
    """Standard SM-2 (Pavel Wozniak). Quality 0..5."""
    if quality < 3:
        repetitions = 0
        interval_days = 1.0
    else:
        if repetitions == 0:
            interval_days = 1.0
        elif repetitions == 1:
            interval_days = 6.0
        else:
            interval_days = round(interval_days * ease_factor, 2)
        repetitions += 1
    # Ease-Factor-Update
    ease_factor = ease_factor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    ease_factor = max(1.3, ease_factor)
    return ease_factor, interval_days, repetitions


def record_answer(conn: sqlite3.Connection, *, user_id: str, term_id: str,
                  verdict: str) -> dict[str, Any] | None:
    """Aktualisiert term_progress für (user_id, term_id) auf Basis des Verdicts.
    Liefert den neuen Zustand oder None, wenn nicht zu schedulen."""
    quality = quality_from_verdict(verdict)
    if quality is None or not term_id:
        return None
    row = conn.execute(
        "SELECT ease_factor, interval_days, repetitions FROM term_progress "
        "WHERE user_id = ? AND term_id = ?", (user_id, term_id)).fetchone()
    if row is None:
        ef, intv, reps = 2.5, 0.0, 0
    else:
        ef = float(row["ease_factor"])
        intv = float(row["interval_days"])
        reps = int(row["repetitions"])
    new_ef, new_intv, new_reps = sm2_update(ef, intv, reps, quality)
    now = time.time()
    next_review = now + new_intv * SECONDS_PER_DAY
    conn.execute(
        """INSERT INTO term_progress
                (user_id, term_id, ease_factor, interval_days, repetitions,
                 next_review, last_review, last_quality)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(user_id, term_id) DO UPDATE SET
                ease_factor = excluded.ease_factor,
                interval_days = excluded.interval_days,
                repetitions = excluded.repetitions,
                next_review = excluded.next_review,
                last_review = excluded.last_review,
                last_quality = excluded.last_quality""",
        (user_id, term_id, new_ef, new_intv, new_reps,
         next_review, now, quality))
    conn.commit()
    return {
        "term_id": term_id, "ease_factor": new_ef,
        "interval_days": new_intv, "repetitions": new_reps,
        "next_review": next_review, "quality": quality,
    }


def due_terms(conn: sqlite3.Connection, user_id: str, limit: int = 50) -> list[str]:
    """Begriffe, die jetzt zur Wiederholung anstehen, älteste zuerst."""
    now = time.time()
    rows = conn.execute(
        """SELECT term_id FROM term_progress
           WHERE user_id = ? AND (next_review IS NULL OR next_review <= ?)
           ORDER BY next_review ASC LIMIT ?""",
        (user_id, now, limit)).fetchall()
    return [r["term_id"] for r in rows]


def progress_stats(conn: sqlite3.Connection, user_id: str) -> dict[str, Any]:
    """Liefert Übersicht: fällig jetzt, in Bearbeitung, gelernt."""
    now = time.time()
    cur = conn.execute(
        """SELECT
              SUM(CASE WHEN next_review IS NULL OR next_review <= ? THEN 1 ELSE 0 END) AS due,
              SUM(CASE WHEN next_review > ? THEN 1 ELSE 0 END) AS scheduled,
              SUM(CASE WHEN repetitions >= 3 THEN 1 ELSE 0 END) AS mastered,
              COUNT(*) AS tracked
           FROM term_progress WHERE user_id = ?""", (now, now, user_id)).fetchone()
    return {
        "due": int(cur["due"] or 0),
        "scheduled": int(cur["scheduled"] or 0),
        "mastered": int(cur["mastered"] or 0),
        "tracked": int(cur["tracked"] or 0),
    }


def progress_for_terms(conn: sqlite3.Connection, user_id: str,
                       term_ids: list[str]) -> dict[str, dict]:
    if not term_ids:
        return {}
    placeholders = ",".join("?" * len(term_ids))
    rows = conn.execute(
        f"""SELECT term_id, ease_factor, interval_days, repetitions, next_review, last_quality
            FROM term_progress
            WHERE user_id = ? AND term_id IN ({placeholders})""",
        (user_id, *term_ids)).fetchall()
    return {r["term_id"]: dict(r) for r in rows}
