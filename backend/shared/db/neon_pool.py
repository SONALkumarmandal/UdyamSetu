from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pgvector.psycopg import register_vector
from shared.config.settings import settings

_pool: ConnectionPool | None = None


def _configure_connection(conn) -> None:
    register_vector(conn)


def get_db_pool(min_size: int = 1, max_size: int = 10) -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            conninfo=settings.database_url,
            min_size=min_size,
            max_size=max_size,
            open=True,
            kwargs={
                "autocommit": False,
                "row_factory": dict_row,
            },
            check=ConnectionPool.check_connection,
        )
    return _pool


def close_db_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None