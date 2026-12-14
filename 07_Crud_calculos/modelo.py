from pathlib import Path
import sqlite3

# Ruta absoluta: la BD siempre queda junto a modelo.py.
BD = Path(__file__).resolve().parent / "ventas.db"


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
    ejecutar("""CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto TEXT NOT NULL, cantidad INTEGER NOT NULL CHECK(cantidad > 0), precio REAL NOT NULL CHECK(precio >= 0)
    )""")


def listar():
    return consultar("SELECT *, ROUND(cantidad * precio, 2) AS importe FROM ventas ORDER BY id")


def obtener(id):
    filas = consultar("SELECT * FROM ventas WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear(datos):
    return ejecutar("INSERT INTO ventas (producto, cantidad, precio) VALUES (?, ?, ?)", datos)


def actualizar(id, datos):
    return ejecutar("UPDATE ventas SET producto = ?, cantidad = ?, precio = ? WHERE id = ?", (*datos, id))


def eliminar(id):
    return ejecutar("DELETE FROM ventas WHERE id = ?", (id,))


def total_ventas():
    return consultar("SELECT COALESCE(SUM(ROUND(cantidad * precio, 2)), 0) AS total FROM ventas")[0]['total']
