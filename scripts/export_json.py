"""Exportiert die Lerninhalte + Fortschrittsdaten als JSON-Datei.

Nutzung:
    python scripts/export_json.py [ziel.json]
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app, data as appdata, db as appdb


def export(target: Path) -> None:
    app = create_app()
    with app.app_context():
        content = {
            "terms": appdata.all_terms(),
            "confusion_pairs": appdata.confusion_pairs(),
            "sources_index": appdata.sources_index(),
            "progress": {
                "overall": appdb.overall_stats(),
                "per_term": appdb.stats_by_term(),
                "recent": appdb.recent_attempts(200),
            },
        }
    target.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"→ exportiert nach {target}  ({len(content['terms'])} Terms)")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "export.json"
    export(target)
