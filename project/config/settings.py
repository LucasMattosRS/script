from dotenv import load_dotenv

import os
from pathlib import Path


# CARREGA VARIÁVEIS .ENV da pasta project
DOTENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(DOTENV_PATH)


class Settings:

    # ==========================================
    # PASTA LOCAL WINDOWS
    # ==========================================

    PROJECT_NAME = "GOCCM RPA SAP"

    BASE_STORAGE = Path(
        os.getenv(
            "BASE_STORAGE",
            r"C:\Users\Satel SP\Desktop\Pasta Local"
        )
    )

    LOGS_DIR = BASE_STORAGE / "logs"

    ENTRADA_DIR = BASE_STORAGE / "entrada"

    RETORNO_DIR = BASE_STORAGE / "retorno"

    TEMP_DIR = BASE_STORAGE / "temp"

    # ==========================================
    # POSTGRESQL
    # ==========================================
    # Sem defaults sensiveis: os valores vem do .env.
    # Se faltar, a aplicacao falha de proposito (melhor
    # que rodar com credencial errada/hardcoded).

    DB_HOST = os.getenv("DB_HOST")

    DB_PORT = os.getenv("DB_PORT", "5432")

    DB_NAME = os.getenv("DB_NAME")

    DB_USER = os.getenv("DB_USER")

    DB_PASSWORD = os.getenv("DB_PASSWORD")

    # ==========================================
    # SAP
    # ==========================================

    SAP_EXE_PATH = os.getenv("SAP_EXE_PATH")

    SAP_USER = os.getenv("SAP_USER")

    SAP_PASS = os.getenv("SAP_PASS")

    SAP_EMPRESA = os.getenv("SAP_EMPRESA", "BAND")

    SAP_LAYOUT = os.getenv("SAP_LAYOUT", "/GOCCM")

    # ==========================================
    # SCHEDULER
    # ==========================================

    ENVIO_HORA = int(os.getenv("ENVIO_HORA", "18"))

    ENVIO_MINUTO = int(os.getenv("ENVIO_MINUTO", "0"))

    RETORNO_HORA = int(os.getenv("RETORNO_HORA", "21"))

    RETORNO_MINUTO = int(os.getenv("RETORNO_MINUTO", "59"))

    CN52N_HORA = int(os.getenv("CN52N_HORA", "22"))

    CN52N_MINUTO = int(os.getenv("CN52N_MINUTO", "0"))

    CN52N_DESTINO = Path(
        os.getenv(
            "CN52N_DESTINO",
            r"\\EBEAT-FP1\Construção\Arthur Falcão\Scripts"
        )
    )

    # ==========================================
    # LOGS
    # ==========================================

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    LOG_FORMAT = (
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    )

    # ==========================================
    # RETRY
    # ==========================================

    RETRY_ATTEMPTS = int(os.getenv("RETRY_ATTEMPTS", "3"))

    RETRY_DELAY = int(os.getenv("RETRY_DELAY", "5"))

    # ==========================================
    # VALIDACAO DE CONFIG OBRIGATORIA
    # ==========================================

    @classmethod
    def validar(cls):
        obrigatorias = {
            "DB_HOST": cls.DB_HOST,
            "DB_NAME": cls.DB_NAME,
            "DB_USER": cls.DB_USER,
            "DB_PASSWORD": cls.DB_PASSWORD,
        }

        faltando = [
            nome
            for nome, valor in obrigatorias.items()
            if not valor
        ]

        if faltando:
            raise RuntimeError(
                "Variaveis de ambiente obrigatorias ausentes: "
                f"{', '.join(faltando)}. "
                "Configure o arquivo project/.env "
                "(use .env.example como base)."
            )

    # ==========================================
    # CRIA PASTAS AUTOMATICAMENTE
    # ==========================================

    @classmethod
    def create_dirs(cls):

        cls.LOGS_DIR.mkdir(parents=True, exist_ok=True)

        cls.ENTRADA_DIR.mkdir(parents=True, exist_ok=True)

        cls.RETORNO_DIR.mkdir(parents=True, exist_ok=True)

        cls.TEMP_DIR.mkdir(parents=True, exist_ok=True)
