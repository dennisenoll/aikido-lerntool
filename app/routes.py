"""Flask-Routen: HTML-Views + JSON-API."""
from __future__ import annotations
import uuid
from flask import Flask, render_template, request, jsonify, redirect, url_for, abort, Response, g, make_response
from . import data, db, quiz, grading, diagrams, videos, spaced, curriculum


USER_COOKIE = "aikido_user"


def _current_user_id() -> str:
    """Lese aikido_user-Cookie. Fallback: erzeuge frische UUID und merke auf g."""
    if hasattr(g, "user_id") and g.user_id:
        return g.user_id
    uid = request.cookies.get(USER_COOKIE)
    if not uid:
        uid = uuid.uuid4().hex
        g.set_user_cookie = uid  # signal: response soll Cookie setzen
    g.user_id = uid
    return uid


def _apply_user_cookie(resp: Response) -> Response:
    new_uid = getattr(g, "set_user_cookie", None)
    if new_uid:
        # 1 Jahr Lebensdauer, samesite=Lax, httponly nicht — JS soll lesen können falls nötig
        resp.set_cookie(USER_COOKIE, new_uid, max_age=60 * 60 * 24 * 365,
                        samesite="Lax", path="/")
    return resp


def register(app: Flask) -> None:

    @app.before_request
    def _ensure_user():
        _current_user_id()

    @app.after_request
    def _emit_user_cookie(resp):
        return _apply_user_cookie(resp)

    @app.route("/")
    def index():
        uid = _current_user_id()
        sp = spaced.progress_stats(db.get_db(), uid)
        return render_template(
            "index.html",
            levels=data.levels(),
            categories=data.categories(),
            n_terms=len(data.all_terms()),
            n_pairs=len(data.confusion_pairs()),
            stats=db.overall_stats(uid),
            spaced=sp,
        )

    # ---------- Glossar (Modus A) ----------
    @app.route("/glossar")
    def glossar():
        q = request.args.get("q", "").strip().lower()
        level = request.args.get("level", type=int)
        category = request.args.get("category")
        terms = data.all_terms()
        if level is not None:
            terms = [t for t in terms if t.get("level") == level]
        if category:
            terms = [t for t in terms if t.get("category") == category]
        if q:
            def match(t):
                hay = " ".join([
                    t.get("term", ""),
                    " ".join(t.get("aliases") or []),
                    t.get("short_definition_de", ""),
                    t.get("functional_meaning_de", ""),
                    t.get("literal_gloss", ""),
                ]).lower()
                return q in hay
            terms = [t for t in terms if match(t)]
        terms = sorted(terms, key=lambda t: (t.get("level") or 9, t["term"]))
        return render_template(
            "glossar.html", terms=terms, q=q, level=level, category=category,
            levels=data.levels(), categories=data.categories(),
        )

    @app.route("/term/<term_id>")
    def term_detail(term_id):
        t = data.term_by_id(term_id)
        if not t:
            abort(404)
        resolved_sources = data.resolve_sources(t)
        related = []
        for rid in (t.get("contrast_terms") or []) + (t.get("common_confusions") or []):
            rt = data.term_by_id(rid)
            if rt and rt["id"] != term_id:
                related.append(rt)
        # Entfernen von Duplikaten
        seen = set(); uniq = []
        for r in related:
            if r["id"] not in seen:
                seen.add(r["id"]); uniq.append(r)
        return render_template(
            "term.html", term=t, sources=resolved_sources, related=uniq,
            has_scene=diagrams.has_scene(term_id),
            has_svg=diagrams.has_diagram(term_id),
            search_urls=videos.search_urls(t["term"]),
        )

    @app.route("/svg/<term_id>")
    def svg_diagram(term_id):
        svg = diagrams.get(term_id)
        if not svg:
            abort(404)
        return Response(svg, mimetype="image/svg+xml")

    # ---------- Quiz (Modi B-G) ----------
    @app.route("/quiz")
    def quiz_index():
        return render_template("quiz.html", levels=data.levels(), categories=data.categories())

    @app.route("/api/question", methods=["POST"])
    def api_question():
        payload = request.get_json(silent=True) or {}
        mode = payload.get("mode", "meaning_to_term")
        level = payload.get("level")
        category = payload.get("category")
        uid = _current_user_id()
        # Due-First: bei mixed-Sessions zuerst fällige Begriffe ziehen
        due_pool = spaced.due_terms(db.get_db(), uid, limit=20) if mode in ("mixed", "due") else []
        if mode == "due":
            if due_pool:
                q = quiz.generate_for_term(due_pool[0], prefer_mode="mc_meaning_to_term")
            else:
                q = quiz.mixed_session_question(level=level)
        elif mode == "mixed":
            q = quiz.mixed_session_question(level=level, due_pool=due_pool)
        else:
            try:
                q = quiz.generate(mode, level=level, category=category)
            except ValueError as e:
                return jsonify({"error": str(e)}), 400
        return jsonify(q)

    @app.route("/api/answer", methods=["POST"])
    def api_answer():
        payload = request.get_json(silent=True) or {}
        mode = payload.get("mode")
        user_answer = payload.get("answer", "")
        session_id = payload.get("session_id")
        question = payload.get("question", "")
        if mode in ("meaning_to_term", "scenario"):
            result = grading.grade_term_answer(user_answer, payload["expected_term_id"])
        elif mode == "term_to_meaning":
            result = grading.grade_meaning_answer(user_answer, payload["expected_term_id"])
        elif mode in ("mc_meaning_to_term", "mc_term_to_meaning", "lr_drill"):
            result = grading.grade_mc(payload.get("selected_id"), payload["expected_term_id"])
        elif mode == "contrast":
            pair = payload["expected_pair"]
            result = grading.grade_contrast(user_answer, pair[0], pair[1])
        elif mode == "true_false":
            selected = payload.get("selected_truth")
            expected = payload.get("expected_truth")
            tid = payload.get("expected_term_id")
            t = data.term_by_id(tid)
            if selected is None:
                result = grading.GradingResult(verdict="empty",
                                               canonical_answer="wahr" if expected else "falsch",
                                               explanation=grading._explain(t))
            elif bool(selected) == bool(expected):
                result = grading.GradingResult(verdict="correct", user_answer=str(selected),
                                               canonical_answer="wahr" if expected else "falsch",
                                               matched_term_id=tid,
                                               explanation=grading._explain(t),
                                               contrasts=grading._contrasts(t),
                                               follow_up=grading._follow_up(t), score=1.0)
            else:
                result = grading.GradingResult(verdict="wrong", user_answer=str(selected),
                                               canonical_answer="wahr" if expected else "falsch",
                                               matched_term_id=tid,
                                               explanation=grading._explain(t),
                                               contrasts=grading._contrasts(t),
                                               follow_up=grading._follow_up(t), score=0.0)
        else:
            return jsonify({"error": f"Unknown mode: {mode}"}), 400

        uid = _current_user_id()
        tid = payload.get("expected_term_id") or (payload.get("expected_pair", [None])[0])
        try:
            db.log_attempt(
                session_id=session_id, mode=mode,
                term_id=tid,
                question=question, user_answer=str(user_answer),
                verdict=result.verdict, score=result.score,
                meta=payload.get("meta"),
                user_id=uid,
            )
        except Exception:
            pass
        # SM-2 update (nur bei Term-bezogenen Modi)
        sched = None
        try:
            if tid and mode != "contrast":
                sched = spaced.record_answer(db.get_db(), user_id=uid,
                                             term_id=tid, verdict=result.verdict)
        except Exception:
            pass
        payload_out = result.to_dict()
        if sched:
            payload_out["scheduled"] = {
                "next_review_seconds": max(0, int(sched["next_review"] - __import__("time").time())),
                "interval_days": sched["interval_days"],
                "repetitions": sched["repetitions"],
            }
        return jsonify(payload_out)

    # ---------- Session ----------
    @app.route("/api/session/start", methods=["POST"])
    def api_session_start():
        p = request.get_json(silent=True) or {}
        uid = _current_user_id()
        sid = db.start_session(
            mode=p.get("mode", "mixed"),
            level=p.get("level"),
            category=p.get("category"),
            notes=p.get("notes"),
            user_id=uid,
        )
        return jsonify({"session_id": sid})

    @app.route("/api/session/<int:session_id>/end", methods=["POST"])
    def api_session_end(session_id: int):
        db.end_session(session_id)
        return jsonify({"ok": True})

    # ---------- Fortschritt / Schwächen ----------
    @app.route("/progress")
    def progress_view():
        uid = _current_user_id()
        stats = db.stats_by_term(uid)
        enriched = []
        for row in stats:
            t = data.term_by_id(row["term_id"])
            if t:
                enriched.append({**row, "term": t["term"],
                                 "category": t.get("category"),
                                 "level": t.get("level")})
        overall = db.overall_stats(uid)
        weakest = db.weakest_terms(limit=10, user_id=uid)
        weakest_full = [data.term_by_id(i) for i in weakest if data.term_by_id(i)]
        sp = spaced.progress_stats(db.get_db(), uid)
        due_ids = spaced.due_terms(db.get_db(), uid, limit=20)
        due_full = [data.term_by_id(i) for i in due_ids if data.term_by_id(i)]
        return render_template("progress.html", stats=enriched, overall=overall,
                               weakest=weakest_full, recent=db.recent_attempts(30, uid),
                               spaced=sp, due_terms=due_full)

    @app.route("/api/weakest")
    def api_weakest():
        uid = _current_user_id()
        return jsonify(db.weakest_terms(limit=request.args.get("limit", 10, type=int),
                                         user_id=uid))

    @app.route("/curriculum")
    def curriculum_view():
        uid = _current_user_id()
        stages = curriculum.all_stages(db.get_db(), uid)
        return render_template("curriculum.html", stages=stages)

    @app.route("/curriculum/<int:level>")
    def curriculum_stage(level: int):
        uid = _current_user_id()
        summary = curriculum.stage_summary(db.get_db(), uid, level)
        if summary["n_terms"] == 0:
            abort(404)
        terms = curriculum.stage_terms_with_progress(db.get_db(), uid, level)
        return render_template("curriculum_stage.html", summary=summary, terms=terms)

    @app.route("/api/due")
    def api_due():
        uid = _current_user_id()
        ids = spaced.due_terms(db.get_db(), uid,
                                limit=request.args.get("limit", 20, type=int))
        return jsonify({"count": len(ids), "term_ids": ids})

    # ---------- Health / Meta ----------
    @app.route("/api/meta")
    def api_meta():
        return jsonify({
            "version": 1,
            "n_terms": len(data.all_terms()),
            "n_pairs": len(data.confusion_pairs()),
            "levels": data.levels(),
            "categories": data.categories(),
        })

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404
