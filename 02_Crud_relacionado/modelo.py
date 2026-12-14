from pathlib import Path
import sqlite3

# Ruta absoluta: la BD siempre queda junto a modelo.py.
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


def crear_tabla():
    ejecutar("""CREATE TABLE IF NOT EXISTS docentes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        materia TEXT NOT NULL
    )""")
    ejecutar("""CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        semestre INTEGER NOT NULL CHECK(semestre BETWEEN 1 AND 10),
        docente_id INTEGER NOT NULL,
        FOREIGN KEY (docente_id) REFERENCES docentes(id) ON DELETE RESTRICT
    )""")


# CRUD de docentes

def listar_docentes():
    return consultar("SELECT * FROM docentes ORDER BY id")


def obtener_docente(id):
    filas = consultar("SELECT * FROM docentes WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear_docente(nombre, materia):
    return ejecutar("INSERT INTO docentes (nombre, materia) VALUES (?, ?)", (nombre, materia))


def actualizar_docente(id, nombre, materia):
    return ejecutar("UPDATE docentes SET nombre = ?, materia = ? WHERE id = ?", (nombre, materia, id))


def eliminar_docente(id):
    return ejecutar("DELETE FROM docentes WHERE id = ?", (id,))


# CRUD de estudiantes

def listar_estudiantes():
    return consultar("""SELECT e.*, d.nombre AS docente, d.materia
        FROM estudiantes e JOIN docentes d ON e.docente_id = d.id
        ORDER BY e.id""")


def obtener_estudiante(id):
    filas = consultar("SELECT * FROM estudiantes WHERE id = ?", (id,))
    return filas[0] if filas else None


def crear_estudiante(nombre, semestre, docente_id):
    return ejecutar("INSERT INTO estudiantes (nombre, semestre, docente_id) VALUES (?, ?, ?)", (nombre, semestre, docente_id))


def actualizar_estudiante(id, nombre, semestre, docente_id):
    return ejecutar("UPDATE estudiantes SET nombre = ?, semestre = ?, docente_id = ? WHERE id = ?", (nombre, semestre, docente_id, id))


def eliminar_estudiante(id):
    return ejecutar("DELETE FROM estudiantes WHERE id = ?", (id,))
