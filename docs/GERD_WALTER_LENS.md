# GERD_WALTER_LENS — die operationalisierte Walter-Linse

## Zweck

Die „Walter-Linse" ist **kein Mystikfilter** und **kein Stilzwang**, sondern ein didaktisches Übersetzungsraster. Es zwingt jeden Begriffseintrag auf die Frage: *Was sieht und tut man auf der Matte, wenn das vorliegt?* — statt auf wolkige Oberbegriffe.

Alle Aussagen hier sind aus den Primärquellen **P1–P5, P7** abgeleitet (siehe [SOURCES.md](SOURCES.md)).

## Was die Quellen explizit belegen

1. **Basisarbeit = Stehen, Drehen, Tai Sabaki, „ein wenig Technik"** — Walter im Aikidojournal-Interview (P5).
   Folge für das Tool: Stufe 1 des Curriculums priorisiert genau diese Basisbegriffe vor allen Wurffamilien.

2. **„Natürliche Bewegung" ist Effektivitäts-, nicht Esoterik-Begriff** — Ueshiba-Zitat bei Walter: „Die Effektivität liegt in natürlicher Bewegung" (P5). Walter kritisiert, dass natürliche Bewegung ein „Geheimnis" geworden sei.
   Folge für das Tool: Wo „natürliche Bewegung" auftaucht, wird sie ausschließlich auf beobachtbare Merkmale heruntergebrochen (Achse, Gewichtsführung, keine Brüche, kein Kraftspitzenwechsel).

3. **Aikido als Vehikel, nicht als Zentrum** — Walter: Aikido sei „Ausdrucksmittel", nicht Ziel an sich (P5).
   Folge für das Tool: Techniknamen werden nie als Selbstzweck gelernt; jeder Techniksatz hat die Zusatzfrage „Wofür ist das ein Mittel?"

4. **Körper-Geist-Integration** — „wieder in ihm zuhause sein" (P2).
   Folge für das Tool: bei Prinzipien (zanshin, kokyu, kuzushi) wird ein Feld `embodied_marker` erwartet — woran erkennt man es am eigenen Körper.

5. **Leere / Loslassen** (P2, P4) — Zen-Integration als Realzustand, nicht als Begriff.
   Folge für das Tool: Prinzipien­begriffe bekommen ein Feld `common_misunderstanding`, das eine wolkige Auslegung als Fehler markiert.

6. **Linie**: Aikikai-Tradition, primär über Asai, Noro, Yamaguchi, Tada, K. Ueshiba (P3).
   Folge: Standard-Terminologie wird an Aikikai-Usage ausgerichtet; Varianten (z. B. Iwama-spezifische Bezeichnungen) werden nur als `school_variation_note` ergänzt, nicht als Kernform.

## Die sechs Linsenfragen — Pflichtfilter für jeden Begriff

Jeder Eintrag in `data/seed/` muss, soweit sinnvoll, diese sechs Fragen kurz beantworten können. Nicht jede Frage passt auf jeden Begriff — aber wo sie passt, ist sie auszufüllen.

1. **observable_marker** — Was sieht man äußerlich, wenn der Begriff vorliegt?
2. **training_cue** — Welche Selbstanweisung / Check-Frage hilft beim Üben?
3. **common_misunderstanding** — Welche Oberflächen-Deutung geht fehl?
4. **contrast_terms** — Mit welchem Begriff wird er am häufigsten verwechselt?
5. **walter_lens** — Wie würde die Walter-Linse diesen Begriff nicht-mystisch rahmen?
6. **school_variation_note** — Ist der Begriff stilabhängig? (ja/ggf. wie)

## Beispiele für Linsenwirkung

### Begriff: `tenkan`
- **observable_marker**: Rückseitiger Fuß beschreibt Kreisbogen, Becken dreht, Linie wird verlassen, Kontakt bleibt.
- **training_cue**: „Raum öffnen, Kontakt nicht reißen lassen."
- **common_misunderstanding**: Bloßes Wegdrehen aus der Angriffslinie ohne Kontaktführung.
- **contrast_terms**: `irimi`, `tai sabaki`, `tai no henko`.
- **walter_lens**: Tenkan nicht als Tanzschritt, sondern als Weise, die Linie zu verlassen, ohne Ganzheit oder Kontakt aufzugeben.
- **school_variation_note**: Aikikai-Standard; Iwama und ältere Ueshiba-Linien interpretieren die Fußführung teils anders.

### Begriff: `kokyu`
- **observable_marker**: Keine Kraftspitze; Bewegung kommt aus Rumpf/Zentrum, nicht aus Arm.
- **training_cue**: „Kommt der Impuls aus Hara oder Schulter?"
- **common_misunderstanding**: Gleichsetzung mit reiner Atmung; Gleichsetzung mit „Energie" als Substanz.
- **contrast_terms**: `kuzushi`, `awase`.
- **walter_lens**: Kokyu als organisierte Ganzkörper­bewegung, bei der Atmung und Achse gekoppelt sind — nicht als mystische Kraft.
- **school_variation_note**: Ja; Ki-Aikido (Tohei) deutet es stärker als Energie, Iwama stärker als Form.

### Begriff: `ai-hanmi`
- **observable_marker**: Beide Partner haben denselben Fuß vorn; Spiegelbild gleich orientiert.
- **training_cue**: „Welcher Fuß ist bei mir vorn? Welcher bei uke? Sind sie gleich?"
- **common_misunderstanding**: Verwechselt mit `gyaku-hanmi` (entgegengesetzter Fuß).
- **contrast_terms**: `gyaku-hanmi`, `hanmi`.
- **walter_lens**: Beziehungsbegriff vor Technikbegriff: zuerst Stellung lesen, dann handeln.
- **school_variation_note**: Begriff breit konsistent; nur Romaji-Varianten (aihanmi / ai-hanmi / ai hanmi).

## Was die Linse **nicht** tun darf

- Keine Behauptungen über Walters Haltung, die nicht aus P1–P5/P7 belegbar sind.
- Keine exklusive Wahrheitserzählung („nur so ist richtiges Aikido").
- Kein Ersatz der Standardterminologie durch Walter-Spezifika.
- Kein Moralisieren („friedliches Aikido" etc.) ohne didaktische Rückführung auf Beobachtung.

## Anwendungsregel im Tool

- Ist `walter_lens` gefüllt, wird der Hinweis im Lernmodus als **optional ausklappbar** gezeigt, nicht als Hauptdefinition.
- Der Hauptinhalt bleibt immer die neutrale, standardkonforme Definition (`short_definition_de` + `functional_meaning_de`).
- Im Prüfungsmodus zählt nur Standardinhalt, nie Linseninhalt.
