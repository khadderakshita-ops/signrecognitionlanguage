import config


def test_admin_requires_login(client):
    res = client.get("/api/admin/users")
    assert res.status_code == 401


def test_admin_crud_and_stats(client):
    login = client.post("/api/admin/login", json={"username": config.ADMIN_USERNAME, "password": config.ADMIN_PASSWORD})
    assert login.status_code == 200
    users = client.get("/api/admin/users")
    assert users.status_code == 200
    created = client.post(
        "/api/admin/signs",
        json={
            "sign_name": "Please",
            "meaning": "A polite request.",
            "image_path": "/static/images/signs/hello.jpg",
            "category": "expressions",
            "description": "Learning resource added by admin.",
            "language": "ISL",
        },
    )
    assert created.status_code == 200
    sign_id = created.get_json()["sign"]["sign_id"]
    updated = client.put(f"/api/admin/signs/{sign_id}", json={"meaning": "Please, a polite request."})
    assert updated.get_json()["sign"]["meaning"].startswith("Please")
    stats = client.get("/api/admin/stats")
    assert stats.status_code == 200
    deleted = client.delete(f"/api/admin/signs/{sign_id}")
    assert deleted.status_code == 200
    reject = client.post(
        "/api/admin/signs",
        json={
            "sign_name": "Hello",
            "meaning": "Greeting",
            "image_path": "/static/images/signs/hello.jpg",
            "category": "greetings",
            "language": "ASL",
        },
    )
    assert reject.status_code == 400
