from database.connection import Database
from database import queries


def buscar_ordens():

    db = Database()

    query = """
        SELECT
            obras.id,
            obras.ovnota
        FROM construcao_sp.obras obras
        INNER JOIN construcao_sp.tipos tipos
            ON tipos.id = obras.id_tipo
        WHERE tipos.id_grupo = 1
        AND obras.ovnota IS NOT NULL
        AND (
            obras.status_rpa IS NULL
            OR obras.status_rpa = 'PENDENTE'
        )
        ORDER BY obras.id
    """

    rows = db.execute(query)

    if not rows:
        return []

    return [
        {"id": row[0], "ovnota": row[1]}
        for row in rows
    ]


def buscar_ordens_enviadas():

    db = Database()

    rows = db.execute(queries.BUSCAR_ORDENS_PROCESSADAS)

    if not rows:
        return []

    # BUSCAR_ORDENS_PROCESSADAS retorna 3 colunas: id, ovnota, status_rpa
    return [
        {"id": row[0], "ovnota": row[1]}
        for row in rows
    ]