import logging
from agents import function_tool

from tools.errores import error_herramienta
from repositories.customer_repository import obtener_cliente

logger = logging.getLogger("customer_tool")


@function_tool(failure_error_function=error_herramienta)
def buscar_cliente(an8: int) -> dict:
    """Busca un cliente en JD Edwards mediante su código AN8."""
    logger.info(f"Buscando cliente: {an8}")
    cliente = obtener_cliente(an8)

    if cliente is None:
        return {
            "encontrado": False
        }

    return {
        "encontrado": True,
        "cliente": cliente
    }
