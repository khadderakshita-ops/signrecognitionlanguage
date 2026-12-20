import sqlite3

import config
from backend.database import init_db
from werkzeug.security import check_password_hash


def test_schema_tables_and_seed(app):
    init_db(seed=True)
    conn = sqlite3.connect(config.DATABASE_PATH)
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"Users", "Signs", "Recognition_History", "Admin"} <= tables
    n = conn.execute("SELECT COUNT(*) FROM Signs").fetchone()[0]
    languages = {row[0] for row in conn.execute("SELECT DISTINCT language FROM Signs")}
    demo = conn.execute("SELECT password_hash FROM Users WHERE email = ?", (config.DEMO_USER_EMAIL,)).fetchone()
    admin = conn.execute("SELECT password_hash FROM Admin WHERE username = ?", (config.ADMIN_USERNAME,)).fetchone()
    conn.close()
    assert n >= 40
    assert languages == {"ISL"}
    assert demo is not None
    assert check_password_hash(demo[0], config.DEMO_USER_PASSWORD)
    assert admin is not None
    assert check_password_hash(admin[0], config.ADMIN_PASSWORD)
