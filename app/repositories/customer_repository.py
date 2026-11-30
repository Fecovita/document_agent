from sqlalchemy import text
from database import engine

def obtener_cliente(an8: int) -> dict | None:
    sql = text("""
        SELECT ABAN8 AS AN8,
               TRIM(ABALPH) AS RAZON_SOCIAL,
               TRIM(EAEMAL) AS EMAIL
        FROM PRODDTA.F0101
        LEFT JOIN PRODDTA.F01151
            ON EAAN8 = ABAN8
            AND TRIM(EAETP) = 'E'
        WHERE ABAN8 = :an8
    """)

    with engine.connect() as conexion:
        resultado = conexion.execute(
            sql,
            {"an8": an8}
        ).mappings().all()

    # Puede haber varias filas por cliente (una por email).
    filas = resultado

    if not filas:
        return None

    return {
            "an8": int(filas[0]["an8"]),
            "razon_social": filas[0]["razon_social"],
            "emails": list({
                fila["email"]
                for fila in filas
                if fila["email"]
            })
        }