"""Frage-Generator pro Lernmodus.

Jeder Generator liefert ein question-dict mit: id (transient), mode, prompt,
options (bei MC), expected (term_id / meaning-keywords / pair), meta.
"""
from __future__ import annotations
import random
import uuid
from typing import Any
from . import data


MODES = [
    "glossar",
    "term_to_meaning",     # B: Begriff -> Bedeutung (freie Antwort)
    "meaning_to_term",     # C: Bedeutung -> Begriff (freie Antwort)
    "mc_meaning_to_term",  # C-MC: Bedeutung -> Begriff (Multiple Choice)
    "mc_term_to_meaning",  # B-MC
    "contrast",            # D
    "scenario",            # E
    "lr_drill",            # F
    "true_false",          # T/F
]


def _pick_terms(level: int | None = None, category: str | None = None,
                include_tags: list[str] | None = None) -> list[dict[str, Any]]:
    terms = data.all_terms()
    if level is not None:
        terms = [t for t in terms if t.get("level") == level]
    if category:
        terms = [t for t in terms if t.get("category") == category]
    if include_tags:
        terms = [t for t in terms if any(tag in (t.get("tags") or []) for tag in include_tags)]
    return terms


def _random_other(pool: list[dict[str, Any]], exclude_ids: set[str], k: int) -> list[dict[str, Any]]:
    candidates = [t for t in pool if t["id"] not in exclude_ids]
    return random.sample(candidates, min(k, len(candidates)))


def gen_meaning_to_term(level: int | None = None, category: str | None = None) -> dict[str, Any]:
    terms = _pick_terms(level=level, category=category) or data.all_terms()
    t = random.choice(terms)
    prompt = t.get("example_prompt") or (
        f'Wie heißt der Aikido-Begriff für: „{t.get("short_definition_de","")}“?')
    return {
        "id": str(uuid.uuid4()),
        "mode": "meaning_to_term",
        "prompt": prompt,
        "expected_term_id": t["id"],
        "hint_category": t.get("category"),
        "meta": {"term_id": t["id"]},
    }


def gen_term_to_meaning(level: int | None = None, category: str | None = None) -> dict[str, Any]:
    terms = _pick_terms(level=level, category=category) or data.all_terms()
    t = random.choice(terms)
    return {
        "id": str(uuid.uuid4()),
        "mode": "term_to_meaning",
        "prompt": f'Was bedeutet „{t["term"]}“? Erkläre kurz in ein, zwei Sätzen.',
        "expected_term_id": t["id"],
        "meta": {"term_id": t["id"]},
    }


def gen_mc_meaning_to_term(level: int | None = None, category: str | None = None) -> dict[str, Any]:
    terms = _pick_terms(level=level, category=category) or data.all_terms()
    t = random.choice(terms)
    # Distractors bevorzugt aus common_confusions + gleicher Kategorie
    distractor_ids = list(t.get("common_confusions", []) or [])
    pool = _pick_terms(category=t.get("category")) or terms
    others = _random_other(pool, {t["id"], *distractor_ids}, 3 - len(distractor_ids))
    distractors = [data.term_by_id(i) for i in distractor_ids if data.term_by_id(i)][:3]
    distractors += others
    distractors = distractors[:3]
    options = [{"id": t["id"], "term": t["term"]}] + [
        {"id": d["id"], "term": d["term"]} for d in distractors
    ]
    random.shuffle(options)
    return {
        "id": str(uuid.uuid4()),
        "mode": "mc_meaning_to_term",
        "prompt": f'Welcher Begriff passt zu: „{t.get("short_definition_de","")}“?',
        "options": options,
        "expected_term_id": t["id"],
        "meta": {"term_id": t["id"]},
    }


