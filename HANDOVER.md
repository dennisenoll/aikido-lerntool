# HANDOVER — Übergabe an den nächsten Agenten / Entwickler

Stand: 2026-04-22. MVP lauffähig, 43 Tests grün, Smoketest erfolgreich.

## 1. Was dieses Projekt *ist* und *nicht ist*

**Ist** ein fokussiertes, lokales Lernsystem für Aikido-Terminologie. Es optimiert nicht Auflistungs­breite, sondern **didaktische Klarheit** — jeder Eintrag ist so modelliert, dass Begriff, Bedeutung, Kontrast, Fehldeutung, beobachtbares Merkmal und Quelle zusammen­gehören.

**Ist nicht**: Meditationsportal, Marketing-Auftritt, Video-Archiv, Social-Feature, Spaced-Repetition-System (bewusst nicht im MVP).

## 2. Architektur auf einer Seite

```
F:/CLAUDE CODE F/AIKIDO LERNTOOL/
├── app/                        Python/Flask-App
│   ├── __init__.py             App-Factory
│   ├── __main__.py             python -m app
│   ├── data.py                 terms.json → In-Memory-Lookup
│   ├── normalize.py            Normalisierung + Levenshtein
│   ├── grading.py              Antwortbewertung (6 grade_*-Funktionen)
│   ├── quiz.py                 Fragengeneratoren (8 Modi)
│   ├── db.py                   SQLite für Attempts/Sessions
│   ├── routes.py               HTML-Views + JSON-API
│   ├── templates/              Jinja2 (base, index, glossar, term, quiz, progress, 404)
│   └── static/
│       ├── css/style.css       schlicht, textzentriert, responsive
│       └── js/app.js + quiz.js
├── cli/main.py                 CLI gegen dieselbe DB
├── data/
│   ├── seed/terms.json         SOURCE OF TRUTH — 71 Terms, 25 confusion_pairs, sources_index
│   └── app.db                  wird zur Laufzeit angelegt
├── docs/
│   ├── SOURCES.md              Quellenliste, Typisierung
│   ├── RESEARCH_LOG.md         Chronologisches Protokoll + ADRs
│   ├── CONTENT_MODEL.md        Datenmodell, Kategorien, Stufen, Verwechslungspaare, Fragetypen
│   ├── GERD_WALTER_LENS.md     Operationalisierung der Walter-Linse
│   └── OPEN_QUESTIONS.md       zu verifizierende / spätere Punkte
├── tests/                      pytest — Normalisierung, Grading, Seed, Routen, Quiz
├── scripts/export_json.py      Content + Fortschritt als JSON ausspielen
├── run.sh / run.bat / cli.sh / cli.bat / Makefile
├── requirements.txt            Flask + pytest — sonst nichts
├── pytest.ini
├── README.md / QUICKSTART.md / HANDOVER.md (dieses Dokument)
```

### Datenfluss

```
terms.json  ─ beim App-Start geladen ─→  app.data (In-Memory Lookup)
                                               │
                                               ▼
/api/question ─→ app.quiz.generate(mode)  ─→  renderbare Frage
/api/answer   ─→ app.grading.grade_*()    ─→  GradingResult → SQLite (app.db) → JSON
/glossar,/term,/progress  → Jinja-Templates rendern Inhalte aus app.data / app.db
```

**Keine Content-Spiegelung in SQLite** — das ist bewusst: terms.json bleibt unverändert die Source of Truth, SQLite hält nur Nutzer-Fortschritt.

## 3. Was als Nächstes sinnvoll ist

Siehe `docs/OPEN_QUESTIONS.md` für Inhalts- und Technik-Punkte. Zusätzliche Entwicklungs­ideen, grob priorisiert:

1. **Content-Verifikation durch einen Menschen** (Aikidoka) — `confidence: "medium"`-Einträge prüfen, Kanji ergänzen (Feld ist bewusst `null`, um Halluzinationen zu vermeiden).
2. **Spaced Repetition** (SM-2 oder simpel: "nicht gewusst → morgen, gewusst → in 3 Tagen") in `db.py` + Quiz-Generator.
3. **Audio / Kanji-Anzeige** — Aussprache­dateien oder verifiziertes Kanji je Term.
4. **Adaptive Stufen­freigabe** — Stufe 2 erst freischalten, wenn Stufe 1 ≥ 80 %.
5. **Waza-Kombinator** — „katate-dori shiho-nage (omote / ura)" als zusammengesetzter Lernblock.
6. **Export nach Anki / CSV**.
7. **Dark Mode** / Bessere Mobile-UX.

## 4. Wie man Content erweitert

Minimaler neuer Begriff in `data/seed/terms.json`:

```json
{
  "id": "hiji-kime-osae",
  "term": "hiji-kime-osae",
  "aliases": ["hijikime osae", "hiji-kime osae"],
  "romaji": "hiji-kime-osae",
  "kanji": null,
  "category": "technique",
  "subcategory": "pin",
  "level": 4,
  "literal_gloss": "Ellbogen-Fixierung-Halt",
  "short_definition_de": "Haltetechnik mit fixiertem Ellenbogen.",
  "functional_meaning_de": "Nage drückt …",
  "observable_marker": "Ellbogen stark gestreckt, uke am Boden.",
  "common_confusions": ["ikkyo"],
  "contrast_terms": ["ikkyo"],
  "example_prompt": "Wie heißt die Haltetechnik mit fixiertem Ellbogen?",
  "example_answer": "hiji-kime-osae",
  "confidence": "medium",
  "sources": ["T1"],
  "tags": ["technik"]
}
```

