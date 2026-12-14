from pathlib import Path
import sqlite3

# Ruta absoluta: la BD siempre queda junto a modelo.py.
BD = Path(__file__).resolve().parent / "clientes.db"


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
    ejecutar("""CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL, correo TEXT NOT NULL, telefono TEXT NOT NULL, ciudad TEXT NOT NULL
    )""")


def listar():
    return consultar("SELECT * FROM clientes ORDER BY id")


def obtener(id):
    filas = consultar("SELECT * FROM clientes WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear(datos):
    return ejecutar("INSERT INTO clientes (nombre, correo, telefono, ciudad) VALUES (?, ?, ?, ?)", datos)


def actualizar(id, datos):
    return ejecutar("UPDATE clientes SET nombre = ?, correo = ?, telefono = ?, ciudad = ? WHERE id = ?", (*datos, id))


def eliminar(id):
    return ejecutar("DELETE FROM clientes WHERE id = ?", (id,))


def contar():
    return consultar("SELECT COUNT(*) AS total FROM clientes")[0]['total']


def listar_pagina(limite, desplazamiento):
    return consultar("SELECT * FROM clientes ORDER BY id LIMIT ? OFFSET ?", (limite, desplazamiento))
