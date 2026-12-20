from pathlib import Path

PAGES = [
    "/",
    "/register",
    "/login",
    "/learning",
    "/about",
    "/admin",
]


def test_public_pages_render(client):
    for path in PAGES:
        res = client.get(path)
        assert res.status_code == 200, path
        assert b"ISL" in res.data


def test_protected_pages_redirect(client):
    for path in ("/dashboard", "/recognition", "/sentence", "/history"):
        res = client.get(path)
        assert res.status_code in (301, 302)


def test_learning_images_exist(client, app):
    signs = client.get("/api/signs").get_json()["signs"]
    static_root = Path(app.static_folder)
    missing = []
    for sign in signs:
        rel = sign["image_path"].replace("/static/", "")
        if not (static_root / rel).exists():
            missing.append(sign["image_path"])
    assert missing == []


def test_nav_targets_exist(client):
    html = client.get("/").get_data(as_text=True)
    for href in ("/login", "/register", "/learning", "/about", "/admin"):
        assert href in html
