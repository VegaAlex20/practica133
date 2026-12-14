from flask import Flask, render_template
import sqlite3

app = Flask(__name__)


def conectar():
    conexion = sqlite3.connect("inventario.db")
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tabla():
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("""
        create table if not exists productos(
            id integer primary key autoincrement,
            nombre text not null,
            precio real not null,
            stock integer not null
        )
    """)
    conexion.commit()
    conexion.close()


@app.route('/')
def saludo():
    productos = [
        {"id": 1, "nombre": "Laptop", "precio": 4500, "stock": 8},
        {"id": 2, "nombre": "Mouse", "precio": 80, "stock": 0},
        {"id": 3, "nombre": "Monitor", "precio": 1200, "stock": 10}
    ]
    return render_template('index.html', productos=productos)


if __name__ == '__main__':
    crear_tabla()
    app.run(debug=True)
