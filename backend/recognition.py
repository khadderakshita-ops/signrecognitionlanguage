"""Demo recognition session, history, signs, and sentence state.

This v1 backend does not run a trained model. Demo selections are labelled
as placeholder results so the rest of the app can be demonstrated live.
"""

from __future__ import annotations

from typing import Any

from flask import session

from backend.database import get_db, row_to_dict, utc_now

DEMO_MESSAGE = (
    "Demo Mode. This result is a presenter-selected ISL gloss. "
    "No machine learning model is running."
)


def recognition_status() -> dict[str, Any]:
    return {
        "mode": "demo",
        "model_ready": False,
        "ml_connected": False,
        "language": "ISL",
        "message": "Demo Mode is active. The ML backend is not connected yet.",
    }


def start_session() -> dict[str, Any]:
    session["recognition_active"] = True
    session["last_prediction"] = None
    return {
        "ok": True,
        "active": True,
        "status": "demo",
        "label": None,
        "confidence": None,
        "mode": "demo",
        "model_ready": False,
        "message": "Webcam preview started. Choose a sign in Demo Mode to continue the walkthrough.",
    }


def stop_session() -> dict[str, Any]:
    session["recognition_active"] = False
    last = session.get("last_prediction") or {}
    return {
        "ok": True,
        "active": False,
        "status": "demo" if last.get("label") else "idle",
        "label": last.get("label"),
        "confidence": None,
        "mode": "demo",
        "model_ready": False,
        "message": last.get("message") or "Recognition preview stopped.",
    }


def clear_session() -> dict[str, Any]:
    session["last_prediction"] = None
    session["recognition_active"] = False
    return {
        "ok": True,
        "status": "idle",
        "message": "Recognition cleared.",
        "label": None,
        "confidence": None,
        "mode": "demo",
    }


def select_demo_sign(sign_name: str) -> dict[str, Any]:
    if not session.get("recognition_active"):
        return {"ok": False, "error": "Recognition is not active. Press Start first.", "status": "idle"}
    name = (sign_name or "").strip()
    if not name:
        return {"ok": False, "error": "Choose a sign for Demo Mode.", "status": "demo"}
    with get_db() as conn:
        row = conn.execute(
            "SELECT sign_name, language FROM Signs WHERE sign_name = ? AND language = 'ISL'",
            (name,),
        ).fetchone()
    if row is None:
        return {"ok": False, "error": "That sign is not in the ISL learning catalog.", "status": "demo"}
    result = {
        "ok": True,
        "status": "demo",
        "label": row["sign_name"],
        "confidence": None,
        "mode": "demo",
        "model_ready": False,
        "message": DEMO_MESSAGE,
    }
    session["last_prediction"] = result
    return result


def save_history(user_id: int, text: str, confidence: float | None) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise ValueError("Recognized text is required.")
    stored_confidence = 0.0 if confidence is None else float(confidence)
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO Recognition_History (user_id, recognized_text, confidence, timestamp)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, text, stored_confidence, utc_now()),
        )
        row = conn.execute(
            "SELECT * FROM Recognition_History WHERE history_id = ?",
            (cur.lastrowid,),
        ).fetchone()
    item = row_to_dict(row)
    item["demo"] = stored_confidence == 0.0
    return item


def list_history(user_id: int) -> list[dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT history_id, user_id, recognized_text, confidence, timestamp
            FROM Recognition_History WHERE user_id = ? ORDER BY timestamp DESC, history_id DESC
            """,
            (user_id,),
        ).fetchall()
    items = []
    for row in rows:
        item = row_to_dict(row)
        item["demo"] = float(item["confidence"]) == 0.0
        items.append(item)
    return items


def delete_history_item(user_id: int, history_id: int) -> bool:
    with get_db() as conn:
        cur = conn.execute(
            "DELETE FROM Recognition_History WHERE history_id = ? AND user_id = ?",
            (history_id, user_id),
        )
        return cur.rowcount > 0


def clear_history(user_id: int) -> int:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM Recognition_History WHERE user_id = ?", (user_id,))
        return cur.rowcount


def list_signs(category: str | None = None) -> list[dict[str, Any]]:
    with get_db() as conn:
        if category:
            rows = conn.execute(
                "SELECT * FROM Signs WHERE category = ? ORDER BY sign_name",
                (category,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM Signs ORDER BY category, sign_name").fetchall()
    return [row_to_dict(r) for r in rows]


def get_sentence() -> list[str]:
    words = session.get("sentence_words")
    if not isinstance(words, list):
        words = []
        session["sentence_words"] = words
    return words


def add_sentence_word(word: str) -> list[str]:
    word = (word or "").strip()
    if not word:
        raise ValueError("Word is required.")
    words = get_sentence()
    words.append(word)
    session["sentence_words"] = words
    return words


def remove_sentence_word(index: int) -> list[str]:
    words = get_sentence()
    if index < 0 or index >= len(words):
        raise ValueError("Word index is out of range.")
    words.pop(index)
    session["sentence_words"] = words
    return words


def clear_sentence() -> list[str]:
    session["sentence_words"] = []
    return []
