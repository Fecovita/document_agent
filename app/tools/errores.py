import logging

from agents import RunContextWrapper

logger = logging.getLogger("tools")


def error_herramienta(ctx: RunContextWrapper, error: Exception) -> str:
    """Registra en el log el error de una herramienta y se lo informa al modelo.

    Por defecto openai-agents oculta la excepción: al modelo le devuelve un
    texto genérico y el detalle solo se registra a nivel DEBUG.
    """
    nombre = getattr(ctx, "tool_name", "desconocida")
    logger.error("Falló la herramienta %s: %s", nombre, error, exc_info=error)

    return f"Error en la herramienta {nombre}: {type(error).__name__}: {error}"