def gen_mc_term_to_meaning(level: int | None = None, category: str | None = None) -> dict[str, Any]:
    terms = _pick_terms(level=level, category=category) or data.all_terms()
    t = random.choice(terms)
    pool = _pick_terms(category=t.get("category")) or terms
    others = _random_other(pool, {t["id"]}, 3)
    options = [{"id": t["id"], "text": t.get("short_definition_de", t["term"])}]
    for o in others:
        options.append({"id": o["id"], "text": o.get("short_definition_de", o["term"])})
    random.shuffle(options)
    return {
        "id": str(uuid.uuid4()),
        "mode": "mc_term_to_meaning",
        "prompt": f'Was bedeutet „{t["term"]}“?',
        "options": options,
        "expected_term_id": t["id"],
        "meta": {"term_id": t["id"]},
    }


def gen_contrast() -> dict[str, Any]:
    pairs = data.confusion_pairs()
    if not pairs:
        return gen_mc_meaning_to_term()
    p = random.choice(pairs)
    a_id, b_id = p["a"], p["b"]
    a = data.term_by_id(a_id); b = data.term_by_id(b_id)
    if not a or not b:
        return gen_mc_meaning_to_term()
    return {
        "id": str(uuid.uuid4()),
        "mode": "contrast",
        "prompt": f'Worin unterscheiden sich „{a["term"]}“ und „{b["term"]}“?',
        "expected_pair": [a_id, b_id],
        "hint": p.get("reason"),
        "meta": {"term_a_id": a_id, "term_b_id": b_id},
    }


_SCENARIO_TEMPLATES = [
    # (tags or categories, template, expected-finder)
    ({"category": "grip", "term_id": "katate-dori"},
     "Uke greift mit einer Hand eines deiner Handgelenke. Welcher Angriffsbegriff ist das?",
     "katate-dori"),
    ({"term_id": "morote-dori"},
     "Uke greift mit beiden Händen eines deiner Handgelenke. Welcher Angriff ist das?",
     "morote-dori"),
    ({"term_id": "ryote-dori"},
     "Uke greift gleichzeitig beide deiner Handgelenke. Welcher Angriff ist das?",
     "ryote-dori"),
    ({"term_id": "shomen-uchi"},
     "Uke schlägt senkrecht von oben auf deine Stirn. Welcher Angriff ist das?",
     "shomen-uchi"),
    ({"term_id": "yokomen-uchi"},
     "Uke schlägt diagonal zur Seite deines Kopfes. Welcher Angriff ist das?",
     "yokomen-uchi"),
    ({"term_id": "tsuki"},
     "Uke stößt gerade mit der Faust zu deinem Bauch. Welcher Angriff ist das?",
     "tsuki"),
    ({"term_id": "ai-hanmi"},
     "Du und uke stehen beide mit dem rechten Fuß vorn. Welcher Beziehungsbegriff beschreibt das?",
     "ai-hanmi"),
    ({"term_id": "gyaku-hanmi"},
     "Du stehst mit dem rechten Fuß vorn, uke mit dem linken. Wie heißt diese Stellungs­beziehung?",
     "gyaku-hanmi"),
    ({"term_id": "tenkan"},
     "Du verlässt die Angriffslinie durch eine kreisförmige Drehung und stehst dann seitlich hinter uke. Welcher Basisbegriff passt?",
     "tenkan"),
    ({"term_id": "irimi"},
     "Du trittst entschlossen in die offene Seite des Angreifers hinein, statt auszuweichen. Welcher Basisbegriff passt?",
     "irimi"),
    ({"term_id": "ushiro-ryote-dori"},
     "Uke greift von hinten beide deiner Handgelenke. Welcher Angriff ist das?",
     "ushiro-ryote-dori"),
    ({"term_id": "ushiro-kubi-shime"},
     "Uke würgt dich von hinten mit dem Arm um den Hals. Welcher Angriff ist das?",
     "ushiro-kubi-shime"),
    ({"term_id": "kaiten-nage"},
     "Ukes Kopf wird nach unten, der Arm nach oben geführt; eine große Kreisbewegung wirft uke nach vorn. Welcher Wurf ist das?",
     "kaiten-nage"),
    ({"term_id": "shiho-nage"},
     "Du führst ukes Arm über deine Schulter und drehst dich unter ihm hindurch; uke fällt rückwärts. Welcher Wurf ist das?",
     "shiho-nage"),
    ({"term_id": "kote-gaeshi"},
     "Du drehst ukes Handgelenk nach außen und bringst uke zu Fall. Welcher Wurf ist das?",
     "kote-gaeshi"),
    ({"term_id": "ikkyo"},
     "Du kontrollierst ukes gestreckten Arm über den Ellenbogen und führst ihn auf den Bauch. Welche Haltetechnik ist das?",
     "ikkyo"),
    ({"term_id": "zanshin"},
     "Nach dem Wurf bleibst du aufmerksam in Stand, Blick und Distanz — nicht mental abgeschaltet. Welches Prinzip zeigt sich?",
     "zanshin"),
    ({"term_id": "ma-ai"},
     "Ihr wählt die situations­gerechte Distanz zueinander — weit genug für Sicherheit, nah genug für Kontakt. Welcher Begriff ist das?",
     "ma-ai"),
]


