import win32com.client

from utils.logger import logger


def obter_sessao():
    """Retorna a sessão ativa do SAP GUI via COM scripting."""

    try:

        sap_gui_auto = win32com.client.GetObject("SAPGUI")
        application = sap_gui_auto.GetScriptingEngine
        connection = application.Children(0)
        session = connection.Children(0)

        return session

    except Exception as e:

        logger.error(f"Erro ao obter sessão SAP: {e}")
        raise