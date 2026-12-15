"""Pruebas unitarias de la capa HTTP con dobles (sin Docker)."""

from datetime import datetime

from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)


def _cliente() -> TestClient:
    deps = Dependencias(RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(AHORA))
    return TestClient(crear_app(deps))


def test_api_traduce_cita_no_encontrada_a_404():
    cliente = _cliente()

    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_api_traduce_datos_no_validos_a_422():
    cliente = _cliente()

    r = cliente.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600111222",
            "especialidad": "traumatologia",
            "inicio": "2026-11-30T10:00:00",
        },
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}
