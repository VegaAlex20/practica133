from pathlib import Path
import sqlite3

BD = Path(__file__).resolve().parent / "academia.db"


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


# Nombres de tablas permitidos (no provienen directamente del usuario).
TABLAS = {'estudiantes': 'estudiantes', 'materias': 'materias'}


def crear_tabla():
    ejecutar("""CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL)""")
    ejecutar("""CREATE TABLE IF NOT EXISTS materias (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL)""")
    ejecutar("""CREATE TABLE IF NOT EXISTS inscripciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        estudiante_id INTEGER NOT NULL REFERENCES estudiantes(id) ON DELETE CASCADE,
        materia_id INTEGER NOT NULL REFERENCES materias(id) ON DELETE CASCADE,
        gestion TEXT NOT NULL,
        UNIQUE(estudiante_id, materia_id, gestion))""")


def listar_entidad(tipo):
    return consultar(f"SELECT * FROM {TABLAS[tipo]} ORDER BY id")


def obtener_entidad(tipo, id):
    filas = consultar(f"SELECT * FROM {TABLAS[tipo]} WHERE id = ?", (id,))
    return filas[0] if filas else None


def guardar_entidad(tipo, nombre, id=None):
    tabla = TABLAS[tipo]
    if id is None:
        return ejecutar(f"INSERT INTO {tabla} (nombre) VALUES (?)", (nombre,))
    return ejecutar(f"UPDATE {tabla} SET nombre = ? WHERE id = ?", (nombre, id))


def eliminar_entidad(tipo, id):
    return ejecutar(f"DELETE FROM {TABLAS[tipo]} WHERE id = ?", (id,))


def listar_inscripciones():
    return consultar("""SELECT i.*, e.nombre AS estudiante, m.nombre AS materia
        FROM inscripciones i JOIN estudiantes e ON e.id = i.estudiante_id
        JOIN materias m ON m.id = i.materia_id ORDER BY i.id""")


def obtener_inscripcion(id):
    filas = consultar("SELECT * FROM inscripciones WHERE id = ?", (id,))
    return filas[0] if filas else None


def guardar_inscripcion(datos, id=None):
    if id is None:
        return ejecutar("INSERT INTO inscripciones (estudiante_id, materia_id, gestion) VALUES (?, ?, ?)", datos)
    return ejecutar("UPDATE inscripciones SET estudiante_id = ?, materia_id = ?, gestion = ? WHERE id = ?", (*datos, id))


def eliminar_inscripcion(id):
    return ejecutar("DELETE FROM inscripciones WHERE id = ?", (id,))
