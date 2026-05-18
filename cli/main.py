"""CLI-Fallback für das Aikido-Lerntool.

Nutzt dieselben Kernmodule (app.data, app.grading, app.quiz, app.db) wie die Web-App.
Schreibt Attempts in dieselbe SQLite-Datei (data/app.db), sodass Web + CLI
denselben Fortschritt teilen.

Start:
    python -m cli.main

Slashkommandos im Prompt:
    :mode <name>       z.B. :mode mc_meaning_to_term | meaning_to_term | scenario | contrast
                         | lr_drill | term_to_meaning | true_false | mixed
    :level <n>         Stufe 1..6 setzen (leer = alle)
    :category <c>      Kategorie setzen (leer = alle)
    :glossar [q]       Glossar durchsuchen
    :term <id>         Begriffsdetail
    :stats             Fortschrittsanzeige
    :help              Kurzhilfe
    :quit | :q         Beenden
    (leer / Enter)     Nächste Frage im aktuellen Modus
"""
from __future__ import annotations
import os
import sys
import textwrap
from pathlib import Path

# stdin/stdout auf UTF-8, damit Unicode-Zeichen (═, ─, ✓, ★) auf Windows sauber laufen.
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
except Exception:
    pass

# Import-Setup: cli/ ist parallel zu app/.
_THIS = Path(__file__).resolve()
_ROOT = _THIS.parent.parent
sys.path.insert(0, str(_ROOT))

from app import create_app
from app import data as appdata
from app import grading, quiz, db


def _wrap(text: str, width: int = 88) -> str:
    return "\n".join(textwrap.fill(line, width=width, replace_whitespace=False,
                                    drop_whitespace=False)
                     for line in (text or "").splitlines() or [""])


def _print_header() -> None:
    print()
    print("═" * 64)
    print(" Aikido-Lerntool · CLI")
    print("═" * 64)
    print(f" {len(appdata.all_terms())} Begriffe · {len(appdata.confusion_pairs())} Verwechslungs-Paare")
    print(" Tipp: :help für Kommandos; leere Eingabe = nächste Frage")
    print("═" * 64)
    print()


def _print_help() -> None:
    print(_wrap(__doc__ or ""))


def _print_term(t: dict) -> None:
    print()
    print(f"★ {t['term']}   [{t.get('category','?')} · Stufe {t.get('level','?')} · Vertrauen: {t.get('confidence','?')}]")
    if t.get("aliases"):
        print(f"  alias: {', '.join(t['aliases'])}")
    if t.get("literal_gloss"):
        print(f"  wörtlich: {t['literal_gloss']}")
    print(_wrap(f"  Kurz: {t.get('short_definition_de','')}"))
    if t.get("functional_meaning_de"):
        print(_wrap(f"  Matte: {t['functional_meaning_de']}"))
    if t.get("observable_marker"):
        print(_wrap(f"  Beobachtbar: {t['observable_marker']}"))
    if t.get("common_misunderstanding"):
        print(_wrap(f"  Fehldeutung: {t['common_misunderstanding']}"))
    if t.get("contrast_terms"):
        names = [appdata.term_by_id(i)["term"] for i in t["contrast_terms"] if appdata.term_by_id(i)]
        if names:
            print(f"  Kontrast: {', '.join(names)}")
    if t.get("walter_lens"):
        print(_wrap(f"  Walter-Linse: {t['walter_lens']}"))
    print()


def _print_glossar(query: str = "") -> None:
    q = query.strip().lower()
    terms = appdata.all_terms()
    if q:
        def match(t):
            hay = " ".join([t.get("term", ""),
                            " ".join(t.get("aliases") or []),
                            t.get("short_definition_de", "")]).lower()
            return q in hay
        terms = [t for t in terms if match(t)]
    terms = sorted(terms, key=lambda t: (t.get("level") or 9, t["term"]))
    for t in terms:
        print(f"  {t['term']:<28}  [{t.get('category','?'):<11}] {t.get('short_definition_de','')[:62]}")
    print(f"\n  → {len(terms)} Begriff(e).\n")


