"""Pruebas de caracterización de cancelación, historial y especialidades (Paso E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=7, hora=10)
    creada = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()
    buzon_sms.limpiar()

    r = cliente.delete(f"/citas/{creada['id']}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita cancelada"
    assert f"Ref. {creada['id']}" in sms[0]["texto"]


def test_cancelar_dos_veces_devuelve_409(cliente):
    creada = cliente.post("/citas", json=solicitud()).json()
    cliente.delete(f"/citas/{creada['id']}")

    r2 = cliente.delete(f"/citas/{creada['id']}")

    assert r2.status_code == 409
    assert r2.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/9999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cancelar_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=10).isoformat()
    c1 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio)).json()
    cliente.delete(f"/citas/{c1['id']}")

    c2 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert c2.status_code == 201
    assert c2.json()["profesional"] == c1["profesional"]


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    t1 = dia_laborable(dias_vista=7, hora=10).isoformat()
    t2 = dia_laborable(dias_vista=7, hora=12).isoformat()
    c_tarde = cliente.post("/citas", json=solicitud(telefono="600222333", inicio=t2)).json()
    c_pronto = cliente.post("/citas", json=solicitud(telefono="600222333", inicio=t1)).json()
    cliente.delete(f"/citas/{c_tarde['id']}")

    r = cliente.get("/pacientes/600222333/citas")

    assert r.status_code == 200
    datos = r.json()
    assert [c["id"] for c in datos] == [c_pronto["id"], c_tarde["id"]]
    assert [c["estado"] for c in datos] == ["activa", "cancelada"]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/699999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_las_tres_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
