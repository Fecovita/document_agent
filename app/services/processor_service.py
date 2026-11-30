from pathlib import Path

from agents import Runner

from ai_agents.document_agent import agent
from repositories.document_repository import factura_registrada
from services.file_service import esperar_archivo, obtener_identificador


def procesar_documento(archivo: Path):

    nro_factura = obtener_identificador(archivo.name)

    if factura_registrada(nro_factura):
        print(f"Factura ya registrada. Procesamiento omitido: {archivo.name}")
        return

    if not esperar_archivo(archivo):
        raise RuntimeError("El archivo no está disponible")

    print(f"Procesando: {archivo.name}")

    resultado = Runner.run_sync(
        agent,
        f"Lee y analiza el documento {archivo.name}",
        max_turns=10
    )

    documento = resultado.final_output

    print(documento.model_dump_json(indent=4))
