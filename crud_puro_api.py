from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

url = "https://jsonplaceholder.typicode.com"


@app.route('/')
def inicio():
    return "APIs externas"


# GET - Listar usuarios
@app.route('/usuarios')
def listado():
    respuesta = requests.get(f"{url}/users", timeout=10)
    datos = respuesta.json()
    return jsonify(datos), respuesta.status_code


# GET - Buscar usuario por ID
@app.route('/usuarios/<int:id>')
def listado_id(id):
    respuesta = requests.get(f"{url}/users/{id}", timeout=10)
    datos = respuesta.json()
    return jsonify(datos), respuesta.status_code


# POST - Crear usuario
@app.route('/usuarios', methods=['POST'])
def crear():
    datos = request.get_json()

    respuesta = requests.post(
        f"{url}/users", json=datos, timeout=10
    )

    return jsonify(respuesta.json()), respuesta.status_code


# PUT - Actualizar usuario
@app.route('/usuarios/<int:id>', methods=['PUT'])
def actualizar(id):
    datos = request.get_json()

    respuesta = requests.put(
        f"{url}/users/{id}", json=datos, timeout=10
    )

    return jsonify(respuesta.json()), respuesta.status_code


# DELETE - Eliminar usuario
@app.route('/usuarios/<int:id>', methods=['DELETE'])
def eliminar(id):
    respuesta = requests.delete(
        f"{url}/users/{id}", timeout=10
    )

    return jsonify(respuesta.json()), respuesta.status_code


if __name__ == '__main__':
    app.run(debug=True)
