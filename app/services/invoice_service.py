import re

import pymupdf


_PATRON_CAE = re.compile(
    r"(?<!\w)C\.?\s*A\.?\s*E\.?(?!\w)"
    r"\s*(?:(?:N(?:RO|[ÚU]MERO|UM)?\.?\s*[°ºo]?|[°º#])\s*)?"
    r"[:\-]?\s*([0-9]{14})(?![0-9])",
    re.IGNORECASE,
)


def extraer_cae(contenido_pdf: bytes) -> str | None:
    """Extrae un CAE de 14 dígitos asociado a su etiqueta en el PDF.

    Comprueba su presencia, no su autenticidad ante ARCA.
    """
    with pymupdf.open(stream=contenido_pdf, filetype="pdf") as pdf:
        for pagina in pdf:
            coincidencia = _PATRON_CAE.search(pagina.get_text())
            if coincidencia:
                return coincidencia.group(1)
    return None
