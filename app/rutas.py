import sys
from pathlib import Path

# Carpeta base de la aplicación:
#  - como .exe (PyInstaller): la carpeta donde está el ejecutable
#  - como script: la raíz del repositorio
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

ENV_FILE = BASE_DIR / ".env"
LOG_DIR = BASE_DIR / "logs"
