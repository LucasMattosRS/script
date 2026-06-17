import os
import time
from pathlib import Path

from config.settings import Settings


# ==========================================
# VERIFICAR SE ARQUIVO EXISTE
# ==========================================

def arquivo_existe(caminho):

    return Path(caminho).exists()


# ==========================================
# AGUARDAR ARQUIVO SER GERADO
# ==========================================

def aguardar_arquivo(caminho, timeout=60):

    tempo_inicial = time.time()

    while True:

        if arquivo_existe(caminho):
            return True

        if (time.time() - tempo_inicial) > timeout:
            return False

        time.sleep(1)


# ==========================================
# DIVIDIR LISTA EM LOTES
# ==========================================

def dividir_lotes(lista, tamanho_lote=50):

    for i in range(0, len(lista), tamanho_lote):

        yield lista[i:i + tamanho_lote]


# ==========================================
# LIMPAR PASTA TEMP
# ==========================================

def limpar_temp():

    pasta_temp = Settings.TEMP_DIR

    if not pasta_temp.exists():
        return

    for arquivo in pasta_temp.iterdir():

        if arquivo.is_file():
            arquivo.unlink()