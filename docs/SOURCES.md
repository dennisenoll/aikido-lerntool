# SOURCES — verwendete Quellen

Dieses Dokument listet alle Quellen, die beim Aufbau des Curriculums, der Begriffs­einträge und der Walter-Linse verwendet wurden. Quellentyp nach Vorgabe: primär / sekundär / tertiär. Zugriff: 2026-04-22.

## Primär — Gerhard Walter / Aikido-Zen Berlin

| # | Titel | URL | Typ | Zugriff | Nutzung | Vertrauen |
|---|---|---|---|---|---|---|
| P1 | Aikido-Zen Berlin — Startseite | https://aikido-zen-berlin.de/ | primär | 2026-04-22 | Kernhaltung, Lehrer-Linie, Zitate (Tada, Ueshiba), Grundausrichtung | hoch |
| P2 | Über mich | https://aikido-zen-berlin.de/ueber-mich/ueber-mich/ | primär | 2026-04-22 | Biografie, Graduierung (8. Dan, Shihan), Lehrer, Kernaussagen zu Lehrauffassung ("Mohrrüben", "in ihm zuhause sein", Intuition, Leere) | hoch |
| P3 | Meine Lehrer | https://aikido-zen-berlin.de/ueber-mich/meine-lehrer/ | primär | 2026-04-22 | Linie (Asai, Noro, Tada, Yamaguchi, Tohei, K. Ueshiba; Zen-Lehrer: Nagaya, Deshimaru, Yamada, Harada) | hoch |
| P4 | Ki-Projekt | https://aikido-zen-berlin.de/projekte/ki-projekt/ | primär | 2026-04-22 | Formulierungen zu "natürlicher Bewegung", Flow, Absichtslosigkeit, Bewusstsein | hoch |
| P5 | Aikidojournal-Interview „Walter Gerd AJ 90DE" | https://www.aikidojournal.de/Archiv/Interviews/Walter_Gerd_AJ_90DE/ | primär | 2026-04-22 | Schlüsselzitat: **„stehen, drehen, tai sabaki und ein wenig Technik"** als Basis. Verhältnis zu Noro/Tada/Dürckheim. Kritik an Systematisierung. | hoch |
| P6 | Aikidojournal-PDF Seite 40–44 (Interview) | https://www.aikidojournal.de/docs/1347/295939_Seite_40-44_gerd_90DE.pdf | primär | 2026-04-22 | Binäres PDF, nicht als Text extrahierbar; Inhalt parallel zu P5 bekannt | mittel (indirekt) |
| P7 | BDAL/Aikido Deutschland — Dojo-Eintrag | https://aikido-deutschland.com/dojo/aikido-zentrum-gerhard-walter/ | primär | 2026-04-22 | Bestätigung 8. Dan, Verbandszugehörigkeit BDAL | hoch |

## Sekundär — Aikido-Fachglossare

| # | Titel | URL | Typ | Zugriff | Nutzung | Vertrauen |
|---|---|---|---|---|---|---|
| S1 | Aikido-Lexikon, Tanden Dojo Berlin | https://www.tanden-aikido.de/berlin/aikido-berlin/aikido-lexikon/ | sekundär | 2026-04-22 | Breites Glossar: Stand (hanmi, ai-/gyaku-, kamae), Angriff (alle *dori-, *uchi-, tsuki), ikkyo–gokyo, Wurffamilien, omote/ura, Körperteile, Trefferzonen, Trainingsformen | hoch |
| S2 | Aikidokan-Wörterbuch | https://www.aikidokan.de/eingang-deutsch/aikid%C5%8D-ist/aikid%C5%8D-w%C3%B6rterbuch/ | sekundär | 2026-04-22 | Fetch 403 — nicht verwendet | — |
| S3 | Kimusubi Aikido — Begriffe | http://www.kimusubi-aikido.de/wichtifge-aikido-begriffe-und-techniken | sekundär | 2026-04-22 | TLS-Fehler — nicht verwendet | — |
| S4 | Takemusu-Aiki Hannover — Wörterbuch | https://takemusu-aiki-hannover.de/woerterbuch/ | sekundär | 2026-04-22 | Geplant für Prinzipien (ma-ai, kuzushi, awase, zanshin, ukemi) | siehe RESEARCH_LOG |

## Tertiär — Fachliche Basisreferenzen

| # | Titel | Typ | Nutzung | Vertrauen |
|---|---|---|---|---|
| T1 | Allgemein anerkannter Aikikai-Terminologie-Kern (Model-Trainingswissen) | tertiär | Lückenfüllung bei Standardbegriffen (ukemi-Formen, ma-ai, kuzushi, awase, zanshin, bokken/jo/tanto) wenn Primär-/Sekundärquellen eine Definition nicht liefern — jede solche Definition wird im Seed mit `confidence: "medium"` und `source_type: "tertiary-baseline"` markiert | mittel |

## Hinweis

- Für Stil-/linienabhängige Begriffe (z. B. `tori` vs. `nage`, `omote`/`ura`-Deutung, `ki`-Interpretation) wird im Datensatz ein `school_variation_note` gesetzt.
- Wenn eine Primärquelle und eine Sekundärquelle sich widersprechen, hat die Primärquelle Vorrang; der Konflikt wird im `RESEARCH_LOG.md` festgehalten.
- Alle Begriffseinträge verweisen im Feld `sources[]` mindestens auf eine Quelle aus dieser Liste; fehlt sie, ist `confidence` auf maximal `"medium"` zu setzen.
