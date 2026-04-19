from contextlib import contextmanager
import mysql.connector
from mysql.connector import pooling
from flask import current_app


_db_pool = None


def init_db_pool(app):
    global _db_pool
    _db_pool = pooling.MySQLConnectionPool(
        pool_name=app.config["DB_POOL_NAME"],
        pool_size=app.config["DB_POOL_SIZE"],
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        database=app.config["DB_NAME"],
    )


def get_connection():
    if _db_pool is None:
        raise RuntimeError("Database pool is not initialized")
    return _db_pool.get_connection()


@contextmanager
def get_cursor(dictionary=True):
    conn = get_connection()
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield conn, cursor
    finally:
        cursor.close()
        conn.close()


@contextmanager
def transaction_cursor(dictionary=True):
    conn = get_connection()
    conn.start_transaction()
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield conn, cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
