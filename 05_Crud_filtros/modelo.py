from pathlib import Path
import sqlite3

# Ruta absoluta: la BD siempre queda junto a modelo.py.
BD = Path(__file__).resolve().parent / "tareas.db"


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
    ejecutar("""CREATE TABLE IF NOT EXISTS tareas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL, estado TEXT NOT NULL CHECK(estado IN ('Pendiente','En proceso','Terminada')), prioridad TEXT NOT NULL CHECK(prioridad IN ('Baja','Media','Alta')), fecha TEXT NOT NULL
    )""")


def listar():
    return consultar("SELECT * FROM tareas ORDER BY id")


def obtener(id):
    filas = consultar("SELECT * FROM tareas WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear(datos):
    return ejecutar("INSERT INTO tareas (titulo, estado, prioridad, fecha) VALUES (?, ?, ?, ?)", datos)


def actualizar(id, datos):
    return ejecutar("UPDATE tareas SET titulo = ?, estado = ?, prioridad = ?, fecha = ? WHERE id = ?", (*datos, id))


def eliminar(id):
    return ejecutar("DELETE FROM tareas WHERE id = ?", (id,))


def filtrar(estado, prioridad):
    sql = "SELECT * FROM tareas WHERE 1=1"
    parametros = []
    if estado:
        sql += " AND estado = ?"
        parametros.append(estado)
    if prioridad:
        sql += " AND prioridad = ?"
        parametros.append(prioridad)
    return consultar(sql + " ORDER BY id", parametros)
