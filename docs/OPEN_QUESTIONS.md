# OPEN_QUESTIONS — offene Punkte zur Verifikation

Diese Liste enthält Punkte, die menschlich durch eine Primärquelle (Dojo-Lehrer / Walter-Linie) verifiziert werden sollten, bevor sie als definitiv verstanden werden.

## Inhaltlich

1. **`omote` / `ura`** — S1 (Tanden) definiert als „Vorderseite sichtbar / Rückseite verborgen". Verschiedene Linien deuten den Richtungsaspekt (Eintrittswinkel vor/hinter uke) unterschiedlich. Aus Walter-Quellen nicht explizit. Bitte mit Lehrer abgleichen.
2. **`nage` vs. `tori`** — Beide verbreitet, linienabhängig. In Walter-Umfeld nicht eindeutig aus Primärquellen belegt. Haupteintrag: `nage`; `tori` verweist auf `nage` mit Stilhinweis. Verifizieren.
3. **`ki`** — Bewusst zurückhaltend definiert; Ki-Aikido (Tohei) und Aikikai-Mainstream deuten verschieden. Walter-Primärquellen (P4 Ki-Projekt) liefern Haltung, keine Definition. Verifizieren.
4. **`kokyu` (Atmung) vs. `kokyu` (Prinzip)** — Zwei Einträge angelegt, um Verwechslung zu drillen. Bitte klären, ob das didaktisch so gewünscht ist.
5. **`ushiro-kubi-shime`** — Würgegriff von hinten; Bezeichnung in manchen Dojos als `ushiro-kubishime` oder `ushiro-kubi-jime`. Alias aufgenommen.
6. **`juji-garami` / `juji-nage`** — Dieselbe Technik; Bezeichnung variiert. Eintrag als `juji-garami`.
7. **`aiki-otoshi` vs. `sumi-otoshi`** — Beide als eigene Einträge angelegt, da oft unterschieden — aber Linienunterschiede existieren. Verifizieren.
8. **Kanji** — Alle `kanji`-Felder sind `null` gesetzt, um Halluzinationen zu vermeiden. Ein späterer Verifier kann aus einer vertrauenswürdigen Quelle ergänzen.

## Technisch

1. Browser-Test im Zielsystem noch nicht durchgeführt — Smoketest-Protokoll liegt bei, lokale Durchführung empfohlen.
2. Schwächen-Fokus-Modus nutzt einfache Trefferquote pro Term. Ein späterer Ausbau könnte Spaced-Repetition (SM-2) ergänzen — bewusst nicht im MVP.

## Inhaltliche Erweiterungen für v2

- Waffenformen (Ken-Suburi, Jo-Suburi-Nummerierung, Ken-no-Awase, Kumijo, Kumitachi)
- Reigi / Etikette-Begriffe (rei, seiza, mokuso, onegaishimasu, domo arigato gozaimashita)
- Erweiterte Kontrolltechniken (hiji-kime-osae, ude-garami-Details)
- Henka-Waza / Kaeshi-Waza

## Video-Kuration (offen)

Das Tool unterstützt optionale Video-Einbettung pro Begriff. Feld-Schema in `terms.json`:

```json
"videos": [
  {
    "title": "Shiho-nage omote, Aikikai Hombu",
    "url": "https://www.youtube.com/watch?v=XXXXXXXXXXX",
    "channel": "Aikikai Foundation",
    "note": "Grundform, kein Kommentar"
  }
]
```

**Regeln:**
- Links werden **nicht halluziniert**. Jede URL muss vom Kurator selbst geprüft sein.
- Nur öffentlich zugängliche Videos mit aktiviertem Einbetten.
- Bevorzugt offizielle / etablierte Kanäle (Hombu Dojo, Aikido Journal, anerkannte Lehrer der Aikikai-Linie).
- Kurze Notiz im `note`-Feld: welche Variante (omote/ura), welcher Stil, ggf. Zeitmarke.
- Embeds laufen via `youtube-nocookie.com` (siehe `app/videos.py`).
- Ohne gesetztes `videos`-Feld zeigt die App automatisch Suchlinks zu YouTube, Aikido Journal und Aikikai-Kanal.

**Zu kuratierende Begriffe (Priorität):**
- Kontrollfamilien: `ikkyo`, `nikyo`, `sankyo`, `yonkyo`, `gokyo`
- Würfe: `shiho-nage`, `irimi-nage`, `kote-gaeshi`, `kaiten-nage`, `kokyu-nage`, `tenchi-nage`, `sumi-otoshi`, `aiki-otoshi`, `koshi-nage`, `juji-garami`
- Bewegung: `tai-sabaki`, `irimi`, `tenkan`, `tai-no-henko`
- Angriffe: `shomen-uchi`, `yokomen-uchi`, `tsuki`
- Griffe: `katate-dori`, `morote-dori`, `ryote-dori`, `ushiro-ryote-dori`
- Waffen: `bokken` (Ken-Suburi), `jo` (Jo-Suburi), `tanto`
