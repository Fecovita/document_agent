from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine

# La tabla pertenece al esquema FECO; la aplicación se conecta con otro usuario.
# Columnas: ID (identity), NROFAC (PK), FECENV (NOT NULL), DETINAT, ARCHIVO, ESTADO.
TABLA = "FECO.FACTUENVIADA"


def factura_registrada(nro_factura: str) -> bool:
    sql = text(f"""
        SELECT 1
        FROM {TABLA}
        WHERE NROFAC = :nro_factura
    """)

    with engine.connect() as conn:
        resultado = conn.execute(
            sql,
            {"nro_factura": nro_factura}
        ).first()

        return resultado is not None


def reservar_factura(
    nro_factura: str,
    destinatario: str,
    archivo: str
) -> bool:
    # FECENV es NOT NULL: se graba la fecha de la reserva y se
    # actualiza con la fecha real cuando el correo se envía.
    sql = text(f"""
        INSERT INTO {TABLA} (
            NROFAC,
            FECENV,
            DETINAT,
            ARCHIVO,
            ESTADO
        )
        VALUES (
            :nro_factura,
            SYSDATE,
            :destinatario,
            :archivo,
            'ENVIANDO'
        )
    """)

    try:
        with engine.begin() as conn:
            conn.execute(sql, {
                "nro_factura": nro_factura,
                "destinatario": destinatario,
                "archivo": archivo
            })

        return True

    except IntegrityError as error:
        if "ORA-00001" in str(error.orig):
            return False

        raise


def registrar_envio(nro_factura: str) -> None:
    sql = text(f"""
        UPDATE {TABLA}
        SET ESTADO = 'ENVIADO',
            FECENV = SYSDATE
        WHERE NROFAC = :nro_factura
          AND ESTADO = 'ENVIANDO'
    """)

    with engine.begin() as conn:
        conn.execute(sql, {
            "nro_factura": nro_factura
        })


def registrar_error(nro_factura: str) -> None:
    sql = text(f"""
        UPDATE {TABLA}
        SET ESTADO = 'ERROR'
        WHERE NROFAC = :nro_factura
          AND ESTADO = 'ENVIANDO'
    """)

    with engine.begin() as conn:
        conn.execute(sql, {
            "nro_factura": nro_factura
        })
