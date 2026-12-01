from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "Viewmore API"
    ENVIRONMENT: str = "development"

    # Neon PostgreSQL
    DATABASE_URL: str = f"sqlite:///{(BACKEND_DIR / 'viewmore_dev.db').as_posix()}"

    # TMDB
    TMDB_API_KEY: str = ""
    TMDB_READ_ACCESS_TOKEN: str = ""
    TMDB_BASE_URL: str = "https://api.themoviedb.org/3"
    TMDB_IMAGE_BASE_URL: str = "https://image.tmdb.org/t/p"

    # Auth / JWT
    JWT_SECRET: str = "viewmore-dev-jwt-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080  # 7 days

    # Neon Auth
    NEON_AUTH_BASE_URL: str = ""

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://viewmore-kappa.vercel.app",
    ]

    # Hybrid Recommendation Weights
    REC_WEIGHT_CF: float = 0.40
    REC_WEIGHT_CONTENT: float = 0.40
    REC_WEIGHT_POPULARITY: float = 0.20

    # ML Artifacts Directory
    ML_ARTIFACTS_DIR: str = str(BACKEND_DIR / "app" / "ml" / "artifacts")

    model_config = SettingsConfigDict(
        env_file=[
            str(ROOT_DIR / ".env"),
            str(ROOT_DIR / ".env.local"),
            str(BACKEND_DIR / ".env"),
        ],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def sqlalchemy_database_url(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if (
        s.ENVIRONMENT.lower() == "production"
        and s.JWT_SECRET == "viewmore-dev-jwt-secret-change-in-production"
    ):
        raise RuntimeError("JWT_SECRET must be set to a strong random secret in production")
    return s
