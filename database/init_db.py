"""Create the SQLite database and seed admin, demo user, and learning signs."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.database import init_db


def main() -> None:
    init_db(seed=True)
    print("Database initialized.")


if __name__ == "__main__":
    main()
