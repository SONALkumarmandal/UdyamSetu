from collections.abc import Generator
from contextlib import contextmanager
from psycopg import Cursor
from psycopg.rows import DictRow
from shared.db.neon_pool import get_db_pool


@contextmanager
def get_db_cursor() -> Generator[Cursor[DictRow], None, None]:
    pool = get_db_pool()
    with pool.connection() as conn:
        try:
            with conn.cursor() as cur:
                yield cur # type: ignore[call-arg]
            conn.commit()
        except Exception:
            conn.rollback()
            raise