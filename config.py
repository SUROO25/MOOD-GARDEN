import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

ON_VERCEL = bool(os.environ.get("VERCEL"))


def _secret(name, local_default):
    value = os.environ.get(name)
    if not value and ON_VERCEL:
        raise RuntimeError(f"Add {name} in Vercel: Settings > Environment Variables")
    return value or local_default


def _database_url():
    url = os.environ.get("DATABASE_URL")
    if url:
        # Hosted Postgres gives postgres:// or postgresql://; use the psycopg 3 driver.
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix):]
        return url
    if ON_VERCEL:
        # Temporary demo storage: data is lost when the server restarts.
        return "sqlite:////tmp/mood_garden.db"
    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)
    return f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'mood_garden.db')}"


class Config:
    SECRET_KEY = _secret("SECRET_KEY", "dev-secret-change-me-local-only-000000")
    JWT_SECRET_KEY = _secret("JWT_SECRET_KEY", "dev-jwt-secret-change-me-local-only-000")

    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Auto-logout after inactivity: short-lived access token + refresh token
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    JWT_TOKEN_LOCATION = ["headers"]

    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
