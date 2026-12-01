import logging
from pathlib import Path

from agents import Runner

from ai_agents.document_agent import agent
from repositories.document_repository import factura_registrada
from services.file_service import esperar_archivo, obtener_identificador

logger = logging.getLogger("processor")


def procesar_documento(archivo: Path):

    nro_factura = obtener_identificador(archivo.name)

    if factura_registrada(nro_factura):
        logger.info(f"Factura ya registrada. Procesamiento omitido: {archivo.name}")
        return

    if not esperar_archivo(archivo):
        raise RuntimeError("El archivo no está disponible")

    logger.info(f"Procesando: {archivo.name}")

    resultado = Runner.run_sync(
        agent,
        f"Lee y analiza el documento {archivo.name}",
        max_turns=10
    )

    documento = resultado.final_output

    logger.info("Resultado:\n%s", documento.model_dump_json(indent=4))
