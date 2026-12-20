from tests.conftest import register_and_login


def test_register_login_logout(client):
    bad = client.post("/api/auth/register", json={"name": "A", "email": "bad", "password": "short"})
    assert bad.status_code == 400

    created = client.post(
        "/api/auth/register",
        json={"name": "Tushar Student", "email": "user@example.com", "password": "Password1"},
    )
    assert created.status_code == 200
    assert created.get_json()["ok"] is True

    dup = client.post(
        "/api/auth/register",
        json={"name": "Tushar Student", "email": "user@example.com", "password": "Password1"},
    )
    assert dup.status_code == 400

    fail = client.post("/api/auth/login", json={"email": "user@example.com", "password": "wrong-password"})
    assert fail.status_code == 401

    ok = client.post("/api/auth/login", json={"email": "user@example.com", "password": "Password1"})
    assert ok.status_code == 200
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.get_json()["user"]["email"] == "user@example.com"

    client.post("/api/auth/logout")
    me2 = client.get("/api/auth/me")
    assert me2.status_code == 401


def test_seeded_demo_user_can_login(client):
    import config

    ok = client.post(
        "/api/auth/login",
        json={"email": config.DEMO_USER_EMAIL, "password": config.DEMO_USER_PASSWORD},
    )
    assert ok.status_code == 200
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.get_json()["user"]["email"] == config.DEMO_USER_EMAIL


def test_password_is_hashed(client, app):
    register_and_login(client)
    import config
    import sqlite3

    conn = sqlite3.connect(config.DATABASE_PATH)
    row = conn.execute("SELECT password_hash FROM Users WHERE email = ?", ("student@example.com",)).fetchone()
    conn.close()
    assert row is not None
    assert row[0] != "Password1"
    assert row[0].startswith("scrypt:") or row[0].startswith("pbkdf2:")
