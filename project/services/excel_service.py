from openpyxl import Workbook

from datetime import datetime
from pathlib import Path

from config.settings import Settings


def gerar_excel(dados):

    # ==========================================
    # CRIAR WORKBOOK
    # ==========================================

    wb = Workbook()

    ws = wb.active

    # ==========================================
    # CABEÇALHO
    # ==========================================

    ws.append([
        "ID",
        "OV",
        "STATUS"
    ])

    # ==========================================
    # DADOS
    # ==========================================

    for item in dados:

        ws.append([
            item["id"],
            item["ovnota"],
            "PROCESSADO"
        ])

    # ==========================================
    # NOME ARQUIVO
    # ==========================================

    nome = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    # ==========================================
    # CAMINHO PASTA LOCAL
    # ==========================================

    caminho = (
        Settings.RETORNO_DIR /
        f"retorno_{nome}.xlsx"
    )

    # ==========================================
    # SALVAR EXCEL
    # ==========================================

    wb.save(caminho)

    print(
        f"Excel salvo em: {caminho}"
    )

    return str(caminho)