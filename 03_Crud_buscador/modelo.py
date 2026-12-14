from pathlib import Path
import sqlite3

# Ruta absoluta: la BD siempre queda junto a modelo.py.
BD = Path(__file__).resolve().parent / "libros.db"


def conectar():
    conexion = sqlite3.connect(BD)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def ejecutar(sql, parametros=()):
    conexion = conectar()
    try:
        cursor = conexion.execute(sql, parametros)
        conexion.commit()
        return cursor.rowcount
    finally:
        conexion.close()


def consultar(sql, parametros=()):
    conexion = conectar()
    try:
        return conexion.execute(sql, parametros).fetchall()
    finally:
        conexion.close()


def crear_tabla():
    ejecutar("""CREATE TABLE IF NOT EXISTS libros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL, autor TEXT NOT NULL, anio INTEGER NOT NULL CHECK(anio BETWEEN 1 AND 9999)
    )""")


def listar():
    return consultar("SELECT * FROM libros ORDER BY id")


def obtener(id):
    filas = consultar("SELECT * FROM libros WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear(datos):
    return ejecutar("INSERT INTO libros (titulo, autor, anio) VALUES (?, ?, ?)", datos)


def actualizar(id, datos):
    return ejecutar("UPDATE libros SET titulo = ?, autor = ?, anio = ? WHERE id = ?", (*datos, id))


def eliminar(id):
    return ejecutar("DELETE FROM libros WHERE id = ?", (id,))


def buscar(texto):
    patron = f"%{texto}%"
    return consultar("SELECT * FROM libros WHERE titulo LIKE ? OR autor LIKE ? ORDER BY id", (patron, patron))
