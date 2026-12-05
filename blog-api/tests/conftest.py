import os
import importlib.util

os.environ["ADMIN_KEY"] = "clave-de-prueba"
os.environ["DATABASE_URL"] = "sqlite://"     # la app real nunca se usa en pruebas

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.core.database import Base, activar_fk, get_db
from app.main import app


@pytest.fixture
def client():
    """Cada prueba tiene su propia base en memoria, vacía."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    activar_fk(engine)
    Base.metadata.create_all(engine)
    Sesion = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def _db():
        db = Sesion()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _db
    options = {"use_uvloop": True} if importlib.util.find_spec("uvloop") else {}
    yield TestClient(app, backend_options=options)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def H():
    return {"Authorization": "Bearer clave-de-prueba"}
