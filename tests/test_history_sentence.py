from tests.conftest import register_and_login


def test_history_crud(client):
    register_and_login(client)
    saved = client.post("/api/history", json={"recognized_text": "Hello", "confidence": 0.91})
    assert saved.status_code == 200
    history_id = saved.get_json()["item"]["history_id"]
    listed = client.get("/api/history").get_json()["history"]
    assert listed[0]["recognized_text"] == "Hello"
    deleted = client.delete(f"/api/history/{history_id}")
    assert deleted.status_code == 200
    assert client.get("/api/history").get_json()["history"] == []


def test_sentence_builder(client):
    register_and_login(client)
    client.post("/api/sentence/add", json={"word": "Hello"})
    client.post("/api/sentence/add", json={"word": "Father"})
    data = client.get("/api/sentence").get_json()
    assert data["sentence"] == "Hello Father"
    client.post("/api/sentence/remove", json={"index": 0})
    data = client.get("/api/sentence").get_json()
    assert data["sentence"] == "Father"
    client.post("/api/sentence/clear")
    assert client.get("/api/sentence").get_json()["words"] == []
