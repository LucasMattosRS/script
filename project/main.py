from scheduler.jobs import iniciar_scheduler

from config.settings import Settings

from utils.logger import logger
from utils.helpers import limpar_temp


def iniciar_aplicacao():

    try:

        # ==========================================
        # VALIDAR CONFIG OBRIGATORIA (.env)
        # ==========================================

        Settings.validar()

        logger.info(
            "Configuracao validada"
        )

        # ==========================================
        # CRIAR PASTAS
        # ==========================================

        Settings.create_dirs()

        logger.info(
            "Pastas do projeto verificadas"
        )

        # ==========================================
        # LIMPAR TEMP
        # ==========================================

        limpar_temp()

        logger.info(
            "Pasta TEMP limpa"
        )

        # ==========================================
        # INICIAR SCHEDULER
        # ==========================================

        logger.info(
            "Iniciando scheduler RPA SAP"
        )

        iniciar_scheduler()

    except Exception as e:

        logger.error(
            f"Erro inicializacao aplicacao: {e}"
        )

        raise e


if __name__ == "__main__":

    logger.info(
        "====================================="
    )

    logger.info(
        "INICIANDO GOCCM RPA SAP"
    )

    logger.info(
        "====================================="
    )

    iniciar_aplicacao()
