from database.connection import Database
from database import queries

from utils.logger import logger


class StatusService:

    def __init__(self):

        self.db = Database()

    # ==========================================
    # ATUALIZAR STATUS ENVIADO
    # ==========================================

    def atualizar_status_enviado(self, obra_id):

        try:

            self.db.execute(
                queries.ATUALIZAR_STATUS_ENVIADO,
                (obra_id,)
            )

            logger.info(f"Status ENVIADO atualizado para obra {obra_id}")

        except Exception as e:

            logger.error(f"Erro atualizar status ENVIADO obra {obra_id}: {e}")

            raise e

    # ==========================================
    # ATUALIZAR STATUS PROCESSADO
    # ==========================================

    def atualizar_status_processado(self, obra_id, status, arquivo):

        try:

            self.db.execute(
                queries.ATUALIZAR_STATUS_PROCESSADO,
                (status, arquivo, obra_id)
            )

            logger.info(f"Status {status} atualizado para obra {obra_id}")

        except Exception as e:

            logger.error(f"Erro atualizar status PROCESSADO obra {obra_id}: {e}")

            raise e