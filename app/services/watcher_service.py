import logging
from pathlib import Path
from queue import Queue

from watchdog.events import FileSystemEventHandler

logger = logging.getLogger("watcher")


cola_documentos = Queue()


class PDFHandler(FileSystemEventHandler):

    def on_created(self, event):

        if event.is_directory:
            return

        archivo = Path(event.src_path)

        if archivo.suffix.lower() != ".pdf":
            return

        logger.info(f"Nuevo PDF detectado: {archivo.name}")

        cola_documentos.put(archivo)