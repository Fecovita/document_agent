from pathlib import Path
import pymupdf
from agents import function_tool

from tools.errores import error_herramienta
from config import PDF_INPUT_DIR



@function_tool(failure_error_function=error_herramienta)
def leer_pdf(ruta: str) -> str:
    """Lee y devuelve el contenido de un archivo PDF de la carpeta de entrada.

    Args:
        ruta: Nombre del archivo PDF (por ejemplo, "factura.pdf").
    """
    # Solo se usa el nombre del archivo y se busca dentro de PDF_INPUT_DIR,
    # así el modelo no puede leer archivos fuera de la carpeta de entrada.
    archivo = (PDF_INPUT_DIR / Path(ruta).name).resolve()

    if archivo.parent != PDF_INPUT_DIR or archivo.suffix.lower() != ".pdf":
        raise ValueError(f"Ruta no permitida: {ruta}")
    if not archivo.is_file():
        raise FileNotFoundError(f"No existe el archivo: {archivo}")

    with pymupdf.open(archivo) as pdf:
        texto = "\n".join(
            pagina.get_text()
            for pagina in pdf
        )
        return texto
    
