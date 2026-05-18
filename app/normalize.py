"""Normalisierung und tolerante Vergleichslogik für freie Nutzer-Eingaben.

Regeln:
- trim + lowercase
- Diakritika entfernen (ō→o, ū→u, é→e)
- Bindestrich / Unterstrich / Whitespace als gleichwertig
- Klammerinhalte wie "(Variante)" werden ignoriert
"""
from __future__ import annotations
import re
import unicodedata


_PAREN = re.compile(r"\s*\([^)]*\)\s*")
_SEPARATORS = re.compile(r"[\s_\-]+")


def strip_diacritics(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def normalize_answer(text: str | None) -> str:
    if not text:
        return ""
    t = text.strip().lower()
    t = _PAREN.sub(" ", t)
    t = strip_diacritics(t)
    # Einheitlicher Kanon: alle Trenner weg, Wörter aneinander
    t = _SEPARATORS.sub("", t)
    return t


def normalize_keep_spaces(text: str | None) -> str:
    """Variante die Whitespace als Einzel-Space behält (für Phrase-Vergleiche)."""
    if not text:
        return ""
    t = text.strip().lower()
    t = _PAREN.sub(" ", t)
    t = strip_diacritics(t)
    t = re.sub(r"[_\-]+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(
                prev[j] + 1,
                cur[j - 1] + 1,
                prev[j - 1] + (0 if ca == cb else 1),
            ))
        prev = cur
    return prev[-1]


def is_close(a: str, b: str, max_dist: int = 1) -> bool:
    """Für sehr kurze Tokens max. 1 Distanz tolerieren."""
    a, b = normalize_answer(a), normalize_answer(b)
    if not a or not b:
        return False
    if abs(len(a) - len(b)) > max_dist:
        return False
    return levenshtein(a, b) <= max_dist
