import time

from automation.sap_session import obter_sessao
from config.settings import Settings
from utils.logger import logger


# ==========================================
# SCRIPT 1 — CN52N: INCLUIR ORDENS E GERAR SPOOL
# ==========================================

def executar_cn52n(ordens, nome_spool="CN52N"):
    """
    Acessa CN52N, insere os números de ordem no popup de seleção
    múltipla, define layout /SIGO e envia para spool com o nome dado.
    """

    session = obter_sessao()

    logger.info(f"CN52N [{nome_spool}]: iniciando com {len(ordens)} ordens")

    # NAVEGAR PARA CN52N
    session.findById("wnd[0]").maximize()
    session.findById("wnd[0]/tbar[0]/okcd").text = "cn52n"
    session.findById("wnd[0]").sendVKey(0)
    time.sleep(2)

    # DEFINIR LAYOUT
    session.findById("wnd[0]/usr/ctxtP_DISVAR").text = "/SIGO"

    # ABRIR POPUP DE SELEÇÃO MÚLTIPLA
    session.findById("wnd[0]/usr/ctxtCN_NETNR-LOW").setFocus()
    session.findById("wnd[0]/usr/ctxtCN_NETNR-LOW").caretPosition = 1
    session.findById("wnd[0]/usr/btn%_CN_NETNR_%_APP_%-VALU_PUSH").press()
    time.sleep(1)

    # ==========================================
    # PREENCHER ORDENS NO POPUP LINHA A LINHA
    # ==========================================

    tabela = (
        "wnd[1]/usr/tabsTAB_STRIP/tabpSIVA"
        "/ssubSCREEN_HEADER:SAPLALDB:3010"
        "/tblSAPLALDBSINGLE"
    )

    for i, item in enumerate(ordens):

        ovnota = str(item["ovnota"])

        try:

            celula = f"{tabela}/ctxtRSCSEL_255-SLOW_I[1,{i}]"
            session.findById(celula).text = ovnota

        except Exception as e:

            logger.warning(f"CN52N: erro ao inserir {ovnota} linha {i}: {e}")

    logger.info(f"CN52N [{nome_spool}]: {len(ordens)} ordens inseridas no popup")

    # EXECUTAR SELEÇÃO E CONFIRMAR
    session.findById("wnd[1]/tbar[0]/btn[24]").press()
    time.sleep(1)
    session.findById("wnd[1]/tbar[0]/btn[8]").press()
    time.sleep(2)

    # ==========================================
    # ENVIAR PARA SPOOL (IMPRIMIR)
    # ==========================================

    session.findById("wnd[0]/mbar/menu[0]/menu[2]").select()
    time.sleep(1)

    session.findById("wnd[1]/tbar[0]/btn[6]").press()
    time.sleep(1)

    # EXPANDIR ÁRVORE E SELECIONAR PRTXT
    arvore = session.findById(
        "wnd[2]/usr/tabsTABSTRIP/tabpTAB2"
        "/ssubSUBSCREEN:SAPLSPRI:0500"
        "/cntlCUSTOM/shellcont/shell"
    )
    arvore.expandNode("SPOOLREQUEST")
    arvore.selectItem("PRTXT", "Column1")
    arvore.ensureVisibleHorizontalItem("PRTXT", "Column1")
    arvore.topNode = "TEMSE"
    arvore.doubleClickItem("PRTXT", "Column1")
    time.sleep(1)

    # DEFINIR NOME DO SPOOL
    session.findById(
        "wnd[2]/usr/tabsTABSTRIP/tabpTAB2"
        "/ssubSUBSCREEN:SAPLSPRI:0500"
        "/ssubSUBSCREEN:SAPLSPRI:0600"
        "/txtPRI_PARAMS-PRTXT"
    ).text = nome_spool

    session.findById("wnd[2]/tbar[0]/btn[0]").press()
    time.sleep(1)
    session.findById("wnd[1]/tbar[0]/btn[13]").press()
    time.sleep(1)
    session.findById("wnd[1]/usr/btnSOFORT_PUSH").press()
    time.sleep(1)
    session.findById("wnd[1]/tbar[0]/btn[11]").press()
    time.sleep(2)

    session.findById("wnd[0]/tbar[0]/btn[3]").press()

    logger.info(f"CN52N [{nome_spool}]: spool gerado com sucesso")


# ==========================================
# SCRIPT 2 — SP02: EXPORTAR SPOOL PARA TXT
# ==========================================

def extrair_sp02(nome_spool, nome_arquivo, pasta_destino=None):
    """
    Acessa SP02, filtra pelo título do spool e exporta para
    pasta_destino/nome_arquivo. Usa BASE_STORAGE se não informado.
    Retorna o Path do arquivo gerado.
    """

    if pasta_destino is None:
        pasta_destino = Settings.BASE_STORAGE

    session = obter_sessao()

    logger.info(f"SP02: exportando spool '{nome_spool}' → {nome_arquivo}")

    # NAVEGAR PARA SP02
    session.findById("wnd[0]").maximize()
    session.findById("wnd[0]/tbar[0]/okcd").text = "SP02"
    session.findById("wnd[0]").sendVKey(0)
    time.sleep(2)

    # SELECIONAR PRIMEIRA LINHA DA LISTA
    session.findById("wnd[0]/usr/lbl[51,1]").setFocus()
    session.findById("wnd[0]/usr/lbl[51,1]").caretPosition = 1
    session.findById("wnd[0]").sendVKey(2)

    # ABRIR FILTRO POR TÍTULO
    session.findById("wnd[0]/tbar[1]/btn[38]").press()
    time.sleep(1)

    session.findById(
        "wnd[1]/usr/ssub%_SUBSCREEN_FREESEL:SAPLSSEL:1105"
        "/ctxt%%DYN001-LOW"
    ).text = nome_spool

    session.findById("wnd[1]").sendVKey(0)
    time.sleep(1)

    # SELECIONAR RESULTADO E EXPORTAR
    session.findById("wnd[0]/usr/lbl[14,3]").setFocus()
    session.findById("wnd[0]/usr/lbl[14,3]").caretPosition = 0
    session.findById("wnd[0]").sendVKey(2)

    session.findById("wnd[0]/tbar[1]/btn[48]").press()
    time.sleep(1)
    session.findById("wnd[1]/tbar[0]/btn[0]").press()
    time.sleep(1)

    # DEFINIR CAMINHO E NOME DO ARQUIVO
    session.findById("wnd[1]/usr/ctxtDY_PATH").text = str(pasta_destino)
    session.findById("wnd[1]/usr/ctxtDY_FILENAME").text = nome_arquivo
    session.findById("wnd[1]/tbar[0]/btn[11]").press()
    time.sleep(2)

    session.findById("wnd[0]/tbar[0]/btn[3]").press()
    session.findById("wnd[0]/tbar[0]/btn[3]").press()

    from pathlib import Path
    arquivo = Path(pasta_destino) / nome_arquivo
    logger.info(f"SP02: exportado para {arquivo}")

    return arquivo