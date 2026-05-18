PY ?= python

.PHONY: install run cli test export clean

install:
	$(PY) -m pip install -r requirements.txt

run:
	$(PY) -m app

cli:
	$(PY) -m cli.main

test:
	$(PY) -m pytest

export:
	$(PY) scripts/export_json.py export.json

clean:
	rm -rf __pycache__ */__pycache__ .pytest_cache data/app.db data/app.db-journal
