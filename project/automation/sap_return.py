from config.settings import Settings
from datetime import datetime
from pathlib import Path

from automation.sap_login import SapLogin
from utils.helpers import dividir_lotes, aguardar_arquivo
from utils.logger import logger

import time
import pyautogui
import pandas as pd

TAMANHO_LOTE = 50
RETRY_TENTATIVAS = 3
RETRY_ESPERA = 5


class SapReturn:

    def __init__(self):

        self.download_path = Settings.RETORNO_DIR

        self.download_path.mkdir(
            parents=True,
            exist_ok=True
        )

    def processar_retornos(self, ordens):

        if not ordens:
            logger.info("Nenhuma OV para processar no retorno.")
            return []

        lotes = list(dividir_lotes(ordens, TAMANHO_LOTE))

        logger.info(
            f"Total de OVs: {len(ordens)} | "
            f"Lotes: {len(lotes)} de {TAMANHO_LOTE}"
        )

        todos_resultados = []

        for num_lote, lote in enumerate(lotes, start=1):

            logger.info(
                f"Iniciando lote {num_lote}/{len(lotes)} "
                f"({len(lote)} OVs)"
            )

            try:

                sap = SapLogin()
                sap.realizar_login()

                resultados_lote = self._processar_lote(lote)

                todos_resultados.extend(resultados_lote)

            except Exception as e:

                logger.error(
                    f"Erro crítico no lote {num_lote}: {e}"
                )

            finally:

                if num_lote < len(lotes):
                    logger.info("Aguardando 10s antes do próximo lote...")
                    time.sleep(10)

        if todos_resultados:
            self.gerar_excel_final(todos_resultados)

        logger.info(
            f"Retorno concluído. "
            f"Total processado: {len(todos_resultados)}"
        )

        return todos_resultados

    def _processar_lote(self, lote):

        resultados = []

        for item in lote:

            obra_id = item["id"]
            ov = str(item["ovnota"])

            resultado = self._processar_ov_com_retry(obra_id, ov)

            resultados.append(resultado)

            time.sleep(2)

        return resultados

    def _processar_ov_com_retry(self, obra_id, ov):

        for tentativa in range(1, RETRY_TENTATIVAS + 1):

            try:

                logger.info(
                    f"Consultando OV {ov} "
                    f"(tentativa {tentativa}/{RETRY_TENTATIVAS})"
                )

                time.sleep(2)

                # ORDEM VENDA
                pyautogui.write(ov)
                pyautogui.press("tab")

                # EMPRESA
                pyautogui.write("BAND")
                pyautogui.press("tab")

                # EXECUTAR
                pyautogui.press("f8")

                time.sleep(5)

                # EXPORTAÇÃO EXCEL
                arquivo_excel = None

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                nome_arquivo = f"RETORNO_OV_{ov}_{timestamp}.xlsx"

                caminho_arquivo = self.download_path / nome_arquivo

                pyautogui.hotkey("ctrl", "shift", "f7")

                time.sleep(3)

                encontrado = aguardar_arquivo(
                    str(caminho_arquivo),
                    timeout=60
                )

                if encontrado:
                    arquivo_excel = str(caminho_arquivo)
                    logger.info(f"Arquivo exportado: {arquivo_excel}")
                else:
                    logger.warning(f"Arquivo não encontrado para OV {ov}")

                return {
                    "id": obra_id,
                    "ovnota": ov,
                    "status": "PROCESSADO",
                    "arquivo": arquivo_excel,
                    "data_retorno": datetime.now()
                }

            except Exception as e:

                logger.warning(
                    f"Erro OV {ov} tentativa {tentativa}: {e}"
                )

                if tentativa < RETRY_TENTATIVAS:
                    time.sleep(RETRY_ESPERA)
                else:
                    logger.error(
                        f"OV {ov} falhou após "
                        f"{RETRY_TENTATIVAS} tentativas."
                    )

                    return {
                        "id": obra_id,
                        "ovnota": ov,
                        "status": "ERRO",
                        "arquivo": None,
                        "data_retorno": datetime.now()
                    }

    def gerar_excel_final(self, resultados):

        if not resultados:
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        caminho = self.download_path / f"retorno_final_{timestamp}.xlsx"

        df = pd.DataFrame(resultados)

        df.to_excel(caminho, index=False)

        logger.info(f"Excel final gerado: {caminho}")