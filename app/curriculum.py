"""Curriculum-Logik: Stufen-Übersicht mit Fortschritt + Freischalt-Regeln.

Eine Stufe gilt als ABGESCHLOSSEN, wenn mindestens 80% ihrer Begriffe
"sicher" sind (≥ 2 Versuche und Trefferquote ≥ 80% oder SM-2-Repetitions ≥ 3).

Nachfolge­stufen werden GESPERRT angezeigt, solange die vorhergehende
nicht abgeschlossen ist — können aber per Klick „trotzdem üben" geöffnet werden.
"""
from __future__ import annotations
import sqlite3
from typing import Any
from . import data

STAGE_TITLES = {
    1: "Orientierung — Wer steht wo?",
    2: "Griffe, Angriffe, Bewegung",
    3: "Kontrollfamilien (ikkyo–gokyo)",
    4: "Wurf-Familien",
    5: "Prinzipien",
    6: "Waffen-Grundlagen",
    7: "Stil- und Linienhinweise (Walter-Linse)",
}

STAGE_INTROS = {
    1: "Die wichtigsten Begriffe: uke, nage, Stand, Richtung, erste Angriffe.",
    2: "Griff-Varianten, ushiro-Angriffe, Ukemi-Grundlagen, Schrittarten.",
    3: "Die fünf klassischen Haltetechniken systematisch.",
    4: "Die großen Wurftechniken kennen und unterscheiden.",
    5: "Was hinter den Techniken wirkt: kokyu, kuzushi, awase, zanshin.",
    6: "Bokken, jo, tanto — Basis und Transfer.",
    7: "Walter-Linse, Stil­hinweise, vertiefende Lesarten.",
}


def stage_summary(conn: sqlite3.Connection, user_id: str, level: int) -> dict[str, Any]:
    terms = data.terms_by_level(level)
    n_terms = len(terms)
    if n_terms == 0:
        return {"level": level, "n_terms": 0, "practiced": 0, "completed": 0,
                "percent": 0.0, "avg_accuracy": None, "is_complete": False,
                "title": STAGE_TITLES.get(level, f"Stufe {level}"),
                "intro": STAGE_INTROS.get(level, "")}
    term_ids = [t["id"] for t in terms]
    placeholders = ",".join("?" * len(term_ids))
    rows = conn.execute(
        f"""SELECT term_id, AVG(score) AS avg_score, COUNT(*) AS n_attempts
            FROM attempts
            WHERE user_id = ? AND term_id IN ({placeholders})
            GROUP BY term_id""", (user_id, *term_ids)).fetchall()
    practiced = {r["term_id"]: dict(r) for r in rows}
    # SM-2 Repetitions berücksichtigen
    sm2_rows = conn.execute(
        f"""SELECT term_id, repetitions FROM term_progress
            WHERE user_id = ? AND term_id IN ({placeholders})""",
        (user_id, *term_ids)).fetchall()
    reps = {r["term_id"]: int(r["repetitions"] or 0) for r in sm2_rows}
    n_practiced = len(practiced)
    completed = 0
    accuracies: list[float] = []
    for tid in term_ids:
        p = practiced.get(tid)
        if p and p.get("avg_score") is not None:
            accuracies.append(p["avg_score"])
            if p["n_attempts"] >= 2 and p["avg_score"] >= 0.8:
                completed += 1
                continue
        if reps.get(tid, 0) >= 3:
            completed += 1
    avg = sum(accuracies) / len(accuracies) if accuracies else None
    percent = completed / n_terms * 100.0
    return {
        "level": level,
        "n_terms": n_terms,
        "practiced": n_practiced,
        "completed": completed,
        "percent": percent,
        "avg_accuracy": avg,
        "is_complete": percent >= 80.0,
        "title": STAGE_TITLES.get(level, f"Stufe {level}"),
        "intro": STAGE_INTROS.get(level, ""),
    }


def all_stages(conn: sqlite3.Connection, user_id: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    prev_complete = True
    for lvl in sorted(data.levels()):
        s = stage_summary(conn, user_id, lvl)
        s["locked"] = (not prev_complete) and (lvl > 1)
        out.append(s)
        if not s["is_complete"]:
            prev_complete = False
    return out


def stage_terms_with_progress(conn: sqlite3.Connection, user_id: str,
                              level: int) -> list[dict[str, Any]]:
    terms = data.terms_by_level(level)
    if not terms:
        return []
    term_ids = [t["id"] for t in terms]
    placeholders = ",".join("?" * len(term_ids))
    rows = conn.execute(
        f"""SELECT term_id, AVG(score) AS avg_score, COUNT(*) AS n_attempts
            FROM attempts
            WHERE user_id = ? AND term_id IN ({placeholders})
            GROUP BY term_id""", (user_id, *term_ids)).fetchall()
    by_id = {r["term_id"]: dict(r) for r in rows}
    sm2_rows = conn.execute(
        f"""SELECT term_id, repetitions, next_review FROM term_progress
            WHERE user_id = ? AND term_id IN ({placeholders})""",
        (user_id, *term_ids)).fetchall()
    sm2 = {r["term_id"]: dict(r) for r in sm2_rows}
    out: list[dict[str, Any]] = []
    for t in terms:
        p = by_id.get(t["id"], {})
        s = sm2.get(t["id"], {})
        out.append({
            **t,
            "n_attempts": int(p.get("n_attempts") or 0),
            "avg_score": p.get("avg_score"),
            "repetitions": int(s.get("repetitions") or 0),
            "next_review": s.get("next_review"),
        })
    return out
