def test_index_renders(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Aikido" in r.data


def test_glossar_renders(client):
    r = client.get("/glossar")
    assert r.status_code == 200
    assert b"ai-hanmi" in r.data or b"hanmi" in r.data


def test_glossar_search(client):
    r = client.get("/glossar?q=kokyu")
    assert r.status_code == 200
    assert b"kokyu" in r.data


def test_term_detail(client):
    r = client.get("/term/ai-hanmi")
    assert r.status_code == 200
    assert b"ai-hanmi" in r.data


def test_term_detail_404(client):
    r = client.get("/term/does-not-exist")
    assert r.status_code == 404


def test_api_meta(client):
    r = client.get("/api/meta")
    assert r.status_code == 200
    data = r.get_json()
    assert data["n_terms"] > 0
    assert isinstance(data["categories"], list)


def test_api_question_and_answer_flow_mc(client):
    r = client.post("/api/question", json={"mode": "mc_meaning_to_term"})
    assert r.status_code == 200
    q = r.get_json()
    assert q["mode"] == "mc_meaning_to_term"
    correct = q["expected_term_id"]
    ans = client.post("/api/answer", json={
        "mode": "mc_meaning_to_term",
        "selected_id": correct,
        "expected_term_id": correct,
        "question": q["prompt"],
    })
    assert ans.status_code == 200
    j = ans.get_json()
    assert j["verdict"] == "correct"


def test_api_question_meaning_to_term(client):
    r = client.post("/api/question", json={"mode": "meaning_to_term", "level": 1})
    assert r.status_code == 200
    q = r.get_json()
    ans = client.post("/api/answer", json={
        "mode": "meaning_to_term",
        "answer": q["expected_term_id"],  # wir antworten mit der id als Termname
        "expected_term_id": q["expected_term_id"],
        "question": q["prompt"],
    })
    assert ans.status_code == 200
    j = ans.get_json()
    assert j["verdict"] in ("correct", "close")


def test_api_session_lifecycle(client):
    s = client.post("/api/session/start", json={"mode": "mixed"}).get_json()
    assert s["session_id"]
    end = client.post(f"/api/session/{s['session_id']}/end")
    assert end.status_code == 200
