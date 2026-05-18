# CONTENT_MODEL — Wissensschema, Kategorien, Progression

## 1. Entitäten

| Entität | Zweck |
|---|---|
| **term** | Einzelner Aikido-Begriff (japanischer Kernbegriff) mit allen Lerndaten |
| **category** | Kategorisierung (role, stance, orientation, movement, attack, grip, technique, principle, ukemi, weapon, meta) |
| **level** | Curriculum-Stufe 1–7 |
| **question** | Generische Frageschablone, die zu einem term oder einem Kontrast-Paar bindet |
| **session** | Lerneinheit (zeitlich begrenzt oder Themenfokus) |
| **attempt** | Einzelne Antwort des Nutzers auf eine Frage |
| **confusion_pair** | Explizites Verwechslungspaar mit Begründung |
| **source** | Quellenverweis (siehe SOURCES.md) |

## 2. Felder eines `term`

Pflicht, wenn sinnvoll ausfüllbar; `null` erlaubt, wo nicht anwendbar.

| Feld | Typ | Zweck |
|---|---|---|
| `id` | string (slug) | kanonischer Schlüssel, Kleinbuchst., Bindestriche, z. B. `ai-hanmi` |
| `term` | string | die gebräuchliche Romaji-Form |
| `aliases` | string[] | Schreibvarianten, Bindestrich-/Leerzeichenvarianten, Diakritikavarianten |
| `romaji` | string | normalisierte Romaji (Hepburn ohne Makron) |
| `kanji` | string \| null | nur wenn verifiziert; keine Halluzinationen |
| `category` | enum | eine der in Abschnitt 3 aufgelisteten |
| `subcategory` | string \| null | feinere Zuordnung innerhalb der Kategorie |
| `level` | int 1–7 | Curriculum-Stufe |
| `literal_gloss` | string | wörtliche/etymologische Annäherung, „ca."-Charakter zulässig |
| `short_definition_de` | string | 1–2 Sätze, deutsch, neutral |
| `functional_meaning_de` | string | was es auf der Matte bedeutet |
| `observable_marker` | string \| null | was man äußerlich sieht |
| `embodied_marker` | string \| null | was man am eigenen Körper bemerkt |
| `training_cue` | string \| null | Check-Frage / Selbstanweisung |
| `common_misunderstanding` | string \| null | typische Fehldeutung |
| `common_confusions` | string[] | IDs anderer terms, mit denen verwechselt |
| `contrast_terms` | string[] | IDs, die kontrastiv gegenüberzustellen sind |
| `example_prompt` | string \| null | Beispielfrage für Modus B |
| `example_answer` | string \| null | musterhafte Antwort |
| `mnemonic_de` | string \| null | Merkhilfe |
| `walter_lens` | string \| null | siehe GERD_WALTER_LENS.md |
| `school_variation_note` | string \| null | Stil-/Linienvarianten |
| `confidence` | enum | `high` \| `medium` \| `low` |
| `source_types` | string[] | Untermenge von `primary`, `secondary`, `tertiary-baseline` |
| `sources` | object[] | `{title, url?, type, note?}` |
| `tags` | string[] | freie Tags für spätere Filter |

## 3. Kategorien

| ID | Bedeutung | Beispiele |
|---|---|---|
| `role` | Rollen auf der Matte | uke, nage, tori |
| `stance` | Stand / Kamae | hanmi, kamae, chudan-kamae |
| `orientation` | relative Stellung | ai-hanmi, gyaku-hanmi, omote, ura, migi, hidari |
| `direction` | Richtung | mae, ushiro, yoko, jodan, chudan, gedan |
| `movement` | Bewegung / Schrittart | tai-sabaki, irimi, tenkan, tai-no-henko, tsugi-ashi, ayumi-ashi |
| `attack` | Schlag-/Stoßangriff | shomen-uchi, yokomen-uchi, tsuki |
| `grip` | Griffangriff | katate-dori, morote-dori, ryote-dori, kata-dori, mune-dori, ushiro-ryote-dori |
| `technique` | Wurf/Haltetechnik | ikkyo, nikyo, shiho-nage, irimi-nage, kote-gaeshi, kokyu-nage |
| `principle` | Prinzip | kokyu, kuzushi, awase, zanshin, ma-ai, ki, musubi |
| `ukemi` | Fallschule | mae-ukemi, ushiro-ukemi, tobi-ukemi |
| `weapon` | Waffe / Waffenarbeit | bokken, jo, tanto, suburi |
| `training-form` | Übungsform | tachi-waza, suwari-waza, hanmi-handachi |
| `body-part` | Körperteil | te, kote, hiji, kata, mune, kubi, koshi, hara |
| `meta` | strukturelle Begriffe | waza, dori, uchi, nage, tori, waza-Suffixe |

## 4. Curriculum-Stufen (vollständig)

