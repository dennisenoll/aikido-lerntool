"""Content loader: liest terms.json einmalig beim App-Start und stellt Lookups bereit.

Design-Entscheidung: terms.json bleibt die Source of Truth. Kein ORM, keine
redundante DB-Spiegelung der Inhalte. Nur Attempts/Sessions gehen in SQLite (siehe db.py).
"""
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
from typing import Any
from flask import Flask, current_app


_CACHE: dict[str, Any] = {}


def init_app(app: Flask) -> None:
    load(app.config["SEED_FILE"])


def load(seed_path: str | Path) -> dict[str, Any]:
    p = Path(seed_path)
    raw = json.loads(p.read_text(encoding="utf-8"))
    _CACHE["version"] = raw.get("version", 1)
    _CACHE["meta"] = raw.get("meta", {})
    _CACHE["sources_index"] = raw.get("sources_index", {})
    _CACHE["terms"] = raw["terms"]
    _CACHE["terms_by_id"] = {t["id"]: t for t in raw["terms"]}
    _CACHE["confusion_pairs"] = raw.get("confusion_pairs", [])
    # Alias-Index für Normalisierung: zwei Pässe, damit der Term-Name immer gewinnt
    alias_index: dict[str, str] = {}
    # Pass 1: echte term-Namen + ids
    for t in raw["terms"]:
        _register_alias(alias_index, t["term"], t["id"])
        _register_alias(alias_index, t["id"], t["id"])
        if t.get("romaji"):
            _register_alias(alias_index, t["romaji"], t["id"])
    # Pass 2: Aliase — nur, wenn sie nicht bereits von einem Term-Namen belegt sind
    for t in raw["terms"]:
        for a in t.get("aliases", []) or []:
            _register_alias(alias_index, a, t["id"])
    _CACHE["alias_index"] = alias_index
    return _CACHE


def _register_alias(index: dict[str, str], form: str, term_id: str) -> None:
    from .normalize import normalize_answer
    k = normalize_answer(form)
    if k and k not in index:
        index[k] = term_id


def all_terms() -> list[dict[str, Any]]:
    return list(_CACHE.get("terms", []))


def term_by_id(term_id: str) -> dict[str, Any] | None:
    return _CACHE.get("terms_by_id", {}).get(term_id)


def terms_by_level(level: int) -> list[dict[str, Any]]:
    return [t for t in all_terms() if t.get("level") == level]


def terms_by_category(category: str) -> list[dict[str, Any]]:
    return [t for t in all_terms() if t.get("category") == category]


def confusion_pairs() -> list[dict[str, Any]]:
    return list(_CACHE.get("confusion_pairs", []))


def alias_index() -> dict[str, str]:
    return dict(_CACHE.get("alias_index", {}))


def sources_index() -> dict[str, Any]:
    return dict(_CACHE.get("sources_index", {}))


def source_by_ref(ref: str) -> dict[str, Any] | None:
    return _CACHE.get("sources_index", {}).get(ref)


def resolve_sources(term: dict[str, Any]) -> list[dict[str, Any]]:
    """Löst source-Referenzen (z.B. 'S1', 'P5') zu vollen Einträgen auf."""
    out = []
    for ref in term.get("sources", []) or []:
        if isinstance(ref, str):
            full = source_by_ref(ref)
            if full:
                out.append({**full, "ref": ref})
            else:
                out.append({"ref": ref, "title": ref, "type": "unknown"})
        elif isinstance(ref, dict):
            out.append(ref)
    return out


def categories() -> list[str]:
    return sorted({t["category"] for t in all_terms() if t.get("category")})


def levels() -> list[int]:
    return sorted({t["level"] for t in all_terms() if t.get("level") is not None})
