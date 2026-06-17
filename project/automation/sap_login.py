from pywinauto.application import Application

import pyautogui
import time

from automation.sap_launcher import SapLauncher

from config.settings import Settings

from utils.logger import logger


class SapLogin:

    def realizar_login(self):

        try:

            # ==========================================
            # ABRIR SAP
            # ==========================================

            SapLauncher.abrir_sap()

            # ==========================================
            # CONECTAR SAP
            # ==========================================

            app = Application(
                backend="uia"
            ).connect(
                title_re="SAP Logon.*"
            )

            janela = app.top_window()

            janela.set_focus()

            time.sleep(3)

            # ==========================================
            # LOGIN
            # ==========================================

            pyautogui.write(
                Settings.SAP_USER
            )

            pyautogui.press(
                "tab"
            )

            pyautogui.write(
                Settings.SAP_PASS
            )

            pyautogui.press(
                "enter"
            )

            time.sleep(5)

            logger.info(
                "Login SAP realizado"
            )

            return app

        except Exception as e:

            logger.error(
                f"Erro login SAP: {e}"
            )

            raise e