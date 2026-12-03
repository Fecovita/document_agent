from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine

# La tabla pertenece al esquema FECO; la aplicación se conecta con otro usuario.
# Columnas: ID (identity), NROFAC (PK), FECENV (NOT NULL), DETINAT, ARCHIVO, ESTADO,
# DETERROR (VARCHAR2(4000), detalle del error cuando ESTADO = 'ERROR').
# CK_FACTUENVIADA_ESTADO: ESTADO IN ('ENVIANDO', 'ENVIADO', 'ERROR').
TABLA = "FECO.FACTUENVIADA"


def factura_registrada(nro_factura: str) -> bool:
    """Indica si la factura ya fue enviada (o se está enviando).

    Las facturas en ESTADO = 'ERROR' no cuentan como registradas,
    así se reintentan cuando el PDF vuelve a llegar a la carpeta.
    """
    sql = text(f"""
        SELECT 1
        FROM {TABLA}
        WHERE NROFAC = :nro_factura
          AND ESTADO IN ('ENVIADO', 'ENVIANDO')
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
    parametros = {
        "nro_factura": nro_factura,
        "destinatario": destinatario,
        "archivo": archivo
    }

    # Reintento: una factura que quedó en ERROR se vuelve a reservar.
    # La condición sobre ESTADO hace que solo un proceso la tome.
    sql_reintento = text(f"""
        UPDATE {TABLA}
        SET ESTADO = 'ENVIANDO',
            FECENV = SYSDATE,
            DETINAT = :destinatario,
            ARCHIVO = :archivo,
            DETERROR = NULL
        WHERE NROFAC = :nro_factura
          AND ESTADO = 'ERROR'
    """)

    with engine.begin() as conn:
        if conn.execute(sql_reintento, parametros).rowcount == 1:
            return True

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
            conn.execute(sql, parametros)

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


def _recortar_bytes(texto: str, max_bytes: int = 4000) -> str:
    # DETERROR es VARCHAR2(4000) en bytes: se recorta sin partir caracteres.
    return texto.encode("utf-8")[:max_bytes].decode("utf-8", errors="ignore")


def registrar_error(nro_factura: str, detalle: str) -> None:
    sql = text(f"""
        UPDATE {TABLA}
        SET ESTADO = 'ERROR',
            DETERROR = :detalle
        WHERE NROFAC = :nro_factura
          AND ESTADO = 'ENVIANDO'
    """)

    with engine.begin() as conn:
        conn.execute(sql, {
            "nro_factura": nro_factura,
            "detalle": _recortar_bytes(detalle)
        })
