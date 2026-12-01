import logging

from logging_config import setup_logging

# Configurar el log antes de importar config, así los errores de
# configuración (.env incompleto, carpeta inválida) también quedan registrados
setup_logging()

logger = logging.getLogger("main")

from queue import Empty  # noqa: E402

from watchdog.observers import Observer  # noqa: E402

from config import PDF_INPUT_DIR, EMAIL_TEST_MODE, EMAIL_TEST_TO  # noqa: E402

from services.watcher_service import (  # noqa: E402
    PDFHandler,
    cola_documentos
)

from services.processor_service import procesar_documento  # noqa: E402


def main():

    observer = Observer()

    observer.schedule(
        PDFHandler(),
        path=str(PDF_INPUT_DIR),
        recursive=False
    )

    observer.start()

    logger.info(f"Monitoreando: {PDF_INPUT_DIR}")

    if EMAIL_TEST_MODE:
        logger.info(f"Modo PRUEBA: todos los correos se envían a {EMAIL_TEST_TO}")
    else:
        logger.warning("Modo PRODUCCIÓN: los correos se envían a los clientes")

    try:
        while True:

            try:
                archivo = cola_documentos.get(timeout=1)

            except Empty:
                continue

            try:
                procesar_documento(archivo)

            except Exception:
                logger.exception(f"Error procesando PDF: {archivo.name}")

            finally:
                cola_documentos.task_done()

    except KeyboardInterrupt:
        logger.info("Deteniendo servicio...")

    finally:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    main()
