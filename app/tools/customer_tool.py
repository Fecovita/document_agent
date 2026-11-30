from agents import function_tool
from repositories.customer_repository import obtener_cliente


@function_tool
def buscar_cliente(an8: int) -> dict:
    """Busca un cliente en JD Edwards mediante su código AN8."""
    print(f"Buscando cliente: {an8}")
    cliente = obtener_cliente(an8)

    if cliente is None:
        return {
            "encontrado": False
        }

    return {
        "encontrado": True,
        "cliente": cliente
    }
