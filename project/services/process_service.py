from database.repository import buscar_ordens, buscar_ordens_enviadas
from automation.sap_bot import preencher_sap
from automation.sap_return import SapReturn
from services.excel_service import gerar_excel
from services.status_service import StatusService
from utils.logger import logger


def envio_processos():

    logger.info("Iniciando job de ENVIO...")

    dados = buscar_ordens()

    if not dados:
        logger.info("Nenhuma OV pendente para envio.")
        return

    logger.info(f"{len(dados)} OVs pendentes encontradas.")

    status_service = StatusService()

    preencher_sap(dados)

    # ATUALIZA STATUS PARA 'ENVIADO' NO BANCO
    for item in dados:
        try:
            status_service.atualizar_status_enviado(item["id"])
        except Exception as e:
            logger.error(f"Erro ao atualizar status OV {item['ovnota']}: {e}")

    gerar_excel(dados)

    logger.info("Job de ENVIO concluído.")


def retorno_processos():

    logger.info("Iniciando job de RETORNO...")

    dados = buscar_ordens_enviadas()

    if not dados:
        logger.info("Nenhuma OV enviada aguardando retorno.")
        return

    logger.info(f"{len(dados)} OVs enviadas para consultar retorno.")

    status_service = StatusService()

    sap_return = SapReturn()

    resultados = sap_return.processar_retornos(dados)

    # ATUALIZA STATUS E ARQUIVO DE RETORNO NO BANCO
    for resultado in resultados:
        try:
            status_service.atualizar_status_processado(
                resultado["id"],
                resultado["status"],
                resultado["arquivo"]
            )
        except Exception as e:
            logger.error(
                f"Erro ao atualizar retorno OV "
                f"{resultado['ovnota']}: {e}"
            )

    logger.info("Job de RETORNO concluído.")