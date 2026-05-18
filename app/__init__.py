"""Aikido-Lerntool — Flask App Factory."""
from __future__ import annotations
import os
from pathlib import Path
from flask import Flask

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SEED_FILE = DATA_DIR / "seed" / "terms.json"
DB_FILE = DATA_DIR / "app.db"


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(
        __name__,
        instance_relative_config=False,
        template_folder="templates",
        static_folder="static",
    )
    app.config.update(
        SECRET_KEY=os.environ.get("AIKIDO_SECRET", "local-dev-not-secret"),
        SEED_FILE=str(SEED_FILE),
        DB_FILE=str(DB_FILE),
        JSON_AS_ASCII=False,
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)

    from . import data, db, routes, videos
    data.init_app(app)
    db.init_app(app)
    routes.register(app)
    # Jinja-Filter für Video-Embed-URL
    app.jinja_env.filters["yt_embed"] = videos.yt_embed_url
    app.jinja_env.filters["yt_id"] = videos.yt_embed_id
    return app
