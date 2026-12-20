"""SQLite access for users, signs, history, and admin accounts."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from werkzeug.security import generate_password_hash

import config


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    path = Path(db_path or config.DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    conn = connect(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None, seed: bool = True) -> None:
    schema = config.SCHEMA_PATH.read_text(encoding="utf-8")
    with get_db(db_path) as conn:
        conn.executescript(schema)
        if seed:
            _seed(conn)
            _refresh_seed_copy(conn)


def _seed(conn: sqlite3.Connection) -> None:
    admin = conn.execute("SELECT admin_id FROM Admin WHERE username = ?", (config.ADMIN_USERNAME,)).fetchone()
    if admin is None:
        conn.execute(
            "INSERT INTO Admin (username, password_hash) VALUES (?, ?)",
            (config.ADMIN_USERNAME, generate_password_hash(config.ADMIN_PASSWORD)),
        )
    demo = conn.execute("SELECT user_id FROM Users WHERE email = ?", (config.DEMO_USER_EMAIL,)).fetchone()
    if demo is None:
        conn.execute(
            "INSERT INTO Users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (
                config.DEMO_USER_NAME,
                config.DEMO_USER_EMAIL,
                generate_password_hash(config.DEMO_USER_PASSWORD),
                utc_now(),
            ),
        )
    count = conn.execute("SELECT COUNT(*) AS n FROM Signs").fetchone()["n"]
    if count == 0:
        conn.executemany(
            """
            INSERT INTO Signs (sign_name, meaning, image_path, category, description, language, source)
            VALUES (:sign_name, :meaning, :image_path, :category, :description, :language, :source)
            """,
            SEED_SIGNS,
        )


def _refresh_seed_copy(conn: sqlite3.Connection) -> None:
    """Keep seeded learning copy honest after description or image updates."""
    for row in SEED_SIGNS:
        conn.execute(
            """
            UPDATE Signs
            SET meaning = ?, image_path = ?, category = ?, description = ?, language = ?, source = ?
            WHERE sign_name = ? AND category = ?
            """,
            (
                row["meaning"],
                row["image_path"],
                row["category"],
                row["description"],
                row["language"],
                row["source"],
                row["sign_name"],
                row["category"],
            ),
        )


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


# Learning vocabulary uses verified INCLUDE ISL labels. Word cards without an
# extracted INCLUDE still are labelled learning cards, not sign photographs.
# RealSign alphabet photos mix one-handed and two-handed contributor handshapes.
SEED_SIGNS: list[dict[str, str]] = [
    # Greetings from INCLUDE-50
    {"sign_name": "Hello", "meaning": "A greeting used when meeting someone.", "image_path": "/static/images/signs/hello.jpg", "category": "greetings", "description": "ISL greeting. INCLUDE-50 label: Hello. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Thank you", "meaning": "Used to express gratitude.", "image_path": "/static/images/signs/thank_you.jpg", "category": "greetings", "description": "ISL expression of thanks. INCLUDE label: Thank you. The photograph is a still from an INCLUDE greeting video.", "language": "ISL", "source": "INCLUDE, Zenodo 4010759, CC BY 4.0. Sridhar et al., ACM MM 2020."},
    {"sign_name": "Good Morning", "meaning": "A morning greeting.", "image_path": "/static/images/signs/good_morning.jpg", "category": "greetings", "description": "ISL morning greeting. INCLUDE-50 label: Good Morning. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    # Family / people from INCLUDE-50
    {"sign_name": "Father", "meaning": "Male parent.", "image_path": "/static/images/signs/father.jpg", "category": "family", "description": "ISL family sign. INCLUDE-50 label: Father. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Brother", "meaning": "Male sibling.", "image_path": "/static/images/signs/brother.jpg", "category": "family", "description": "ISL family sign. INCLUDE-50 label: Brother. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Boy", "meaning": "A male child.", "image_path": "/static/images/signs/boy.jpg", "category": "family", "description": "ISL people sign. INCLUDE-50 label: Boy. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Girl", "meaning": "A female child.", "image_path": "/static/images/signs/girl.jpg", "category": "family", "description": "ISL people sign. INCLUDE-50 label: Girl. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    # Everyday words
    {"sign_name": "House", "meaning": "A place where people live.", "image_path": "/static/images/signs/house.jpg", "category": "everyday", "description": "ISL everyday noun. INCLUDE-50 label: House. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Dog", "meaning": "A common domestic animal.", "image_path": "/static/images/signs/dog.jpg", "category": "everyday", "description": "ISL animal sign. INCLUDE-50 label: Dog. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Teacher", "meaning": "A person who teaches.", "image_path": "/static/images/signs/teacher.jpg", "category": "everyday", "description": "ISL occupation sign. INCLUDE-50 label: Teacher. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Pen", "meaning": "A writing tool.", "image_path": "/static/images/signs/pen.jpg", "category": "everyday", "description": "ISL object sign. INCLUDE-50 label: Pen. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "I", "meaning": "The speaker referring to themselves.", "image_path": "/static/images/signs/i.jpg", "category": "everyday", "description": "ISL pronoun. INCLUDE-50 label: I. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    # Expressions
    {"sign_name": "Happy", "meaning": "Feeling pleased.", "image_path": "/static/images/signs/happy.jpg", "category": "expressions", "description": "ISL expression. INCLUDE-50 label: happy. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    {"sign_name": "Good", "meaning": "Positive quality or approval.", "image_path": "/static/images/signs/good.jpg", "category": "expressions", "description": "ISL expression. INCLUDE-50 label: good. If this card shows only the gloss, it is a labelled learning card, not a sign photograph.", "language": "ISL", "source": "INCLUDE / INCLUDE-50, CC BY 4.0"},
    *[
        {
            "sign_name": letter,
            "meaning": f"ISL fingerspelling for the letter {letter}.",
            "image_path": f"/static/images/signs/alphabet_{letter.lower()}.jpg",
            "category": "alphabet",
            "description": (
                f"Letter {letter} from the RealSign Indian Sign Language Dataset. "
                "RealSign contributor photos include both one-handed and two-handed handshapes. "
                "Traditional ISL fingerspelling is two-handed. This image is not an ISLRTC chart and is not labelled as ASL."
            ),
            "language": "ISL",
            "source": "RealSign Indian Sign Language Dataset, CC0-1.0. Labelled ISL, not ASL.",
        }
        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ],
    *[
        {
            "sign_name": str(n),
            "meaning": f"The number {n}.",
            "image_path": f"/static/images/signs/number_{n}.jpg",
            "category": "numbers",
            "description": f"ISL number {n}. Practise the numeral as an isolated sign. This project does not claim a full ISL number chart photograph.",
            "language": "ISL",
            "source": "Project learning card labelled ISL.",
        }
        for n in range(0, 10)
    ],
]
