import logging
from pathlib import Path
from config.settings import Settings

# GARANTE QUE A PASTA EXISTE ANTES DE CRIAR O HANDLER
Settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)

formatter = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

app_handler = logging.FileHandler(
    Settings.LOGS_DIR / 'app.log',
    encoding='utf-8'
)
app_handler.setLevel(logging.INFO)
app_handler.setFormatter(formatter)
logger.addHandler(app_handler)

error_handler = logging.FileHandler(
    Settings.LOGS_DIR / 'error.log',
    encoding='utf-8'
)
error_handler.setLevel(logging.ERROR)
error_handler.setFormatter(formatter)
logger.addHandler(error_handler)