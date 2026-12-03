from agents import function_tool

from tools.errores import error_herramienta

from config import (
    PDF_INPUT_DIR,
    EMAIL_TEST_TO,
    EMAIL_TEST_MODE
)

from services.email_service import enviar_email
from services.file_service import obtener_identificador

from repositories.customer_repository import obtener_cliente
from repositories.document_repository import (
    reservar_factura,
    registrar_envio,
    registrar_error
)


@function_tool(failure_error_function=error_herramienta)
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

    nro_factura = obtener_identificador(archivo.name)

    # El destinatario real sale siempre de JD Edwards, nunca del modelo
    cliente = obtener_cliente(an8)

    if cliente is None:
        raise ValueError(f"Cliente AN8 {an8} no encontrado. Envío bloqueado.")

    if not cliente["emails"]:
        raise ValueError(
            f"El cliente AN8 {an8} no tiene email registrado. Envío bloqueado."
        )

    destinatario_real = ", ".join(sorted(cliente["emails"]))

    # Se registra la dirección a la que efectivamente se envía
    destino_envio = EMAIL_TEST_TO if EMAIL_TEST_MODE else destinatario_real

    if not reservar_factura(
        nro_factura,
        destino_envio,
        archivo.name
    ):
        return "Factura ya registrada. Envío omitido."

    try:
        enviar_email(
            destinatario=destinatario_real,
            asunto=asunto,
            cuerpo=cuerpo,
            archivo=archivo
        )

    except Exception as error:
        registrar_error(nro_factura, f"{type(error).__name__}: {error}")
        raise

    registrar_envio(nro_factura)

    return "Correo aceptado por SMTP"