### Stufe 1 — absolute Orientierung (*Walter-Priorität*)
uke, nage, migi, hidari, hanmi, ai-hanmi, gyaku-hanmi, mae, ushiro, omote, ura, kamae, ma-ai, tai-sabaki, irimi, tenkan, shomen-uchi, yokomen-uchi, tsuki, katate-dori

### Stufe 2 — Griffe, Angriffe, Bewegung
morote-dori, ryote-dori, kata-dori, mune-dori, ushiro-ryote-dori, ushiro-eri-dori, ushiro-kubi-shime, tai-no-henko, tsugi-ashi, ayumi-ashi, mae-ukemi, ushiro-ukemi

### Stufe 3 — Kontrollfamilien
ikkyo, nikyo, sankyo, yonkyo, gokyo (und deren kontrastive Abgrenzung)

### Stufe 4 — große Waza-Familien
shiho-nage, irimi-nage, kote-gaeshi, kaiten-nage, kokyu-nage, tenchi-nage, sumi-otoshi, aiki-otoshi, koshi-nage, juji-garami

### Stufe 5 — Prinzipien
kokyu, kuzushi, awase, zanshin, musubi, ki, natürliche-bewegung, verbindung, timing

### Stufe 6 — Waffen-Basics
bokken, jo, tanto, suburi, awase-waffen

### Stufe 7 — Stil- / Linien-Hinweise
Walter-Linse als Zusatzschicht auf Stufen 1–5, nicht eigene Wortliste.

## 5. Verwechslungspaare (initial)

Explizite `confusion_pair`-Einträge:

| A | B | Grund |
|---|---|---|
| ai-hanmi | gyaku-hanmi | gleichseitig vs. gegenseitig |
| migi | hidari | rechts vs. links |
| omote | ura | vorn/sichtbar vs. hinten/verborgen |
| irimi | tenkan | eintreten vs. drehen |
| tai-sabaki | tenkan | Oberbegriff vs. Spezialfall |
| uke | nage | Angreifer vs. Ausführender |
| katate-dori | morote-dori | 1 Hand greift 1 Hand vs. 2 Hände greifen 1 Hand |
| morote-dori | ryote-dori | 2 auf 1 vs. 2 auf 2 |
| shomen-uchi | yokomen-uchi | gerade vs. diagonal |
| shomen-uchi | tsuki | Schlag vs. Stoß |
| ikkyo | nikyo | Armkontrolle vs. Handgelenksbeugung |
| sankyo | yonkyo | Torsion vs. Druckpunkt |
| shiho-nage | irimi-nage | 4-Richtungen-Wurf vs. Eingangs-Wurf |
| kokyu (Atmung) | kokyu (Prinzip) | Atmung vs. Ganzkörperorganisation |
| hanmi | ai-hanmi/gyaku-hanmi | Stand vs. Beziehungsbegriff |
| angriffsname | techniknamen | „katate-dori" benennt Angriff, nicht Technik |

## 6. Fragetypen (Modell)

| Typ | Eingabe | Bewertung |
|---|---|---|
| `term_to_meaning` | freie Kurzantwort | Alias-/Normalisierungs-Match gegen Definition-Kernbegriffe |
| `meaning_to_term` | freie Eingabe | Alias-Match gegen `term` + `aliases` |
| `mc_single` | 1 aus 4 | exakt |
| `mc_multi` | n aus k | exakt pro Option |
| `contrast_pair` | Erklären, worin Unterschied besteht | Kern­merkmale als Keyword-Set |
| `true_false` | ja/nein + Begründung | exakt + optional Begründung |
| `scenario` | Szenario → Begriff | Alias-Match |
| `lr_drill` | migi/hidari/ai/gyaku/omote/ura/mae/ushiro | exakt |
| `self_rate` | Sicherheitsskala 1–5 | kein Urteil, nur Logging |
| `why_wrong` | freie Erklärung der falschen Option | Keyword-Match |

## 7. Session-Modi

| Modus | Dauer | Inhalt |
|---|---|---|
| `glossar` | unbegrenzt | blättern, filtern, volltext |
| `abfrage_term_bedeutung` | frei | Modus B |
| `abfrage_bedeutung_term` | frei | Modus C |
| `kontrast` | frei | Modus D |
| `szenario` | frei | Modus E |
| `lr_drill` | frei | Modus F |
| `session_5min` | 5 min | Modus G kurz |
| `session_10min` | 10 min | Modus G mittel |
| `session_20min` | 20 min | Modus G lang |
| `schwaechen_fokus` | frei | Fragen, in denen die Trefferquote am niedrigsten ist |

## 8. Normalisierung freier Eingaben

- trim + lowercase
- Diakritika entfernen (ō→o, ū→u)
- Bindestrich / Unterstrich / Whitespace als gleichwertig (`ai hanmi` = `ai-hanmi` = `aihanmi`)
- Einfachsilben-Tippfehler innerhalb Levenshtein-Distanz 1 werden als „fast richtig" gewertet
- Alias-Liste schlägt Fuzzy
- Bei „fast richtig": korrekte Form anzeigen + nicht als „richtig" zählen, nur als Hinweis
