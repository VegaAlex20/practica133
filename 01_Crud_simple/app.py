from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3
import math
import modelo

app = Flask(__name__)
app.secret_key = 'solo-practica-local'


def datos_formulario():
    # request.form recibe datos del formulario HTML, no JSON.
    nombre = request.form['nombre'].strip()
    precio = float(request.form['precio'])
    stock = int(request.form['stock'])
    if not nombre or not math.isfinite(precio) or precio < 0 or stock < 0:
        raise ValueError('Verifica el nombre, precio y stock.')
    return nombre, precio, stock


def mostrar(edicion=None):
    return render_template('index.html', registros=modelo.listar(), edicion=edicion)


@app.route('/')
def inicio():
    return mostrar()


@app.route('/crear', methods=['POST'])
def crear():
    try:
        modelo.crear(datos_formulario())
        flash('Producto registrado correctamente.', 'success')
    except (ValueError, KeyError, sqlite3.IntegrityError) as error:
        flash(f'No se pudo registrar: {error}', 'danger')
    return redirect(url_for('inicio'))


@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    registro = modelo.obtener(id)
    if registro is None:
        abort(404)
    if request.method == 'POST':
        try:
            modelo.actualizar(id, datos_formulario())
            flash('Cambios guardados.', 'success')
            return redirect(url_for('inicio'))
        except (ValueError, KeyError, sqlite3.IntegrityError) as error:
            flash(f'No se pudo actualizar: {error}', 'danger')
    return mostrar(registro)


@app.route('/eliminar/<int:id>', methods=['POST'])
def eliminar(id):
    if modelo.eliminar(id) == 0:
        abort(404)
    flash('Registro eliminado.', 'success')
    return redirect(url_for('inicio'))


if __name__ == '__main__':
    modelo.crear_tabla()
    app.run(debug=True)
