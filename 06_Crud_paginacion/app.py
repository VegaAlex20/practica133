from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3
import math
import modelo

app = Flask(__name__)
app.secret_key = 'solo-practica-local'


def datos_formulario():
    # request.form recibe datos del formulario HTML, no JSON.
    nombre = request.form['nombre'].strip()
    correo = request.form['correo'].strip()
    telefono = request.form['telefono'].strip()
    ciudad = request.form['ciudad'].strip()
    if not nombre or '@' not in correo or not telefono or not ciudad:
        raise ValueError('Completa los datos del cliente.')
    return nombre, correo, telefono, ciudad


def mostrar(edicion=None):
    por_pagina = 5
    total = modelo.contar()
    paginas = max(1, (total + por_pagina - 1) // por_pagina)
    pagina = min(max(request.args.get('pagina', 1, type=int), 1), paginas)
    desplazamiento = (pagina - 1) * por_pagina
    return render_template('index.html', registros=modelo.listar_pagina(por_pagina, desplazamiento), pagina=pagina, paginas=paginas, total=total, edicion=edicion)


@app.route('/')
def inicio():
    return mostrar()


@app.route('/crear', methods=['POST'])
def crear():
    try:
        modelo.crear(datos_formulario())
        flash('Cliente registrado correctamente.', 'success')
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
