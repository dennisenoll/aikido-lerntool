# QUICKSTART

## Voraussetzungen

- Python 3.10+ (getestet mit 3.14)
- `pip`
- optional: `make`

### Windows-Hinweis: „Python was not found"

Wenn `python -m app` die Microsoft-Store-Seite öffnet oder meldet „Python was not found":

1. **Einfachste Lösung — py-Launcher nutzen:**
   ```cmd
   py -m app
   py -m cli.main
   py -m pytest
   py -m pip install -r requirements.txt
   ```
2. Oder `run.bat` / `cli.bat` aus diesem Ordner ausführen — sie erkennen den richtigen Python-Interpreter automatisch.
3. Dauerhaft beheben: Einstellungen → Apps → Erweiterte App-Einstellungen → **App-Ausführungsaliase** → `python.exe` und `python3.exe` AUS. Danach funktioniert `python -m app` direkt.
4. Falls Python unter `%LOCALAPPDATA%\Python\bin\` liegt (z. B. von python.org installiert):
   ```cmd
   "%LOCALAPPDATA%\Python\bin\python.exe" -m app
   ```

## Installation

```bash
cd "F:/CLAUDE CODE F/AIKIDO LERNTOOL"
pip install -r requirements.txt
```

`requirements.txt` enthält nur `Flask` und `pytest`. Bewusst minimal.

## Starten

### Web-App

```bash
python -m app
# oder
./run.sh      # Linux/macOS/Git Bash
run.bat       # Windows cmd
make run
```

Öffne http://127.0.0.1:5055 im Browser.

### CLI-Fallback

```bash
python -m cli.main
# oder
./cli.sh
cli.bat
make cli
```

Im CLI-Prompt:

| Kommando | Wirkung |
|---|---|
| *(leer)* Enter | Nächste Frage im aktuellen Modus |
| `:mode mixed \| mc_meaning_to_term \| meaning_to_term \| scenario \| contrast \| lr_drill \| term_to_meaning \| true_false` | Modus wechseln |
| `:level 1..6` | Curriculum-Stufe einschränken (leer = alle) |
| `:category <name>` | Kategorie einschränken (z. B. `grip`, `principle`) |
| `:glossar [suchtext]` | Glossar browsen |
| `:term <id>` | Einzelnen Begriff ansehen |
| `:stats` | Fortschritt anzeigen |
| `:help` | Hilfe |
| `:quit` | Beenden |

## Tests

```bash
python -m pytest
# oder
make test
```

Erwartet: **43 passed** in < 2 s.

## Export

```bash
python scripts/export_json.py export.json
# oder
make export
```

Erzeugt `export.json` mit Content + Fortschritt.

## Datenlage

- **Source of Truth**: `data/seed/terms.json` — direkt editierbar.
- **Fortschrittsdaten**: `data/app.db` — SQLite, wird beim ersten Start angelegt.
- Nach Änderungen an `terms.json` reicht ein Neustart der App; es gibt **keine Content-Spiegelung in SQLite**.

## Typische Lernschleife

1. Start: `python -m app`
2. Browser: Glossar überfliegen (5 Minuten), eine Stufe wählen.
3. Üben → Modus „Zufallsmix" Level 1.
4. 10–20 Fragen. Schwächen zeigen sich unter „Fortschritt".
5. Schwächen gezielt nachlesen (Term-Detail) oder mit Kontrast-Modus üben.
6. Später CLI: während Notizen machen, kurze Runden (`:mode mixed`, leere Enter-Taste für nächste Frage).
