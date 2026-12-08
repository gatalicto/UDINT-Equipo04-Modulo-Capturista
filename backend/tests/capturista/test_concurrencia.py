"""Concurrencia entre escrituras de evidencia y cambios del caso (solo PostgreSQL).

verificar_escritura toma un bloqueo compartido (FOR SHARE) sobre el caso y la
asignación. Estas pruebas abren dos conexiones reales para comprobar que:

* mientras se escribe evidencia, otro módulo no puede cerrar el caso ni
  revocar la asignación (su UPDATE espera);
* si otro módulo ya está cambiando el caso, la escritura espera y no lee un
  estatus viejo.

Se ejecutan con EQ04_TEST_POSTGRES_URL (ver conftest.py).
"""

import pytest
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.services.evidencias_seguridad import UsuarioActual, verificar_escritura

ID_CASO = 9001
ID_USUARIO = 9101
CAPTURISTA = UsuarioActual(id_usuario=ID_USUARIO, rol="CAPTURISTA")


@pytest.fixture()
def motor(motor_postgres):
    if motor_postgres is None:
        pytest.skip("Requiere EQ04_TEST_POSTGRES_URL (PostgreSQL aislado)")
    with motor_postgres.begin() as con:
        con.execute(
            text("""
                INSERT INTO usuarios (id_usuario, usuario, nombre, correo,
                                      password_hash, id_rol, activo)
                SELECT :u, 'concurrencia_eq04', 'Capturista Concurrencia',
                       'concurrencia_eq04@ejemplo.invalid', 'SIN_ACCESO', id_rol, TRUE
                FROM roles WHERE nombre = 'CAPTURISTA'
                ON CONFLICT (id_usuario) DO NOTHING
                """),
            {"u": ID_USUARIO},
        )
        con.execute(
            text("DELETE FROM asignaciones_caso WHERE id_caso = :c"), {"c": ID_CASO}
        )
        con.execute(
            text("""
                INSERT INTO casos (id_caso, numero_caso, titulo, descripcion,
                                   categoria_delito, prioridad, estatus,
                                   id_usuario_creador)
                VALUES (:c, 'UDINT-2026-9001', 'Caso de concurrencia',
                        'Caso ficticio', 'Fraude Informático', 'ALTA', 'ABIERTO', :u)
                ON CONFLICT (id_caso) DO UPDATE SET estatus = 'ABIERTO'
                """),
            {"c": ID_CASO, "u": ID_USUARIO},
        )
        con.execute(
            text("""
                INSERT INTO asignaciones_caso (id_caso, id_usuario, rol_en_caso,
                                               id_usuario_asigno, activo)
                VALUES (:c, :u, 'CAPTURISTA', :u, TRUE)
                """),
            {"c": ID_CASO, "u": ID_USUARIO},
        )
    yield motor_postgres
    # Limpieza: estas filas sí se confirmaron (las pruebas usan dos conexiones)
    with motor_postgres.begin() as con:
        for tabla in (
            "asignaciones_caso",
            "historial_estatus_caso",
            "bitacora_auditoria",
        ):
            con.execute(text(f"DELETE FROM {tabla} WHERE id_caso = :c"), {"c": ID_CASO})
        con.execute(text("DELETE FROM casos WHERE id_caso = :c"), {"c": ID_CASO})
        con.execute(
            text("DELETE FROM usuarios WHERE id_usuario = :u"), {"u": ID_USUARIO}
        )


def _otro_modulo(motor, sql):
    """Ejecuta un UPDATE desde otra conexión, con espera máxima de 0.5 s."""
    with motor.connect() as con:
        con.execute(text("SET lock_timeout = '500ms'"))
        con.execute(text(sql), {"c": ID_CASO, "u": ID_USUARIO})
        con.commit()


def test_no_se_cierra_el_caso_mientras_se_escribe(motor):
    with Session(motor) as escritura:
        verificar_escritura(escritura, CAPTURISTA, ID_CASO)  # transacción abierta
        with pytest.raises(OperationalError, match="lock"):
            _otro_modulo(
                motor, "UPDATE casos SET estatus = 'CERRADO' WHERE id_caso = :c"
            )
        escritura.commit()  # termina la escritura y libera el bloqueo

    _otro_modulo(motor, "UPDATE casos SET estatus = 'CERRADO' WHERE id_caso = :c")
    with Session(motor) as escritura, pytest.raises(HTTPException) as error:
        verificar_escritura(escritura, CAPTURISTA, ID_CASO)
    assert error.value.status_code == 409


def test_no_se_revoca_la_asignacion_mientras_se_escribe(motor):
    revocar = (
        "UPDATE asignaciones_caso SET activo = FALSE "
        "WHERE id_caso = :c AND id_usuario = :u"
    )
    with Session(motor) as escritura:
        verificar_escritura(escritura, CAPTURISTA, ID_CASO)
        with pytest.raises(OperationalError, match="lock"):
            _otro_modulo(motor, revocar)
        escritura.rollback()

    _otro_modulo(motor, revocar)
    with Session(motor) as escritura, pytest.raises(HTTPException) as error:
        verificar_escritura(escritura, CAPTURISTA, ID_CASO)
    assert error.value.status_code == 403


def test_la_escritura_espera_si_otro_modulo_esta_cambiando_el_caso(motor):
    with motor.connect() as otro:
        otro.execute(
            text("UPDATE casos SET estatus = 'EN PAUSA' WHERE id_caso = :c"),
            {"c": ID_CASO},
        )  # sin commit todavía
        with Session(motor) as escritura:
            escritura.execute(text("SET lock_timeout = '500ms'"))
            with pytest.raises(OperationalError, match="lock"):
                verificar_escritura(escritura, CAPTURISTA, ID_CASO)
        otro.commit()

    with Session(motor) as escritura, pytest.raises(HTTPException) as error:
        verificar_escritura(escritura, CAPTURISTA, ID_CASO)
    assert error.value.status_code == 409  # ya ve el estatus nuevo
