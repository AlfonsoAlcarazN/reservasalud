"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)

    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_error_y_no_envia_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == []


def test_cancelar_cita_inexistente_lanza_404_de_dominio(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(999)


def test_cancelar_cita_pasada_lanza_operacion_no_permitida(repo, espia):
    cita = ReservarCita(repo, espia, RelojFijo(AHORA))(
        "Paciente Uno", "600111222", "dermatologia", LUNES_10
    )
    espia.enviados.clear()
    reloj_despues = RelojFijo(datetime(2026, 12, 1, 10, 0))

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        CancelarCita(repo, espia, reloj_despues)(cita.id)

    assert espia.enviados == []


@pytest.mark.parametrize(
    ("antelacion", "permitida"),
    [
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),  # la regla usa < 24h, por lo que exactamente 24h se permite
        (timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h_01m", "24h_00m", "23h_59m"],
)
def test_regla_24_horas_valores_limite(repo, espia, antelacion, permitida):
    cita = ReservarCita(repo, espia, RelojFijo(AHORA))(
        "Paciente Uno", "600111222", "dermatologia", LUNES_10
    )
    espia.enviados.clear()
    reloj_cancelar = RelojFijo(cita.inicio - antelacion)
    cancelar = CancelarCita(repo, espia, reloj_cancelar)

    if permitida:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
        assert len(espia.enviados) == 1
        assert espia.enviados[0][1] == "Cita cancelada"
    else:
        with pytest.raises(OperacionNoPermitida, match="24 horas"):
            cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "activa"
        assert espia.enviados == []


def test_consultar_historial_normaliza_espacios_y_ordena(reservar, repo):
    reservar("Paciente Uno", "600111222", "dermatologia", "2026-11-30T12:00:00")
    reservar("Paciente Uno", "600111222", "dermatologia", "2026-11-30T10:00:00")

    citas = ConsultarHistorial(repo)("600 111 222")

    assert [c.inicio.hour for c in citas] == [10, 12]