def _print_stats() -> None:
    overall = db.overall_stats()
    if not overall["attempts"]:
        print("\n  Noch keine Antworten. Starte eine Übungssession!\n")
        return
    pct = (overall["avg_score"] or 0) * 100
    print()
    print(f"  Antworten: {overall['attempts']}  ·  Sessions: {overall['sessions']}  ·  Durchschnitt: {pct:.0f}%")
    weakest = db.weakest_terms(limit=5)
    if weakest:
        print("  Schwächen-Fokus:")
        for tid in weakest:
            t = appdata.term_by_id(tid)
            if t:
                print(f"    • {t['term']} — {t.get('short_definition_de','')[:70]}")
    print()


def _render_question(q: dict) -> None:
    print()
    print("─" * 64)
    print(_wrap(q["prompt"]))
    if q.get("hint_category"):
        print(f"  (Kategorie: {q['hint_category']})")
    if q.get("hint"):
        print(f"  Hinweis: {q['hint']}")
    if q.get("options"):
        print()
        for i, o in enumerate(q["options"], 1):
            label = o.get("term") or o.get("text") or o.get("id")
            print(f"    [{i}] {label}")
    print("─" * 64)


def _collect_answer(q: dict) -> dict:
    """Liest Nutzereingabe passend zum Modus und baut payload für /api/answer-Pfad."""
    payload = {"mode": q["mode"], "question": q["prompt"], "meta": q.get("meta")}
    m = q["mode"]
    if m in ("meaning_to_term", "scenario"):
        ans = input("  Deine Antwort: ").strip()
        payload.update({"answer": ans, "expected_term_id": q["expected_term_id"]})
    elif m == "term_to_meaning":
        print("  Deine Erklärung (eine Zeile, Enter zum Absenden):")
        ans = input("  > ").strip()
        payload.update({"answer": ans, "expected_term_id": q["expected_term_id"]})
    elif m == "contrast":
        print("  Dein Unterschied (eine Zeile, Enter zum Absenden):")
        ans = input("  > ").strip()
        payload.update({"answer": ans, "expected_pair": q["expected_pair"]})
    elif m in ("mc_meaning_to_term", "mc_term_to_meaning", "lr_drill"):
        ans = input("  Wahl (Zahl): ").strip()
        idx = int(ans) - 1 if ans.isdigit() else -1
        sel = q["options"][idx]["id"] if 0 <= idx < len(q["options"]) else None
        payload.update({"selected_id": sel, "expected_term_id": q["expected_term_id"],
                        "answer": ans})
    elif m == "true_false":
        ans = input("  wahr (w) oder falsch (f)? ").strip().lower()
        truth = True if ans in ("w", "wahr", "true", "t", "y", "ja") else (
            False if ans in ("f", "falsch", "false", "n", "nein") else None)
        payload.update({"selected_truth": truth, "expected_truth": q["expected_truth"],
                        "expected_term_id": q["expected_term_id"], "answer": ans})
    return payload


def _grade(payload: dict) -> grading.GradingResult:
    m = payload["mode"]
    if m in ("meaning_to_term", "scenario"):
        return grading.grade_term_answer(payload.get("answer", ""), payload["expected_term_id"])
    if m == "term_to_meaning":
        return grading.grade_meaning_answer(payload.get("answer", ""), payload["expected_term_id"])
    if m in ("mc_meaning_to_term", "mc_term_to_meaning", "lr_drill"):
        return grading.grade_mc(payload.get("selected_id"), payload["expected_term_id"])
    if m == "contrast":
        pair = payload["expected_pair"]
        return grading.grade_contrast(payload.get("answer", ""), pair[0], pair[1])
    if m == "true_false":
        sel = payload.get("selected_truth")
        exp = payload.get("expected_truth")
        tid = payload.get("expected_term_id")
        t = appdata.term_by_id(tid)
        if sel is None:
            return grading.GradingResult(verdict="empty",
                                         canonical_answer="wahr" if exp else "falsch",
                                         explanation=grading._explain(t))
        verdict = "correct" if bool(sel) == bool(exp) else "wrong"
        score = 1.0 if verdict == "correct" else 0.0
        return grading.GradingResult(
            verdict=verdict, user_answer=str(sel),
            canonical_answer="wahr" if exp else "falsch",
            matched_term_id=tid, explanation=grading._explain(t),
            contrasts=grading._contrasts(t), follow_up=grading._follow_up(t),
            score=score,
        )
    return grading.GradingResult(verdict="wrong", explanation="Unbekannter Modus.")


