from pydantic import BaseModel, Field

class Documento(BaseModel):
    an8: int | None = Field(
        description="Código de cliente JDE ubicado antes "
                    "del guion en el campo Razón Social")
    tipo_documento: str
    numero_documento: str | None
    cae: str | None = Field(
        default=None,
        description="CAE de 14 dígitos leído del PDF; null si falta o no es legible",
    )
    fecha_emision: str | None
    emisor: str | None
    destinatario: str | None
    cuit_destinatario: str | None
    importe: float | None
    resumen: str
    requiere_revision: bool
