import smtplib
from email.message import EmailMessage
from pathlib import Path

from config import SMTP_HOST, SMTP_FROM, EMAIL_TEST_MODE, EMAIL_TEST_TO
from services.invoice_service import extraer_cae


def enviar_email(
    destinatario: str,
    asunto: str,
    cuerpo: str,
    archivo: Path
) -> str:
    """Envía el correo y devuelve la dirección a la que realmente se envió."""

    contenido_pdf = archivo.read_bytes()
    try:
        cae = extraer_cae(contenido_pdf)
    except Exception as error:
        raise ValueError(
            "Envío bloqueado: no se pudo leer el PDF para verificar el CAE"
        ) from error
    if cae is None:
        raise ValueError(
            "Envío bloqueado: la factura no contiene un CAE legible de 14 dígitos"
        )

    # En modo de prueba el correo siempre va a EMAIL_TEST_TO.
    # El destinatario real se agrega al asunto para poder revisarlo.
    if EMAIL_TEST_MODE:
        asunto = f"[PRUEBA - destinatario real: {destinatario}] {asunto}"
        destinatario = EMAIL_TEST_TO

    msg = EmailMessage()

    msg["From"] = SMTP_FROM
    msg["To"] = destinatario
    msg["Subject"] = asunto

    msg.set_content(cuerpo)

    msg.add_attachment(
        contenido_pdf,
        maintype="application",
        subtype="pdf",
        filename=archivo.name
    )

    with smtplib.SMTP(SMTP_HOST, timeout=30) as s:
        s.send_message(msg)

    return destinatario
