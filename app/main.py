from queue import Empty

from watchdog.observers import Observer

from config import PDF_INPUT_DIR

from services.watcher_service import (
    PDFHandler,
    cola_documentos
)

from services.processor_service import procesar_documento


def main():

    observer = Observer()

    observer.schedule(
        PDFHandler(),
        path=str(PDF_INPUT_DIR),
        recursive=False
    )

    observer.start()

    print(f"Monitoreando: {PDF_INPUT_DIR}")

    try:
        while True:

            try:
                archivo = cola_documentos.get(timeout=1)

            except Empty:
                continue

            try:
                procesar_documento(archivo)

            except Exception as error:
                print(f"Error procesando PDF: {error}")

            finally:
                cola_documentos.task_done()

    except KeyboardInterrupt:
        print("Deteniendo servicio...")

    finally:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    main()