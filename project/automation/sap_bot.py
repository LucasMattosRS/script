import pyautogui
import time

from automation.sap_login import SapLogin
from utils.helpers import dividir_lotes
from utils.logger import logger

TAMANHO_LOTE = 50
RETRY_TENTATIVAS = 3
RETRY_ESPERA = 5


def preencher_sap(ordens):

    if not ordens:
        logger.info("Nenhuma OV para processar no envio.")
        return

    lotes = list(dividir_lotes(ordens, TAMANHO_LOTE))

    logger.info(
        f"Total de OVs: {len(ordens)} | "
        f"Lotes: {len(lotes)} de {TAMANHO_LOTE}"
    )

    for num_lote, lote in enumerate(lotes, start=1):

        logger.info(
            f"Iniciando lote {num_lote}/{len(lotes)} "
            f"({len(lote)} OVs)"
        )

        try:

            sap = SapLogin()
            sap.realizar_login()

            for item in lote:

                ov = str(item["ovnota"])

                _preencher_ov_com_retry(ov)

        except Exception as e:

            logger.error(
                f"Erro crítico no lote {num_lote}: {e}"
            )

        finally:

            # PAUSA ENTRE LOTES PARA O SAP RESPIRAR
            if num_lote < len(lotes):
                logger.info("Aguardando 10s antes do próximo lote...")
                time.sleep(10)

    logger.info("Envio de todos os lotes concluído.")


def _preencher_ov_com_retry(ov):

    for tentativa in range(1, RETRY_TENTATIVAS + 1):

        try:

            logger.info(
                f"Preenchendo OV {ov} "
                f"(tentativa {tentativa}/{RETRY_TENTATIVAS})"
            )

            # EMPRESA
            pyautogui.write("BAND")
            pyautogui.press("tab")

            # ORDEM DE VENDA
            pyautogui.write(ov)
            pyautogui.press("tab")

            # LAYOUT
            pyautogui.write("/GOCCM")
            pyautogui.press("enter")

            time.sleep(3)

            # EXECUTAR
            pyautogui.press("f8")

            time.sleep(5)

            logger.info(f"OV {ov} preenchida com sucesso.")

            return  # SUCESSO — SAI DO RETRY

        except Exception as e:

            logger.warning(
                f"Erro OV {ov} tentativa {tentativa}: {e}"
            )

            if tentativa < RETRY_TENTATIVAS:
                time.sleep(RETRY_ESPERA)
            else:
                logger.error(
                    f"OV {ov} falhou após "
                    f"{RETRY_TENTATIVAS} tentativas. Pulando."
                )