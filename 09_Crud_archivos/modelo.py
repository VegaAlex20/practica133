from pathlib import Path
import sqlite3

BD = Path(__file__).resolve().parent / "documentos.db"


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
    ejecutar("""CREATE TABLE IF NOT EXISTS documentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, descripcion TEXT NOT NULL, archivo TEXT, nombre_original TEXT
    )""")


def listar():
    return consultar("SELECT * FROM documentos ORDER BY id")


def obtener(id):
    filas = consultar("SELECT * FROM documentos WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear(datos):
    return ejecutar("INSERT INTO documentos (nombre, descripcion, archivo, nombre_original) VALUES (?, ?, ?, ?)", datos)


def actualizar(id, datos):
    return ejecutar("UPDATE documentos SET nombre = ?, descripcion = ?, archivo = ?, nombre_original = ? WHERE id = ?", (*datos, id))


def eliminar(id):
    return ejecutar("DELETE FROM documentos WHERE id = ?", (id,))
