# ==========================================
# BUSCAR ORDENS ENVIADAS (status = ENVIADO)
# ==========================================

BUSCAR_ORDENS_PROCESSADAS = """
    SELECT
        id,
        ovnota,
        status_rpa
    FROM construcao_sp.obras
    WHERE status_rpa = 'ENVIADO'
    ORDER BY id;
"""


# ==========================================
# ATUALIZAR STATUS ENVIADO
# ==========================================

ATUALIZAR_STATUS_ENVIADO = """
    UPDATE construcao_sp.obras
    SET
        status_rpa = 'ENVIADO',
        data_processamento = NOW()
    WHERE id = %s;
"""


# ==========================================
# ATUALIZAR STATUS PROCESSADO
# ==========================================

ATUALIZAR_STATUS_PROCESSADO = """
    UPDATE construcao_sp.obras
    SET
        status_rpa = %s,
        arquivo_retorno = %s,
        data_retorno = NOW()
    WHERE id = %s;
"""