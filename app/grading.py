"""Bewertungslogik — akzeptiert, fast-akzeptiert, abgelehnt, inkl. Feedback.

Das Grading liefert ein reiches Feedback-Objekt, damit das Frontend eine
didaktische Rückmeldung geben kann (richtig/fast/falsch + warum + Kontrast).
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any
from . import data
from .normalize import normalize_answer, levenshtein

_STRIP_CHARS = '.:;()-—„"\'!?»«'


@dataclass
class GradingResult:
    verdict: str                       # "correct" | "close" | "wrong" | "empty"
    user_answer: str = ""
    canonical_answer: str = ""
    matched_term_id: str | None = None
    explanation: str = ""
    contrasts: list[dict[str, Any]] = field(default_factory=list)
    follow_up: str | None = None
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def grade_term_answer(user_answer: str, expected_term_id: str) -> GradingResult:
    """Nutzer sollte einen bestimmten Term nennen (Modus C, E, F, Szenario)."""
    t = data.term_by_id(expected_term_id)
    if not t:
        return GradingResult(verdict="wrong", user_answer=user_answer,
                             explanation="Referenz-Term nicht gefunden.")
    if not user_answer or not user_answer.strip():
        return GradingResult(verdict="empty", canonical_answer=t["term"],
                             explanation=_explain(t))

    norm = normalize_answer(user_answer)
    idx = data.alias_index()
    hit_id = idx.get(norm)
    if hit_id == expected_term_id:
        return GradingResult(
            verdict="correct", user_answer=user_answer,
            canonical_answer=t["term"], matched_term_id=hit_id,
            explanation=_explain(t), contrasts=_contrasts(t),
            follow_up=_follow_up(t), score=1.0,
        )

    if hit_id and hit_id != expected_term_id:
        wrong_term = data.term_by_id(hit_id)
        return GradingResult(
            verdict="wrong", user_answer=user_answer,
            canonical_answer=t["term"], matched_term_id=hit_id,
            explanation=(f"Deine Antwort zeigt auf '{wrong_term['term']}'. "
                         f"Gesucht war: '{t['term']}' — {t.get('short_definition_de','')}"),
            contrasts=_contrasts(t), follow_up=_follow_up(t), score=0.0,
        )

    # Fuzzy — nur bei kurzen Begriffen und Distanz 1
    canonical_norm = normalize_answer(t["term"])
    if canonical_norm and abs(len(norm) - len(canonical_norm)) <= 1:
        d = levenshtein(norm, canonical_norm)
        if d == 1:
            return GradingResult(
                verdict="close", user_answer=user_answer,
                canonical_answer=t["term"],
                explanation=(f"Fast richtig. Korrekt geschrieben: '{t['term']}'. "
                             f"{t.get('short_definition_de','')}"),
                contrasts=_contrasts(t), follow_up=_follow_up(t), score=0.5,
            )

    return GradingResult(
        verdict="wrong", user_answer=user_answer,
        canonical_answer=t["term"],
        explanation=(f"Gesucht war: '{t['term']}' — {t.get('short_definition_de','')}"),
        contrasts=_contrasts(t), follow_up=_follow_up(t), score=0.0,
    )


def grade_meaning_answer(user_answer: str, term_id: str) -> GradingResult:
    """Nutzer erklärt die Bedeutung des Terms (Modus B).
    Keyword-Match gegen Kernelemente der Definition. Tolerant."""
    t = data.term_by_id(term_id)
    if not t:
        return GradingResult(verdict="wrong", explanation="Referenz-Term nicht gefunden.")
    if not user_answer or not user_answer.strip():
        return GradingResult(verdict="empty", canonical_answer=_canonical_meaning(t),
                             explanation=_explain(t))

    keywords = _meaning_keywords(t)
    user_norm = normalize_answer(user_answer)
    hits = sum(1 for kw in keywords if kw and normalize_answer(kw) in user_norm)
    ratio = hits / max(1, min(3, len(keywords)))

    if ratio >= 1.0:
        verdict = "correct"
        score = 1.0
    elif ratio >= 0.5:
        verdict = "close"
        score = 0.5
    else:
        verdict = "wrong"
        score = 0.0

    return GradingResult(
        verdict=verdict, user_answer=user_answer,
        canonical_answer=_canonical_meaning(t),
        matched_term_id=term_id,
        explanation=_explain(t), contrasts=_contrasts(t),
        follow_up=_follow_up(t), score=score,
    )


def grade_mc(selected_id: str | None, correct_id: str) -> GradingResult:
    t = data.term_by_id(correct_id)
    canonical = t["term"] if t else correct_id
    if not selected_id:
        return GradingResult(verdict="empty", canonical_answer=canonical,
                             explanation=_explain(t) if t else "")
    if selected_id == correct_id:
        return GradingResult(verdict="correct", user_answer=selected_id,
                             canonical_answer=canonical, matched_term_id=selected_id,
                             explanation=_explain(t) if t else "",
                             contrasts=_contrasts(t) if t else [],
                             follow_up=_follow_up(t) if t else None, score=1.0)
    picked = data.term_by_id(selected_id)
    reason = ""
    if picked and t:
        reason = (f"Deine Wahl: '{picked['term']}' — {picked.get('short_definition_de','')}. "
                  f"Gesucht: '{t['term']}' — {t.get('short_definition_de','')}")
    return GradingResult(verdict="wrong", user_answer=selected_id,
                         canonical_answer=canonical, matched_term_id=selected_id,
                         explanation=reason or (_explain(t) if t else ""),
                         contrasts=_contrasts(t) if t else [],
                         follow_up=_follow_up(t) if t else None, score=0.0)


def grade_contrast(user_answer: str, term_a_id: str, term_b_id: str) -> GradingResult:
    """Nutzer beschreibt den Unterschied zwischen zwei Termen (Modus D).
    Akzeptiert, wenn Kernmerkmale beider Termen berührt werden."""
    a = data.term_by_id(term_a_id)
    b = data.term_by_id(term_b_id)
    if not a or not b:
        return GradingResult(verdict="wrong", explanation="Term(e) nicht gefunden.")
    if not user_answer or not user_answer.strip():
        return GradingResult(verdict="empty",
                             canonical_answer=f"{a['term']} vs. {b['term']}",
                             explanation=_contrast_explanation(a, b))

    u = normalize_answer(user_answer)
    # Keywords aus a und b — aber: Wörter, die in BEIDEN Definitionen vorkommen,
    # sind nicht trennscharf. Entfernen wir sie aus der Zählung.
    keys_a_all = [k for k in _meaning_keywords(a) if k]
    keys_b_all = [k for k in _meaning_keywords(b) if k]
    set_a = {normalize_answer(k) for k in keys_a_all}
    set_b = {normalize_answer(k) for k in keys_b_all}
    shared = set_a & set_b
    keys_a = [k for k in keys_a_all if normalize_answer(k) not in shared]
    keys_b = [k for k in keys_b_all if normalize_answer(k) not in shared]
    hits_a = sum(1 for k in keys_a if normalize_answer(k) in u)
    hits_b = sum(1 for k in keys_b if normalize_answer(k) in u)
    touches_both = hits_a >= 1 and hits_b >= 1
    strong = hits_a >= 2 and hits_b >= 2

    if touches_both and strong:
        verdict = "correct"; score = 1.0
    elif touches_both:
        verdict = "close"; score = 0.6
    elif hits_a or hits_b:
        verdict = "close"; score = 0.3
    else:
        verdict = "wrong"; score = 0.0

    return GradingResult(
        verdict=verdict, user_answer=user_answer,
        canonical_answer=f"{a['term']} vs. {b['term']}",
        explanation=_contrast_explanation(a, b),
        follow_up=f"Wie würdest du {a['term']} einem Anfänger in einem Satz erklären?",
        score=score,
    )


def _meaning_keywords(t: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for field_name in ("literal_gloss", "short_definition_de", "functional_meaning_de",
                       "observable_marker"):
        v = t.get(field_name) or ""
        for token in v.replace("/", " ").replace(",", " ").replace(";", " ").split():
            tok = token.strip(_STRIP_CHARS)
            if len(tok) >= 5:
                out.append(tok)
    seen = set()
    uniq = []
    for k in out:
        kn = normalize_answer(k)
        if kn and kn not in seen:
            seen.add(kn); uniq.append(k)
    return uniq[:10]


def _canonical_meaning(t: dict[str, Any]) -> str:
    return t.get("short_definition_de") or t.get("literal_gloss") or t["term"]


def _explain(t: dict[str, Any] | None) -> str:
    if not t:
        return ""
    parts = [t.get("short_definition_de", "")]
    if t.get("functional_meaning_de"):
        parts.append(t["functional_meaning_de"])
    if t.get("observable_marker"):
        parts.append(f"Beobachtbar: {t['observable_marker']}")
    return "  ".join(p for p in parts if p)


def _contrasts(t: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not t:
        return []
    out = []
    for cid in (t.get("contrast_terms") or t.get("common_confusions") or []):
        c = data.term_by_id(cid)
        if c:
            out.append({
                "id": c["id"], "term": c["term"],
                "short_definition_de": c.get("short_definition_de", ""),
            })
    return out


def _follow_up(t: dict[str, Any] | None) -> str | None:
    if not t:
        return None
    if t.get("common_misunderstanding"):
        misund = t['common_misunderstanding']
        return f'Kleine Gegenfrage: Warum ist die typische Fehldeutung — „{misund}“ — hier unvollständig?'
    contrasts = t.get("contrast_terms") or []
    if contrasts:
        other = data.term_by_id(contrasts[0])
        if other:
            return f"Wie würdest du {t['term']} von {other['term']} in einem Satz unterscheiden?"
    return None


def _contrast_explanation(a: dict[str, Any], b: dict[str, Any]) -> str:
    return (f"{a['term']}: {a.get('short_definition_de','')}\n"
            f"{b['term']}: {b.get('short_definition_de','')}\n"
            f"Kern­unterschied: {a.get('observable_marker') or ''} "
            f"↔ {b.get('observable_marker') or ''}")
