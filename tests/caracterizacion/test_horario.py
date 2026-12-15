"""Pruebas de caracterización del horario (Paso E.3: EP y BVA)."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "codigo", "detalle"),
    [
        (7, 45, 422, "Fuera del horario de consulta"),
        (8, 0, 201, None),
        (8, 15, 201, None),
        (10, 0, 201, None),
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),
        (19, 15, 201, None),
        (19, 30, 201, None),
        (19, 45, 422, "Fuera del horario de consulta"),
    ],
    ids=[
        "07:45",
        "08:00",
        "08:15",
        "10:00",
        "10:10",
        "19:15",
        "19:30",
        "19:45",
    ],
)
def test_horario_apertura_cierre_y_paso(cliente, hora, minuto, codigo, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == codigo
    if detalle is not None:
        assert r.json() == {"detail": detalle}


def test_fin_de_semana_devuelve_422(cliente):
    d = dia_laborable(dias_vista=14, hora=10, minuto=0)
    sabado = d + timedelta(days=5 - d.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_1930_termina_a_las_2015_y_se_acepta(cliente):
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
