"""Admin operations for users, signs, stats, and learning resources."""

from __future__ import annotations

from typing import Any

from backend.database import get_db, row_to_dict


def list_users() -> list[dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT user_id, name, email, created_at FROM Users ORDER BY created_at DESC"
        ).fetchall()
    return [row_to_dict(r) for r in rows]


def create_sign(payload: dict[str, Any]) -> dict[str, Any]:
    required = ["sign_name", "meaning", "image_path", "category"]
    missing = [key for key in required if not str(payload.get(key, "")).strip()]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")
    language = str(payload.get("language") or "ISL").strip()
    if language.upper() != "ISL":
        raise ValueError("This project stores Indian Sign Language labels only.")
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO Signs (sign_name, meaning, image_path, category, description, language, source)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["sign_name"].strip(),
                payload["meaning"].strip(),
                payload["image_path"].strip(),
                payload["category"].strip(),
                str(payload.get("description") or "").strip(),
                "ISL",
                str(payload.get("source") or "").strip(),
            ),
        )
        row = conn.execute("SELECT * FROM Signs WHERE sign_id = ?", (cur.lastrowid,)).fetchone()
    return row_to_dict(row)


def update_sign(sign_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM Signs WHERE sign_id = ?", (sign_id,)).fetchone()
        if existing is None:
            return None
        language = str(payload.get("language") or existing["language"]).strip()
        if language.upper() != "ISL":
            raise ValueError("This project stores Indian Sign Language labels only.")
        conn.execute(
            """
            UPDATE Signs
            SET sign_name = ?, meaning = ?, image_path = ?, category = ?, description = ?, language = ?, source = ?
            WHERE sign_id = ?
            """,
            (
                str(payload.get("sign_name", existing["sign_name"])).strip(),
                str(payload.get("meaning", existing["meaning"])).strip(),
                str(payload.get("image_path", existing["image_path"])).strip(),
                str(payload.get("category", existing["category"])).strip(),
                str(payload.get("description", existing["description"])).strip(),
                "ISL",
                str(payload.get("source", existing["source"])).strip(),
                sign_id,
            ),
        )
        row = conn.execute("SELECT * FROM Signs WHERE sign_id = ?", (sign_id,)).fetchone()
    return row_to_dict(row)


def delete_sign(sign_id: int) -> bool:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM Signs WHERE sign_id = ?", (sign_id,))
        return cur.rowcount > 0


def recognition_stats() -> dict[str, Any]:
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) AS n FROM Recognition_History").fetchone()["n"]
        users = conn.execute("SELECT COUNT(*) AS n FROM Users").fetchone()["n"]
        signs = conn.execute("SELECT COUNT(*) AS n FROM Signs").fetchone()["n"]
        avg = conn.execute("SELECT AVG(confidence) AS v FROM Recognition_History").fetchone()["v"]
        top = conn.execute(
            """
            SELECT recognized_text, COUNT(*) AS n, AVG(confidence) AS avg_confidence
            FROM Recognition_History
            GROUP BY recognized_text
            ORDER BY n DESC
            LIMIT 10
            """
        ).fetchall()
        by_day = conn.execute(
            """
            SELECT substr(timestamp, 1, 10) AS day, COUNT(*) AS n
            FROM Recognition_History
            GROUP BY day
            ORDER BY day DESC
            LIMIT 14
            """
        ).fetchall()
    return {
        "total_recognitions": total,
        "registered_users": users,
        "sign_count": signs,
        "average_confidence": float(avg) if avg is not None else None,
        "top_signs": [row_to_dict(r) for r in top],
        "by_day": [row_to_dict(r) for r in by_day],
    }
