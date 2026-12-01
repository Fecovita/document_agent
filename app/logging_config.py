import logging
import sys
from logging.handlers import TimedRotatingFileHandler

from rutas import LOG_DIR

LOG_FILE = LOG_DIR / "document_agent.log"


class _StreamToLogger:
    """Redirige stdout/stderr (prints de librerías, tracebacks) al log."""

    def __init__(self, logger: logging.Logger, level: int):
        self.logger = logger
        self.level = level
        self._buffer = ""

    def write(self, message: str):
        self._buffer += message
        while "\n" in self._buffer:
            linea, self._buffer = self._buffer.split("\n", 1)
            if linea.strip():
                self.logger.log(self.level, linea.rstrip())

    def flush(self):
        if self._buffer.strip():
            self.logger.log(self.level, self._buffer.rstrip())
        self._buffer = ""

    def isatty(self):
        return False


def setup_logging(level: int = logging.INFO):
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    file_handler = TimedRotatingFileHandler(
        LOG_FILE,
        when="midnight",
        backupCount=30,
        encoding="utf-8",
    )
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers.clear()
    root.addHandler(file_handler)

    # Si hay una consola (ejecución manual con python.exe) también se muestra ahí
    if sys.stdout is not None and sys.stdout.isatty():
        root.addHandler(logging.StreamHandler(sys.stdout))

    # Silenciar librerías muy verbosas
    for nombre in ("httpx", "httpcore", "openai", "watchdog"):
        logging.getLogger(nombre).setLevel(logging.WARNING)

    # Con pythonw.exe stdout/stderr son None: cualquier print se perdería
    sys.stdout = _StreamToLogger(logging.getLogger("stdout"), logging.INFO)
    sys.stderr = _StreamToLogger(logging.getLogger("stderr"), logging.ERROR)

    # Excepciones no capturadas también al log
    def _excepthook(exc_type, exc_value, exc_tb):
        logging.getLogger("main").critical(
            "Excepción no capturada", exc_info=(exc_type, exc_value, exc_tb)
        )

    sys.excepthook = _excepthook
