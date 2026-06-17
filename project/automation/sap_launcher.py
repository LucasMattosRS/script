import subprocess
import time

from config.settings import Settings

from utils.logger import logger


class SapLauncher:

    @staticmethod
    def abrir_sap():

        try:

            subprocess.Popen(
                Settings.SAP_EXE_PATH
            )

            logger.info(
                "SAP GUI iniciado"
            )

            time.sleep(5)

        except Exception as e:

            logger.error(
                f"Erro abrir SAP: {e}"
            )

            raise e