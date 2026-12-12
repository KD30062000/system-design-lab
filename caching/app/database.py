from psycopg2.pool import ThreadedConnectionPool
from contextlib import contextmanager
from app.config import DB_CONFIG


connection_pool = ThreadedConnectionPool(
    minconn=1,
    maxconn=10,
    **DB_CONFIG
)


@contextmanager
def get_connection():
    conn = connection_pool.getconn()

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        connection_pool.putconn(conn)