# Aikido-Lerntool

Lokales, deutschsprachiges Lerntool für Aikido-Terminologie. Kein Flashcard-Klicker, sondern ein didaktisch klarer Trainer für Begriffe, Kontraste und funktionale Bedeutung — mit einer **operationalisierten Walter-Linse** (Gerhard Walter, Aikido-Zen Berlin), die Begriffe auf beobachtbare Bewegung zurückführt statt in Mystik auszuweichen.

- **Lokal-first**, Single-User, keine Auth, SQLite.
- **Python 3 + Flask + SQLite + vanilla HTML/JS.** Keine Node-Toolchain, kein Build-Step.
- **CLI-Fallback**, falls Browser nicht erwünscht.
- **65+ Begriffe, Stufen 1–6, 25 Verwechslungs­paare**, strukturiert nach [CONTENT_MODEL](docs/CONTENT_MODEL.md).

## Schnellstart

```bash
pip install -r requirements.txt
python -m app           # Web-UI auf http://127.0.0.1:5055
python -m cli.main      # CLI-Fallback
python -m pytest        # Tests (43)
```

Ausführlicher: [QUICKSTART.md](QUICKSTART.md). Übergabe: [HANDOVER.md](HANDOVER.md).

## Was drinsteckt

| Bereich | Inhalt |
|---|---|
| **Content** | `data/seed/terms.json` — Source of Truth: 71 Terms, Kategorien, Kontraste, Quellen, Walter-Linse |
| **Backend** | `app/` — App-Factory, Content-Loader, Normalize, Grading, Quiz-Generator, DB, Routes |
| **Frontend** | `app/templates/` + `app/static/` — Glossar, Term-Detail, Quiz, Fortschritt |
| **CLI** | `cli/main.py` — dieselbe Logik, Terminal-UI |
| **Tests** | `tests/` — 43 pytest-Tests: Normalisierung, Grading, Seed-Integrität, Routen, Quiz-Generatoren |
| **Docs** | `docs/` — Quellen, Recherche-Log, Datenmodell, Walter-Linse, offene Fragen |

## Lernmodi (MVP)

- **Glossar** — blättern, filtern (Stufe, Kategorie, Volltextsuche).
- **Bedeutung → Begriff** (freie Eingabe + Multiple Choice).
- **Begriff → Bedeutung** (freie Erklärung + Multiple Choice).
- **Kontrast** — „Worin unterscheiden sich A und B?"
- **Szenario** — „Uke greift dein Handgelenk mit einer Hand." → Begriff nennen.
- **Links/Rechts-Drill** — migi/hidari, ai/gyaku, omote/ura, mae/ushiro.
- **Wahr/Falsch** — Aussage mit gezielter Fehldeutung.
- **Session (Zufallsmix / Schwächen-Fokus)** — adaptives Training nach Fortschritt.

## Didaktische Leitlinie

- Jede Mikrolerneinheit = ein Begriff oder ein Kontrast.
- Nach jeder Antwort: kurzes Urteil, richtige Lösung, Erklärung, Kontrastbegriffe, Gegenfrage zur Fehldeutung.
- Walter-Linse als **optionaler, ausklappbarer** Zusatz — nie Haupt­definition. Details: [GERD_WALTER_LENS.md](docs/GERD_WALTER_LENS.md).

## Status

MVP voll lauffähig. 43 Tests grün. Smoketest (Web + CLI) durchgeführt. Offene Punkte in [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md).

## Deployment auf Render (kostenlos, dauerhafter Link)

Die App ist Render-ready (`Procfile`, `render.yaml`, `runtime.txt`, `gunicorn` in `requirements.txt`).

### Einmal-Setup

1. **GitHub-Account** + neues Repo `aikido-lerntool` (leer, ohne README) anlegen — https://github.com/new
2. Lokal im Projekt­ordner:
   ```bash
   git remote add origin https://github.com/DEIN_USERNAME/aikido-lerntool.git
   git branch -M main
   git push -u origin main
   ```
3. **Render-Account** auf https://render.com (login mit GitHub)
4. „**New +**" → „**Blueprint**" → Repo wählen → Render erkennt `render.yaml` automatisch → „**Apply**"
5. Nach ~3–5 min läuft die App unter `https://aikido-lerntool.onrender.com` (oder ähnlicher URL).

### Wichtige Hinweise

- **Free-Plan**: erste Anfrage nach Pause dauert ~15 s (Cold-Start), danach schnell.
- **Filesystem ist ephemer**: bei Deploy/Restart geht `data/app.db` verloren — also auch der Fortschritt. Für persistente Nutzer­daten: Render-Disk (kostenpflichtig) oder PostgreSQL anbinden.
- **Multi-User-Problem**: alle Besucher teilen aktuell denselben Fortschritt (eine SQLite). Für echte Mehrbenutzer-Tauglichkeit muss eine Cookie-/Session-basierte User-ID ergänzt werden — siehe `docs/OPEN_QUESTIONS.md`.
- **Region**: `frankfurt` voreingestellt (DE-nah). Anpassbar in `render.yaml`.
