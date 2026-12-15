# backend.py - Capa de datos: aquí vive todo lo relacionado con SQLite
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def _carpeta_base():
    # Si el programa está empaquetado con PyInstaller, usamos la carpeta del ejecutable;
    # si no, la carpeta de este archivo .py
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


DB_FILE = _carpeta_base() / "libreria.db"


def _execute(sql, params=(), fetch=False):
    # Abre la conexión, ejecuta la consulta y la cierra siempre.
    with closing(sqlite3.connect(DB_FILE)) as conn:
        with conn:  # commit si todo va bien, rollback si hay un error
            cur = conn.execute(sql, params)
            return cur.fetchall() if fetch else None


def connect():
    _execute(
        "CREATE TABLE IF NOT EXISTS book ("
        "id INTEGER PRIMARY KEY, title TEXT, author TEXT, year INTEGER, isbn TEXT)"
    )


def insert(title, author, year, isbn):
    _execute("INSERT INTO book VALUES (NULL, ?, ?, ?, ?)", (title, author, year, isbn))


def view():
    return _execute("SELECT * FROM book ORDER BY title", fetch=True)


def search(title="", author="", year="", isbn=""):
    campos = {"title": title, "author": author, "year": year, "isbn": isbn}
    condiciones, parametros = [], []
    for columna, valor in campos.items():
        valor = str(valor).strip()
        if valor:
            condiciones.append(f"{columna} LIKE ?")
            parametros.append(f"%{valor}%")

    sql = "SELECT * FROM book"
    if condiciones:
        sql += " WHERE " + " AND ".join(condiciones)

    sql += " ORDER BY title"
    return _execute(sql, parametros, fetch=True)


def delete(id):
    _execute("DELETE FROM book WHERE id = ?", (id,))


def update(id, title, author, year, isbn):
    _execute(
        "UPDATE book SET title = ?, author = ?, year = ?, isbn = ? WHERE id = ?",
        (title, author, year, isbn, id),
    )


connect()
