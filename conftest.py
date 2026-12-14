"""Pruebas: cada prueba usa una base SQLite nueva en una carpeta temporal, con los datos inventados."""
import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DB_PATH": str(tmp_path / "prueba.db"), "SECRET_KEY": "prueba"})
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def entrar(client):
    """entrar("carolina.mejia") deja la sesión abierta como esa persona inventada."""
    def _entrar(usuario: str):
        correo = usuario if "@" in usuario else f"{usuario}@prueba-colegio.test"
        r = client.post("/ingreso", data={"correo": correo})
        assert r.status_code == 302, f"No pudo entrar como {correo}"
        return client
    return _entrar
