"""Application configuration. Paths are relative to the repository root."""

from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-in-production")
DATABASE_PATH = Path(os.environ.get("DATABASE_PATH", ROOT / "database" / "app.db"))
SCHEMA_PATH = ROOT / "database" / "schema.sql"

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@ISL2026")
DEMO_USER_EMAIL = os.environ.get("DEMO_USER_EMAIL", "demo@isl.local")
DEMO_USER_PASSWORD = os.environ.get("DEMO_USER_PASSWORD", "Demo@ISL2026")
DEMO_USER_NAME = "Demo Student"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
