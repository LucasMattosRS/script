import psycopg2

from config.settings import Settings


class Database:
    """
    Acesso simples ao PostgreSQL.

    Cada chamada de execute() abre e FECHA sua propria conexao,
    evitando vazamento de conexoes (o codigo antigo nunca fechava).
    """

    def _conectar(self):
        conn_str = (
            f"host={Settings.DB_HOST} "
            f"port={Settings.DB_PORT} "
            f"dbname={Settings.DB_NAME} "
            f"user={Settings.DB_USER} "
            f"password={Settings.DB_PASSWORD}"
        )
        return psycopg2.connect(conn_str)

    def execute(self, query, params=None):

        conn = self._conectar()

        try:

            cursor = conn.cursor()

            cursor.execute(query, params)

            try:
                result = cursor.fetchall()
            except psycopg2.ProgrammingError:
                # Query sem retorno (INSERT/UPDATE/DELETE)
                result = None

            conn.commit()

            cursor.close()

            return result

        except Exception:

            conn.rollback()

            raise

        finally:

            conn.close()