def _render_feedback(r: grading.GradingResult) -> None:
    label = {"correct": "✓ Richtig", "close": "~ Fast",
             "wrong": "✗ Nicht ganz", "empty": "· Keine Antwort"}.get(r.verdict, r.verdict)
    print()
    print(f"  {label}")
    if r.canonical_answer:
        print(f"  Lösung: {r.canonical_answer}")
    if r.explanation:
        print(_wrap("  " + r.explanation))
    if r.contrasts:
        print("  Oft verwechselt mit:")
        for c in r.contrasts:
            print(f"    • {c['term']} — {c.get('short_definition_de','')[:70]}")
    if r.follow_up:
        print(_wrap("  Gegenfrage: " + r.follow_up))
    print()


def main(argv: list[str] | None = None) -> int:
    app = create_app()
    state = {"mode": "mixed", "level": None, "category": None, "session_id": None,
             "answered": 0, "correct": 0, "close": 0}

    with app.app_context():
        # Session eröffnen
        state["session_id"] = db.start_session(mode=state["mode"], level=state["level"],
                                               category=state["category"], notes="cli")
        _print_header()
        try:
            while True:
                cmd = input("› ").strip()
                if cmd in (":q", ":quit", ":exit"):
                    break
                if cmd in (":help", ":h", "?"):
                    _print_help()
                    continue
                if cmd.startswith(":mode"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2 and parts[1] in quiz.GENERATORS or (len(parts) == 2 and parts[1] == "mixed"):
                        state["mode"] = parts[1]
                        print(f"  → Modus: {state['mode']}")
                    else:
                        print(f"  ? Modi: {', '.join(['mixed', *quiz.GENERATORS.keys()])}")
                    continue
                if cmd.startswith(":level"):
                    parts = cmd.split(maxsplit=1)
                    state["level"] = int(parts[1]) if len(parts) == 2 and parts[1].isdigit() else None
                    print(f"  → Stufe: {state['level']}")
                    continue
                if cmd.startswith(":category"):
                    parts = cmd.split(maxsplit=1)
                    state["category"] = parts[1] if len(parts) == 2 else None
                    print(f"  → Kategorie: {state['category']}")
                    continue
                if cmd.startswith(":glossar"):
                    parts = cmd.split(maxsplit=1)
                    _print_glossar(parts[1] if len(parts) == 2 else "")
                    continue
                if cmd.startswith(":term"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        t = appdata.term_by_id(parts[1])
                        if t:
                            _print_term(t)
                        else:
                            print(f"  ? Unbekannter Term: {parts[1]}")
                    continue
                if cmd == ":stats":
                    _print_stats()
                    continue

                # Leer / sonst = nächste Frage im aktuellen Modus
                if state["mode"] == "mixed":
                    q = quiz.mixed_session_question(level=state["level"])
                else:
                    q = quiz.generate(state["mode"], level=state["level"],
                                      category=state["category"])
                _render_question(q)
                payload = _collect_answer(q)
                res = _grade(payload)
                try:
                    db.log_attempt(
                        session_id=state["session_id"], mode=q["mode"],
                        term_id=payload.get("expected_term_id") or (payload.get("expected_pair", [None])[0]),
                        question=q["prompt"], user_answer=str(payload.get("answer", "")),
                        verdict=res.verdict, score=res.score, meta=payload.get("meta"),
                    )
                except Exception:
                    pass
                _render_feedback(res)
                state["answered"] += 1
                if res.verdict == "correct":
                    state["correct"] += 1
                elif res.verdict == "close":
                    state["close"] += 1
                print(f"  (Session: {state['answered']} Fragen · {state['correct']} richtig"
                      f"{' · ' + str(state['close']) + ' fast' if state['close'] else ''})")
        except (KeyboardInterrupt, EOFError):
            print()
        finally:
            if state["session_id"]:
                try:
                    db.end_session(state["session_id"])
                except Exception:
                    pass
            print()
            print("Tschüss. Weiter üben lohnt sich.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