def gen_scenario() -> dict[str, Any]:
    tmpl = random.choice(_SCENARIO_TEMPLATES)
    _, prompt, tid = tmpl
    t = data.term_by_id(tid)
    if not t:
        return gen_meaning_to_term()
    return {
        "id": str(uuid.uuid4()),
        "mode": "scenario",
        "prompt": prompt,
        "expected_term_id": tid,
        "meta": {"term_id": tid},
    }


_LR_POOL = [
    ("migi", "hidari"),
    ("ai-hanmi", "gyaku-hanmi"),
    ("omote", "ura"),
    ("mae", "ushiro"),
]


def gen_lr_drill() -> dict[str, Any]:
    pair = random.choice(_LR_POOL)
    focus = random.choice(pair)
    t = data.term_by_id(focus)
    other = data.term_by_id(pair[0] if pair[1] == focus else pair[1])
    if not t or not other:
        return gen_meaning_to_term()
    options = [
        {"id": t["id"], "term": t["term"]},
        {"id": other["id"], "term": other["term"]},
    ]
    random.shuffle(options)
    return {
        "id": str(uuid.uuid4()),
        "mode": "lr_drill",
        "prompt": f'Welcher der beiden Begriffe bedeutet „{t.get("short_definition_de","")}“?',
        "options": options,
        "expected_term_id": t["id"],
        "meta": {"term_id": t["id"], "pair": list(pair)},
    }


def gen_true_false(level: int | None = None, category: str | None = None) -> dict[str, Any]:
    """Baut eine Aussage — entweder korrekt (Term + eigene Def) oder vertauscht (Term + Def eines confusion-partner)."""
    terms = _pick_terms(level=level) or data.all_terms()
    t = random.choice(terms)
    use_truth = random.random() < 0.5
    confusions = t.get("common_confusions") or []
    if use_truth or not confusions:
        statement = f'„{t["term"]}“ bedeutet: {t.get("short_definition_de","")}'
        expected = True
        reference_id = t["id"]
    else:
        other = data.term_by_id(random.choice(confusions)) or data.term_by_id(confusions[0])
        if not other:
            return gen_mc_meaning_to_term()
        statement = f'„{t["term"]}“ bedeutet: {other.get("short_definition_de","")}'
        expected = False
        reference_id = t["id"]
    return {
        "id": str(uuid.uuid4()),
        "mode": "true_false",
        "prompt": f"Stimmt diese Aussage? {statement}",
        "expected_truth": expected,
        "expected_term_id": reference_id,
        "meta": {"term_id": reference_id},
    }


