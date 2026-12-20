"""Flask application for the ISL recognition demo."""

from __future__ import annotations

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

import config
from backend import admin as admin_ops
from backend import auth, recognition
from backend.database import init_db

app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static",
)
app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

init_db(seed=True)


def page_context(**extra):
    ctx = {
        "user_name": session.get("user_name"),
        "is_admin": session.get("role") == "admin",
        "logged_in": bool(session.get("user_id")),
    }
    ctx.update(extra)
    return ctx


@app.get("/")
def index():
    return render_template("index.html", **page_context())


@app.get("/register")
def register_page():
    return render_template("register.html", **page_context())


@app.get("/login")
def login_page():
    return render_template("login.html", **page_context())


@app.get("/dashboard")
def dashboard_page():
    if not session.get("user_id"):
        return redirect(url_for("login_page"))
    return render_template("dashboard.html", **page_context())


@app.get("/recognition")
def recognition_page():
    if not session.get("user_id"):
        return redirect(url_for("login_page"))
    return render_template("recognition.html", **page_context())


@app.get("/learning")
def learning_page():
    return render_template("learning.html", **page_context())


@app.get("/sentence")
def sentence_page():
    if not session.get("user_id"):
        return redirect(url_for("login_page"))
    return render_template("sentence.html", **page_context())


@app.get("/history")
def history_page():
    if not session.get("user_id"):
        return redirect(url_for("login_page"))
    return render_template("history.html", **page_context())


@app.get("/about")
def about_page():
    return render_template("about.html", **page_context())


@app.get("/admin")
def admin_page():
    return render_template("admin.html", **page_context())


@app.post("/api/auth/register")
def api_register():
    data = request.get_json(silent=True) or request.form
    user, error = auth.register_user(data.get("name", ""), data.get("email", ""), data.get("password", ""))
    if error:
        return jsonify({"ok": False, "error": error}), 400
    return jsonify({"ok": True, "user": user})


@app.post("/api/auth/login")
def api_login():
    data = request.get_json(silent=True) or request.form
    user, error = auth.login_user(data.get("email", ""), data.get("password", ""))
    if error:
        return jsonify({"ok": False, "error": error}), 401
    return jsonify({"ok": True, "user": user})


@app.post("/api/auth/logout")
def api_logout():
    auth.logout()
    return jsonify({"ok": True})


@app.get("/api/auth/me")
def api_me():
    user = auth.current_user()
    if not user:
        return jsonify({"ok": False, "error": "Not logged in."}), 401
    return jsonify({"ok": True, "user": user})


@app.get("/api/recognize/status")
def api_recognize_status():
    return jsonify({"ok": True, **recognition.recognition_status()})


@app.post("/api/recognize/start")
@auth.login_required
def api_recognize_start():
    return jsonify(recognition.start_session())


@app.post("/api/recognize/stop")
@auth.login_required
def api_recognize_stop():
    return jsonify(recognition.stop_session())


@app.post("/api/recognize/clear")
@auth.login_required
def api_recognize_clear():
    return jsonify(recognition.clear_session())


@app.post("/api/recognize/demo")
@auth.login_required
def api_recognize_demo():
    data = request.get_json(silent=True) or {}
    result = recognition.select_demo_sign(data.get("sign_name", ""))
    code = 200 if result.get("ok") else 400
    return jsonify(result), code


@app.get("/api/signs")
def api_signs():
    category = request.args.get("category")
    return jsonify({"ok": True, "signs": recognition.list_signs(category)})


@app.get("/api/history")
@auth.login_required
def api_history():
    return jsonify({"ok": True, "history": recognition.list_history(session["user_id"])})


@app.post("/api/history")
@auth.login_required
def api_history_save():
    data = request.get_json(silent=True) or {}
    try:
        row = recognition.save_history(session["user_id"], data.get("recognized_text", ""), data.get("confidence"))
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    return jsonify({"ok": True, "item": row})


@app.delete("/api/history/<int:history_id>")
@auth.login_required
def api_history_delete(history_id: int):
    deleted = recognition.delete_history_item(session["user_id"], history_id)
    if not deleted:
        return jsonify({"ok": False, "error": "History item not found."}), 404
    return jsonify({"ok": True})


@app.delete("/api/history")
@auth.login_required
def api_history_clear():
    n = recognition.clear_history(session["user_id"])
    return jsonify({"ok": True, "deleted": n})


@app.get("/api/sentence")
@auth.login_required
def api_sentence_get():
    words = recognition.get_sentence()
    return jsonify({"ok": True, "words": words, "sentence": " ".join(words)})


@app.post("/api/sentence/add")
@auth.login_required
def api_sentence_add():
    data = request.get_json(silent=True) or {}
    try:
        words = recognition.add_sentence_word(data.get("word", ""))
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    return jsonify({"ok": True, "words": words, "sentence": " ".join(words)})


@app.post("/api/sentence/remove")
@auth.login_required
def api_sentence_remove():
    data = request.get_json(silent=True) or {}
    try:
        words = recognition.remove_sentence_word(int(data.get("index", -1)))
    except (ValueError, TypeError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    return jsonify({"ok": True, "words": words, "sentence": " ".join(words)})


@app.post("/api/sentence/clear")
@auth.login_required
def api_sentence_clear():
    words = recognition.clear_sentence()
    return jsonify({"ok": True, "words": words, "sentence": ""})


@app.post("/api/admin/login")
def api_admin_login():
    data = request.get_json(silent=True) or request.form
    admin, error = auth.login_admin(data.get("username", ""), data.get("password", ""))
    if error:
        return jsonify({"ok": False, "error": error}), 401
    return jsonify({"ok": True, "admin": admin})


@app.get("/api/admin/users")
@auth.admin_required
def api_admin_users():
    return jsonify({"ok": True, "users": admin_ops.list_users()})


@app.get("/api/admin/stats")
@auth.admin_required
def api_admin_stats():
    return jsonify({"ok": True, "stats": admin_ops.recognition_stats()})


@app.post("/api/admin/signs")
@auth.admin_required
def api_admin_create_sign():
    data = request.get_json(silent=True) or {}
    try:
        sign = admin_ops.create_sign(data)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    return jsonify({"ok": True, "sign": sign})


@app.put("/api/admin/signs/<int:sign_id>")
@auth.admin_required
def api_admin_update_sign(sign_id: int):
    data = request.get_json(silent=True) or {}
    try:
        sign = admin_ops.update_sign(sign_id, data)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    if sign is None:
        return jsonify({"ok": False, "error": "Sign not found."}), 404
    return jsonify({"ok": True, "sign": sign})


@app.delete("/api/admin/signs/<int:sign_id>")
@auth.admin_required
def api_admin_delete_sign(sign_id: int):
    if not admin_ops.delete_sign(sign_id):
        return jsonify({"ok": False, "error": "Sign not found."}), 404
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
