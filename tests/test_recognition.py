from tests.conftest import register_and_login


def test_demo_mode_requires_login(client):
    res = client.post("/api/recognize/start")
    assert res.status_code == 401


def test_demo_mode_selects_catalog_sign(client):
    register_and_login(client)
    idle = client.post("/api/recognize/demo", json={"sign_name": "Hello"})
    assert idle.status_code == 400
    started = client.post("/api/recognize/start")
    assert started.status_code == 200
    assert started.get_json()["mode"] == "demo"
    chosen = client.post("/api/recognize/demo", json={"sign_name": "Hello"})
    body = chosen.get_json()
    assert chosen.status_code == 200
    assert body["label"] == "Hello"
    assert body["status"] == "demo"
    assert body["confidence"] is None
    assert body["model_ready"] is False
    assert "machine learning" in body["message"].lower() or "demo" in body["message"].lower()


def test_demo_mode_rejects_unknown_sign(client):
    register_and_login(client)
    client.post("/api/recognize/start")
    res = client.post("/api/recognize/demo", json={"sign_name": "NotARealSign"})
    assert res.status_code == 400
    assert res.get_json()["ok"] is False


def test_recognize_status_is_honest(client):
    body = client.get("/api/recognize/status").get_json()
    assert body["mode"] == "demo"
    assert body["model_ready"] is False
    assert body["ml_connected"] is False
