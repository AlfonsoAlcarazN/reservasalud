"""Pruebas de caracterización del flujo de reserva (Paso E.2)."""

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=11).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.json()["profesional"] == "Dra. Elena Vidal"


def test_todos_ocupados_devuelve_409(cliente):
    inicio = dia_laborable(hora=12).isoformat()
    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    r3 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r3.status_code == 409
    assert r3.json() == {"detail": "No hay profesionales libres"}


def test_telefono_con_espacios_se_normaliza_en_sms(cliente, buzon_sms):
    r = cliente.post("/citas", json=solicitud(telefono="+34 600 111 222"))

    assert r.status_code == 201
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"


def test_texto_exacto_sms_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=10, minuto=15)

    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="dermatologia", inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    ref = r.json()["id"]
    esperado = (
        f"ReservaSalud: cita de dermatologia el {inicio:%d/%m/%Y} a las {inicio:%H:%M}"
        f" con Dr. Pablo Santos. Ref. {ref}"
    )
    assert buzon_sms.mensajes()[0]["texto"] == esperado


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "12345"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "no-es-fecha"}, "Fecha no válida"),
        ({"inicio": "2020-01-01T10:00:00"}, "No se puede reservar en el pasado"),
    ],
    ids=[
        "especialidad_desconocida",
        "paciente_vacio",
        "telefono_corto",
        "telefono_con_guiones",
        "fecha_ilegible",
        "fecha_pasada",
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_cardiologia_1000_y_1015_se_asignan_a_la_misma_profesional(cliente):
    # Comportamiento heredado actual: la consulta SQL solo comprueba igualdad exacta
    # de inicio (inicio = :i) y no solapamiento de intervalos, por lo que la cita de
    # las 10:15 se asigna a la misma doctora aunque su cita de 45 min acabe a las 10:45.
    inicio_1000 = dia_laborable(hora=10, minuto=0).isoformat()
    inicio_1015 = dia_laborable(hora=10, minuto=15).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio_1000))
    r2 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio_1015))

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dra. Lucía Ferrer"
