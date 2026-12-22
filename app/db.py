import sqlite3
from contextlib import contextmanager

from app.config import DATABASE_PATH


@contextmanager
def conexion():
    con = sqlite3.connect(DATABASE_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
    finally:
        con.close()