GENERATORS = {
    "meaning_to_term": gen_meaning_to_term,
    "term_to_meaning": gen_term_to_meaning,
    "mc_meaning_to_term": gen_mc_meaning_to_term,
    "mc_term_to_meaning": gen_mc_term_to_meaning,
    "contrast": gen_contrast,
    "scenario": gen_scenario,
    "lr_drill": gen_lr_drill,
    "true_false": gen_true_false,
}


def generate(mode: str, **opts) -> dict[str, Any]:
    gen = GENERATORS.get(mode)
    if not gen:
        raise ValueError(f"Unknown mode: {mode}")
    sig_levels = {"mc_meaning_to_term", "mc_term_to_meaning", "term_to_meaning",
                  "meaning_to_term", "true_false"}
    if mode in sig_levels:
        return gen(level=opts.get("level"), category=opts.get("category"))
    return gen()


def mixed_session_question(level: int | None = None,
                           due_pool: list[str] | None = None) -> dict[str, Any]:
    """Zufallsmix aus pädagogisch sinnvollen Modi.
    Wenn due_pool nicht leer: mit ~70% Wahrscheinlichkeit ein fälliger Term."""
    pool = ["mc_meaning_to_term", "meaning_to_term", "scenario",
            "contrast", "lr_drill", "true_false", "mc_term_to_meaning"]
    if due_pool and random.random() < 0.7:
        tid = random.choice(due_pool)
        return generate_for_term(tid)
    mode = random.choice(pool)
    if mode in ("mc_meaning_to_term", "meaning_to_term", "mc_term_to_meaning", "true_false"):
        return GENERATORS[mode](level=level)
    return GENERATORS[mode]()


def generate_for_term(term_id: str, prefer_mode: str | None = None) -> dict[str, Any]:
    """Baut eine Frage gezielt zu term_id. Modus wird je nach Lernstand variiert."""
    t = data.term_by_id(term_id)
    if not t:
        return mixed_session_question()
    mode = prefer_mode or random.choice([
        "mc_meaning_to_term", "meaning_to_term", "scenario"])
    if mode == "scenario":
        # Wenn keine Szenario-Vorlage für term_id existiert, fallback zu mc
        for spec in _SCENARIO_TEMPLATES:
            if spec[2] == term_id:
                return {
                    "id": str(__import__("uuid").uuid4()),
                    "mode": "scenario",
                    "prompt": spec[1],
                    "expected_term_id": term_id,
                    "meta": {"term_id": term_id},
                }
        mode = "mc_meaning_to_term"
    if mode == "mc_meaning_to_term":
        # MC mit gezieltem Term
        distractor_ids = list(t.get("common_confusions", []) or [])
        pool = _pick_terms(category=t.get("category")) or data.all_terms()
        others = _random_other(pool, {t["id"], *distractor_ids},
                                 3 - len(distractor_ids))
        distractors = [data.term_by_id(i) for i in distractor_ids if data.term_by_id(i)][:3]
        distractors += others
        distractors = distractors[:3]
        options = [{"id": t["id"], "term": t["term"]}] + [
            {"id": d["id"], "term": d["term"]} for d in distractors
        ]
        random.shuffle(options)
        return {
            "id": str(__import__("uuid").uuid4()),
            "mode": "mc_meaning_to_term",
            "prompt": f'Welcher Begriff passt zu: „{t.get("short_definition_de","")}“?',
            "options": options,
            "expected_term_id": t["id"],
            "meta": {"term_id": t["id"], "scheduled": True},
        }
    # meaning_to_term
    return {
        "id": str(__import__("uuid").uuid4()),
        "mode": "meaning_to_term",
        "prompt": t.get("example_prompt") or
                  f'Wie heißt der Aikido-Begriff für: „{t.get("short_definition_de","")}“?',
        "expected_term_id": t["id"],
        "hint_category": t.get("category"),
        "meta": {"term_id": t["id"], "scheduled": True},
    }
