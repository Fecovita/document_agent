import os
from pathlib import Path
from dotenv import load_dotenv

from rutas import ENV_FILE

load_dotenv(ENV_FILE)

PDF_INPUT_DIR = Path(os.environ["PDF_INPUT_DIR"]).resolve()

if not PDF_INPUT_DIR.is_dir():
    raise NotADirectoryError(
        f"Carpeta de entrada inválida: {PDF_INPUT_DIR}"
    )

ORACLE_USER = os.environ["ORACLE_USER"]
ORACLE_PASSWORD = os.environ["ORACLE_PASSWORD"]
ORACLE_HOST = os.environ["ORACLE_HOST"]
ORACLE_PORT = int(os.environ["ORACLE_PORT"])
ORACLE_SERVICE_NAME = os.environ["ORACLE_SERVICE_NAME"]

SMTP_HOST = os.environ["SMTP_HOST"]
SMTP_FROM = os.environ["SMTP_FROM"]

EMAIL_TEST_MODE = (
    os.getenv("EMAIL_TEST_MODE", "true").lower() == "true"
)

# Solo es obligatorio en modo prueba
EMAIL_TEST_TO = os.getenv("EMAIL_TEST_TO", "").strip()

if EMAIL_TEST_MODE and not EMAIL_TEST_TO:
    raise ValueError("EMAIL_TEST_MODE=true requiere definir EMAIL_TEST_TO")