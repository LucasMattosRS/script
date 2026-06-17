from database.repository import buscar_ordens
from automation.sap_cn52n import executar_cn52n, extrair_sp02
from config.settings import Settings
from utils.logger import logger


# ==========================================
# SERVIÇO ORQUESTRADOR — FLUXO CN52N COMPLETO
# ==========================================

def processar_cn52n():
    """
    Fluxo completo:

    1. Busca ordens pendentes no banco
    2. Roda CN52N com todas as ordens → gera spool "CN52N" no SAP
    3. SP02 exporta o spool "CN52N" → CN52N.txt na pasta de rede
       (CN52N_DESTINO = \\EBEAT-FP1\Construção\Arthur Falcão\Scripts)
    """

    # ==========================================
    # PASSO 1 — BUSCAR ORDENS PENDENTES NO BANCO
    # ==========================================

    ordens = buscar_ordens()

    if not ordens:
        logger.info("CN52N: nenhuma ordem pendente no banco.")
        return

    logger.info(f"CN52N: {len(ordens)} ordens pendentes encontradas.")

    # ==========================================
    # PASSO 2 — CN52N COM TODAS AS ORDENS
    # Gera spool com nome "CN52N" no SAP
    # ==========================================

    executar_cn52n(ordens, nome_spool="CN52N")

    # ==========================================
    # PASSO 3 — SP02: EXPORTAR SPOOL PARA PASTA DE REDE
    # Destino: \\EBEAT-FP1\Construção\Arthur Falcão\Scripts\CN52N.txt
    # ==========================================

    arquivo_final = extrair_sp02(
        nome_spool="CN52N",
        nome_arquivo="CN52N.txt",
        pasta_destino=Settings.CN52N_DESTINO
    )

    logger.info(f"CN52N: relatório exportado para {arquivo_final}")
    logger.info("CN52N: processamento concluído.")