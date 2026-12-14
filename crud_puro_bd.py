from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)


# Conexión a la base de datos
def conectar():
    conexion = sqlite3.connect("inventario.db")
    conexion.row_factory = sqlite3.Row
    return conexion


# Creación de la tabla
def crear_tabla():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    conexion.commit()
    conexion.close()


@app.route('/')
def inicio():
    return 'Bienvenido al inventario'


# GET - Listar todos los productos
@app.route('/listar')
def listar():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()

    conexion.close()

    return jsonify([dict(p) for p in productos]), 200


# GET - Buscar producto por ID
@app.route('/listar/<int:id>')
def listar_id(id):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM productos WHERE id = ?", (id,))
    producto = cursor.fetchone()

    conexion.close()

    if producto is None:
        return jsonify({"error": "Producto no encontrado"}), 404

    return jsonify(dict(producto)), 200


# POST - Crear producto
@app.route('/crear', methods=['POST'])
def crear():
    datos = request.get_json()

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO productos (nombre, precio, stock)
        VALUES (?, ?, ?)
    """, (datos['nombre'], datos['precio'], datos['stock']))

    conexion.commit()
    nuevo_id = cursor.lastrowid
    conexion.close()

    return jsonify({
        "mensaje": "Producto creado",
        "id": nuevo_id
    }), 201


# PUT - Actualizar producto
@app.route('/actualizar/<int:id>', methods=['PUT'])
def actualizar(id):
    datos = request.get_json()

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET nombre = ?, precio = ?, stock = ?
        WHERE id = ?
    """, (datos['nombre'], datos['precio'], datos['stock'], id))

    filas = cursor.rowcount

    conexion.commit()
    conexion.close()

    if filas == 0:
        return jsonify({"error": "Producto no encontrado"}), 404

    return jsonify({"mensaje": "Producto actualizado"}), 200


# PATCH - Actualizar parcialmente
@app.route('/actualizar/<int:id>', methods=['PATCH'])
def actualizar_parcial(id):
    datos = request.get_json()

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM productos WHERE id = ?", (id,))
    producto = cursor.fetchone()

    if producto is None:
        conexion.close()
        return jsonify({"error": "Producto no encontrado"}), 404

    nombre = datos.get('nombre', producto['nombre'])
    precio = datos.get('precio', producto['precio'])
    stock = datos.get('stock', producto['stock'])

    cursor.execute("""
        UPDATE productos
        SET nombre = ?, precio = ?, stock = ?
        WHERE id = ?
    """, (nombre, precio, stock, id))

    conexion.commit()
    conexion.close()

    return jsonify({"mensaje": "Producto actualizado"}), 200


# DELETE - Eliminar producto
@app.route('/eliminar/<int:id>', methods=['DELETE'])
def eliminar(id):
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM productos WHERE id = ?", (id,))

    filas = cursor.rowcount

    conexion.commit()
    conexion.close()

    if filas == 0:
        return jsonify({"error": "Producto no encontrado"}), 404

    return jsonify({"mensaje": "Producto eliminado"}), 200


if __name__ == '__main__':
    crear_tabla()
    app.run(debug=True)
