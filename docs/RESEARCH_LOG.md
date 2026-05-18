# RESEARCH_LOG — Rechercheprotokoll

Chronologisches Protokoll der Quellenarbeit. Zeitbezug: 2026-04-22.

## Session 1 — Primärquellen Walter / Aikido-Zen Berlin

**Ziel:** Belastbare Walter-Linse, ohne Mystifizierung.

**Gefetcht:** P1–P5, P7 (siehe [SOURCES.md](SOURCES.md)).

**Ergebnisse:**

- Graduierung verifiziert: 8. Dan Shihan, Vorstand BDAL/Aikido Deutschland (P2, P7).
- Lehrer-Linie eindeutig Aikikai: Asai → Noro (Paris) → Yamaguchi (Hombu) → Tada → K. Ueshiba. Zusätzlich Zen: Deshimaru, Harada Roshi (P3).
- Kernformel der Basisarbeit **„stehen, drehen, tai sabaki und ein wenig Technik"** (P5) → wird zur Achse des Curriculums Stufe 1.
- Ueshiba-Zitat bei Walter: „Die Effektivität liegt in natürlicher Bewegung" (P5). Walter interpretiert dies nicht-mystisch.
- Kritik an Systematisierung/„Mohrrüben-Jagd" (P2, P5) → Tool darf Begriffe nicht zu Selbstzweck-Karten machen.
- Ki-Projekt (P4) liefert Formulierungen, aber keine festen Definitionen — daher **nicht als Definitionsquelle für den Begriff `ki` selbst verwendet**, sondern nur als Belegstelle für Walter-Haltung.

**Konflikte:** keine innerhalb der Primärquellen.

**Offene Lücken:** P6 (PDF) war nicht als Text extrahierbar; inhaltlich wird auf P5 zurückgegriffen, da beide auf dasselbe Interview zurückgehen.

## Session 2 — Sekundärquellen Glossar

**Ziel:** Breiter, konsistenter Standardwortschatz.

**Gefetcht:** S1 erfolgreich. S2 (403), S3 (TLS-Fehler) nicht verfügbar. S4 — Fetch steht noch aus / ggf. ergänzend.

**Ergebnisse aus S1 (Tanden-Lexikon):**

- Bestätigt Standard-Terminologie für:
  - **Angriffe**: aihanmi katate dori, gyakuhanmi katate dori, kata dori, mune dori, shomen uchi, yokomen uchi, chudan tsuki, ryote dori, ryote hiji dori, ryo kata dori, ushiro-Varianten.
  - **Techniken**: ikkyo–gokyo; Würfe shihonage, tenchinage, kotegaeshi, iriminage, jujigarami, kokyonage, koshinage, aikinage, aikiotoshi, udekimenage, kaitennage.
  - **Stand**: kamae, hanmi, aihanmi, gyakuhanmi, dachi-Varianten.
  - **Bewegung**: tai sabaki, irimi, tenkan, tai no henko.
  - **Orientierung**: omote, ura.
  - **Körperteile**: koshi, kote, hiji, kubi, katate, ryote/ryo.
  - **Trainingsformen**: tachi waza, hanmi handachi, suwari waza.
  - **Trefferzonen**: jodan, chudan, gedan; shomen, yokomen.
- **Lücken in S1** (nicht oder nur knapp definiert): ma-ai, kuzushi, awase, zanshin, ukemi-Formen, bokken/jo/tanto-Detail, ki, musubi. Diese werden aus Tertiär-Baseline (T1) ergänzt und mit `confidence: "medium"` gekennzeichnet, bis eine Primär- oder Sekundärquelle bestätigt.

**Romaji-Normalisierungsentscheidung:** Einträge verwenden Hepburn-Standard **mit** Bindestrich (`ai-hanmi`, `katate-dori`, `tai-sabaki`). Alias-Feld enthält jeweils:
- Variante ohne Bindestrich (`aihanmi`)
- Variante mit Leerzeichen (`ai hanmi`)
- Bei Bedarf Diakritika-Varianten (`taisabaki`, `tai-sabaki`, `tai sabaki`).

## Session 3 — Ergänzende Prinzipienquellen

**Status:** geplant / Teilweise.

**Vorgesehene Quellen:** S4 (Takemusu-Aiki Hannover) für ma-ai, kuzushi, awase, zanshin, ukemi-Formen. Fallback: T1.

**Entscheidung:** Wenn Fetch S4 fehlschlägt oder lückenhaft bleibt, werden diese Prinzipien-Einträge mit `source_types: ["tertiary-baseline"]` und `confidence: "medium"` angelegt, mit klarem Hinweis im Eintrag:
> „Diese Definition folgt dem breiten Aikikai-Konsens. Bitte durch Primärquelle (Lehrer/Dojo-Vorgabe) verifizieren."

## Entscheidungsprotokoll (ADR-artig)

### ADR-1 — Sprache
Alle Nutzer-Texte deutsch; Fachbegriffe Romaji; Kanji nur wenn zweifelsfrei verifiziert.

### ADR-2 — Stack
Python 3 + Flask + SQLite + vanilla HTML/JS + `Jinja2` Templates. Keine Node-Toolchain, kein Build-Step. `pytest` für Tests. Grund: lokal-first, minimale Abhängigkeiten, langfristig wartbar, CLI trivial anbaubar.

### ADR-3 — Datenquelle vor Implementierung
Seed-Daten werden aus JSON in SQLite geladen. JSON bleibt Source of Truth und ist manuell editierbar.

### ADR-4 — Tori vs. Nage
Kernbegriff: `nage` (häufiger im Aikikai und bei Walter-Linie). `tori` als Alias + separater Eintrag mit Hinweis auf Stilabhängigkeit.

### ADR-5 — Omote / Ura
Übernommen nach S1-Definition („Vorderseite / sichtbar" vs. „Rückseite / verborgen"), mit `school_variation_note`, dass andere Stile die Richtungskomponente unterschiedlich gewichten.

### ADR-6 — Confidence-Regel
- `high`: Definition durch Primär- **oder** konsistente Sekundärquelle belegt, keine ernsthafte Stilvariation.
- `medium`: Definition aus Tertiär-Baseline oder einer Quelle mit Stilvarianten.
- `low`: erkennbar strittig; wird im UI mit Warnhinweis angezeigt.

### ADR-7 — Walter-Linse nicht überbetonen
Walter-Linse ist ausklappbar, nicht Hauptdefinition. Im Prüfungsmodus wird sie nicht abgefragt.

### ADR-8 — Mindestcurriculum für MVP
Stufen 1–3 sind im MVP voll ausgefüllt. Stufen 4–7 werden als saubere Einträge mit Kern­feldern angelegt, aber `walter_lens` / `contrast_terms` dort ggf. leer. Keine leeren Platzhalter­einträge.

### ADR-9 — Keine freie Rekonstruktion ohne Quelle
Wenn weder Primär- noch Sekundärquelle einen Begriff stützt und Tertiär-Baseline unsicher ist, wird der Begriff **nicht** aufgenommen, sondern in `docs/OPEN_QUESTIONS.md` gelistet.
