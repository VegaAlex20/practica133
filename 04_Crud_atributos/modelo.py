from pathlib import Path
import sqlite3

# Ruta absoluta: la BD siempre queda junto a modelo.py.
BD = Path(__file__).resolve().parent / "eventos.db"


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
    ejecutar("""CREATE TABLE IF NOT EXISTS eventos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL, fecha TEXT NOT NULL, hora TEXT NOT NULL, tipo TEXT NOT NULL CHECK(tipo IN ('Académico','Trabajo','Personal')), presupuesto REAL NOT NULL CHECK(presupuesto >= 0), confirmado INTEGER NOT NULL CHECK(confirmado IN (0,1)), descripcion TEXT NOT NULL
    )""")


def listar():
    return consultar("SELECT * FROM eventos ORDER BY id")


def obtener(id):
    filas = consultar("SELECT * FROM eventos WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear(datos):
    return ejecutar("INSERT INTO eventos (nombre, fecha, hora, tipo, presupuesto, confirmado, descripcion) VALUES (?, ?, ?, ?, ?, ?, ?)", datos)


def actualizar(id, datos):
    return ejecutar("UPDATE eventos SET nombre = ?, fecha = ?, hora = ?, tipo = ?, presupuesto = ?, confirmado = ?, descripcion = ? WHERE id = ?", (*datos, id))


def eliminar(id):
    return ejecutar("DELETE FROM eventos WHERE id = ?", (id,))
