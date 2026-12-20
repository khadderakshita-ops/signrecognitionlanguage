"""Registration, login, logout, and session helpers."""

from __future__ import annotations

import re
from functools import wraps
from typing import Any, Callable

from flask import jsonify, session
from werkzeug.security import check_password_hash, generate_password_hash

from backend.database import get_db, row_to_dict, utc_now

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration(name: str, email: str, password: str) -> str | None:
    if not name or len(name.strip()) < 2:
        return "Name must contain at least 2 characters."
    if not email or not EMAIL_RE.match(email.strip()):
        return "Enter a valid email address."
    if not password or len(password) < 8:
        return "Password must contain at least 8 characters."
    return None


def register_user(name: str, email: str, password: str) -> tuple[dict[str, Any] | None, str | None]:
    error = validate_registration(name, email, password)
    if error:
        return None, error
    email_n = email.strip().lower()
    with get_db() as conn:
        existing = conn.execute("SELECT user_id FROM Users WHERE email = ?", (email_n,)).fetchone()
        if existing:
            return None, "An account with this email already exists."
        cur = conn.execute(
            "INSERT INTO Users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (name.strip(), email_n, generate_password_hash(password), utc_now()),
        )
        user_id = cur.lastrowid
        row = conn.execute(
            "SELECT user_id, name, email, created_at FROM Users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    return row_to_dict(row), None


def login_user(email: str, password: str) -> tuple[dict[str, Any] | None, str | None]:
    if not email or not password:
        return None, "Email and password are required."
    with get_db() as conn:
        row = conn.execute("SELECT * FROM Users WHERE email = ?", (email.strip().lower(),)).fetchone()
    if row is None or not check_password_hash(row["password_hash"], password):
        return None, "Invalid email or password."
    user = {"user_id": row["user_id"], "name": row["name"], "email": row["email"], "created_at": row["created_at"]}
    session.clear()
    session["user_id"] = user["user_id"]
    session["user_name"] = user["name"]
    session["role"] = "user"
    return user, None


def login_admin(username: str, password: str) -> tuple[dict[str, Any] | None, str | None]:
    if not username or not password:
        return None, "Username and password are required."
    with get_db() as conn:
        row = conn.execute("SELECT * FROM Admin WHERE username = ?", (username.strip(),)).fetchone()
    if row is None or not check_password_hash(row["password_hash"], password):
        return None, "Invalid admin credentials."
    session.clear()
    session["admin_id"] = row["admin_id"]
    session["admin_username"] = row["username"]
    session["role"] = "admin"
    return {"admin_id": row["admin_id"], "username": row["username"]}, None


def logout() -> None:
    session.clear()


def current_user() -> dict[str, Any] | None:
    user_id = session.get("user_id")
    if not user_id:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT user_id, name, email, created_at FROM Users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    return row_to_dict(row)


def login_required(fn: Callable) -> Callable:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"ok": False, "error": "Login required."}), 401
        return fn(*args, **kwargs)

    return wrapper


def admin_required(fn: Callable) -> Callable:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin" or not session.get("admin_id"):
            return jsonify({"ok": False, "error": "Admin login required."}), 401
        return fn(*args, **kwargs)

    return wrapper