Anschließend `pytest tests/test_seed_integrity.py` — prüft Referenz-Integrität und Prio-A-Coverage.

## 5. Wie Grading und Normalisierung funktionieren

- **`app/normalize.py`** kanonisiert Antworten: trim, lowercase, Diakritika weg, Bindestrich/Unterstrich/Whitespace entfernt, Klammer-Suffixe raus. Ergebnis: `"Ai-Hanmi"` → `"aihanmi"`.
- **`app/data.alias_index`** baut ein Dictionary `normalisierter_text → term_id` aus `term`, `aliases`, `romaji`, `id`. Zwei Pässe, damit offizielle Term-Namen nie von Aliases überschrieben werden.
- **`app/grading.grade_term_answer`** (für frei eingegebene Begriffe):
  1. Normalisiere User-Eingabe, Lookup im Alias-Index.
  2. Match ≠ erwartet → `wrong`, aber mit Hinweis „du hast auf *X* gezeigt, gesucht war *Y*".
  3. Kein Match → Levenshtein-Distanz 1 gegen kanonische Form → `close`.
  4. Sonst `wrong`.
- **`grade_meaning_answer`**: extrahiert Keywords aus `short_definition_de` / `functional_meaning_de` / `observable_marker` (≥ 5 Zeichen) und zählt, wie viele davon in der User-Antwort auftauchen.
- **`grade_contrast`**: wie oben, aber gegen **beide** Terme; Wörter, die in beiden Definitionen vorkommen, werden als nicht-trennscharf entfernt.
- **`grade_mc`** und **`true_false`**: exakter Vergleich.

## 6. Wie Tests strukturiert sind

- `tests/conftest.py` — Flask-App-Fixture mit temporärer SQLite.
- `tests/test_normalize.py` — Normalisierung, Levenshtein.
- `tests/test_grading.py` — alle grade_*-Funktionen inkl. Edge-Cases (leer, fast, verwechselt).
- `tests/test_quiz_generators.py` — jeder Modus erzeugt eine valide Frage.
- `tests/test_seed_integrity.py` — kein kaputter Referenz-Graph, Prio-A-Coverage, Kategorien/Stufen/Confidence sauber.
- `tests/test_routes.py` — End-to-End über den Flask-Testclient.

Pre-Commit-Idee (nicht installiert): `python -m pytest -q`.

## 7. Bekannte Eigenheiten

- **Windows-Encoding:** `cli/main.py` reconfiguriert `sys.stdout/stderr/stdin` auf UTF-8, weil CP1252 die Unicode-Trennlinien (═, ─, ✓) nicht darstellen kann. Falls das auf einem bestimmten Terminal weiterhin bricht: `PYTHONIOENCODING=utf-8` als Env-Var setzen oder die Unicode-Zeichen durch ASCII ersetzen.
- **F-Strings + deutsche Quotes:** wir nutzen an einigen Stellen single-quoted f-strings (`f'…„{var}"…'`), weil `"` in double-quoted f-strings die Grenze schließt. Wer Prompts ergänzt, sollte darauf achten.
- **Level 7** (Stil-/Linienhinweise) ist bewusst kein eigener Wortschatz, sondern der Walter-Linse-Layer über Level 1–5 (siehe CONTENT_MODEL.md §4).
- **Kanji** ist in allen Einträgen `null` — bewusst gegen Halluzinationen. Verifizierer ergänzt aus vertrauens­würdiger Quelle.

## 8. Wie man den Server stoppt

Der eingebaute `app.run()` läuft als Vordergrund­prozess. Ctrl-C beendet ihn. Auf Windows im Hintergrund: per `taskkill //F //PID <pid>`.

## 9. Smoketest (reproduzierbar)

```bash
python -m app &            # oder in anderem Terminal: python -m app
sleep 2
curl -s http://127.0.0.1:5055/api/meta | head -c 200
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"mode":"mc_meaning_to_term"}' http://127.0.0.1:5055/api/question
# dann: Strg-C
python -m pytest
```

## 10. Wer ist „Gerhard Walter" / Was ist „Walter-Linse"?

Kurzfassung (Quellen siehe `docs/SOURCES.md`, Operationalisierung: `docs/GERD_WALTER_LENS.md`):

- Gerhard Walter, 8. Dan Shihan (Aikido Deutschland/BDAL), Aikikai-Linie (Asai, Noro, Yamaguchi, Tada, K. Ueshiba). Zusätzlich Zen (Deshimaru, Harada).
- Kernformel seiner Basisarbeit: **„stehen, drehen, tai sabaki und ein wenig Technik"** — das ist der Kompass des Curriculums Stufe 1.
- Er kritisiert Mystifizierung („Mohrrüben") und deutet „natürliche Bewegung" als *Effektivitäts-*, nicht *Mystik*-Begriff.
- Die „Walter-Linse" im Tool übersetzt Begriffe in beobachtbare Merkmale und ist **optional ausklappbar**, nie Haupt­definition.

## 11. Lizenz / Urheberrecht

Quellentexte und Zitate sind Eigentum der jeweiligen Autoren (siehe `docs/SOURCES.md`). Das Tool nutzt Zitate und Definitions­anker im Rahmen der Anschauung/Lehre; keine Weiterverbreitung außerhalb des lokalen Eigengebrauchs ohne Rechteklärung.
