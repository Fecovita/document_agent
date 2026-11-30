from agents import function_tool

from config import (
    PDF_INPUT_DIR,
    EMAIL_TEST_TO,
    EMAIL_TEST_MODE
)

from services.email_service import enviar_email
from services.file_service import obtener_identificador

from repositories.document_repository import (
    reservar_factura,
    registrar_envio,
    registrar_error
)


@function_tool
def enviar_correo(
    an8: int,
    ruta: str,
    asunto: str,
    cuerpo: str
) -> str:
    """Envía una factura evitando envíos duplicados."""

    archivo = (PDF_INPUT_DIR / ruta).resolve()

    if not archivo.is_relative_to(PDF_INPUT_DIR):
        raise PermissionError("Acceso no autorizado")

    if archivo.suffix.lower() != ".pdf":
        raise ValueError("Solo se permiten PDF")

    if not archivo.is_file():
        raise FileNotFoundError("Archivo no encontrado")

    if not EMAIL_TEST_MODE:
        raise PermissionError("Producción no habilitada")

    nro_factura = obtener_identificador(archivo.name)

    destinatario = EMAIL_TEST_TO

    if not reservar_factura(
        nro_factura,
        destinatario,
        archivo.name
    ):
        return "Factura ya registrada. Envío omitido."

    try:
        enviar_email(
            destinatario=destinatario,
            asunto=asunto,
            cuerpo=cuerpo,
            archivo=archivo
        )

    except Exception:
        registrar_error(nro_factura)
        raise

    registrar_envio(nro_factura)

    return "Correo aceptado por SMTP"
