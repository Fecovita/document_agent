import time
import re
from pathlib import Path


def esperar_archivo(archivo: Path) -> bool:

    tamano_anterior = -1

    for _ in range(30):

        if not archivo.is_file():
            return False

        tamano_actual = archivo.stat().st_size

        if tamano_actual > 0 and tamano_actual == tamano_anterior:
            return True

        tamano_anterior = tamano_actual

        time.sleep(2)

    return False

def obtener_identificador(nombre: str) -> str:
    """Devuelve el número de factura a partir del nombre del archivo.

    Acepta uno o más guiones bajos después de la "A" y cualquier sufijo
    tras el último número (" (2)", " - copia", " - copia (2)", ...).
    Las copias de una misma factura producen el mismo identificador,
    por lo que no se envían dos veces.
    """

    patron = (
        r"^A_+Clie_(\d+)_(\d+)_(\d+)"
        r"(?:\D.*)?\.pdf$"
    )

    resultado = re.fullmatch(
        patron,
        nombre,
        re.IGNORECASE
    )

    if resultado is None:
        raise ValueError("Nombre de factura inválido")

    return "_".join(resultado.groups())