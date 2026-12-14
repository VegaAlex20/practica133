from flask import Flask, jsonify, request

app = Flask(__name__)

libros = [
    {"id": 1, "titulo": "El Principito", "precio": 50, "stock": 10},
    {"id": 2, "titulo": "Don Quijote", "precio": 120, "stock": 5},
    {"id": 3, "titulo": "Harry Potter", "precio": 150, "stock": 8}
]


@app.route('/')
def bienvenida():
    return "hola, esta es la ruta de bienvenida"


@app.route('/listar')
def listar():
    return jsonify(libros)


@app.route('/listar/<int:id>', methods=['GET'])
def listarID(id):
    for libro in libros:
        if libro['id'] == id:
            return jsonify(libro)
    return ({"return": "Libro noooo encontrado"}), 404


@app.route('/listar/<int:id>/<int:cant>', methods=['GET'])
def calcular(id, cant):
    for libro in libros:
        if libro['id'] == id:
            total = cant*libro['precio']
            return jsonify({"total": total})
    return ({"return": "libro nooo"}), 404


@app.route('/crear', methods=['POST'])
def crear():
    datos = request.get_json()

    nuevo_libro = {
        "id": datos['id'],
        "titulo": datos['titulo'],
        "precio": datos['precio'],
        "stock": datos['stock']
    }
    libros.append(nuevo_libro)
    return jsonify(nuevo_libro), 201


@app.route('/actu/<int:id>', methods=['PUT'])
def actualizar(id):
    datos = request.get_json()
    for libro in libros:
        if libro['id'] == id:
            libro['titulo'] = datos['titulo']
            libro['precio'] = datos['precio']
            libro['stock'] = datos['stock']

            return jsonify(libro), 200
    return jsonify({"error": "Libro no encontrado"}), 404


@app.route('/actualizar/<int:id>', methods=['PATCH'])
def actualizar_parcial(id):
    datos = request.get_json()
    for libro in libros:
        if libro['id'] == id:
            if 'titulo' in datos:
                libro['titulo'] = datos['titulo']
            if 'precio' in datos:
                libro['precio'] = datos['precio']
            if 'stock' in datos:
                libro['stock'] = datos['stock']
            return jsonify(libro), 200
    return jsonify({"error": "Libro no encontrado"}), 404


@app.route('/eliminar/<int:id>', methods=['DELETE'])
def eliminar(id):
    for libro in libros:
        if libro['id'] == id:
            libros.remove(libro)
            return jsonify({"mensaje": "Libro eliminado"}), 200
    return jsonify({"error": "libro no encontrado"}), 404


if __name__ == '__main__':
    app.run(debug=True)
