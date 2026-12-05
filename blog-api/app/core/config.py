"""Configuración leída de variables de entorno (se lee en cada uso, así las pruebas pueden cambiarla)."""
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    limite_cuerpo = 100 * 1024   # RNF-06: 100 KB
    limite_maximo = 50           # RNF-06: máximo de ?limite=

    @property
    def database_url(self) -> str:
        return os.environ.get("DATABASE_URL", f"sqlite:///{PROJECT_ROOT / 'blog.db'}")

    @property
    def admin_key(self) -> str:
        return os.environ.get("ADMIN_KEY", "")

    @property
    def cors_origins(self) -> list[str]:
        crudo = os.environ.get("CORS_ORIGINS", "http://127.0.0.1:5500,http://127.0.0.1:5501,http://localhost:5500,http://localhost:5501")
        return [o.strip() for o in crudo.split(",") if o.strip()]


settings = Settings()
