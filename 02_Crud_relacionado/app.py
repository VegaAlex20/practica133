from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3
import modelo

app = Flask(__name__)
app.secret_key = 'solo-practica-local'


def mostrar(docente=None, estudiante=None):
    return render_template('index.html', docentes=modelo.listar_docentes(),
                           estudiantes=modelo.listar_estudiantes(),
                           docente=docente, estudiante=estudiante)


def datos_docente():
    nombre = request.form['nombre'].strip()
    materia = request.form['materia'].strip()
    if not nombre or not materia:
        raise ValueError('Completa nombre y materia.')
    return nombre, materia


def datos_estudiante():
    nombre = request.form['nombre'].strip()
    semestre = int(request.form['semestre'])
    docente_id = int(request.form['docente_id'])
    if not nombre or not 1 <= semestre <= 10:
        raise ValueError('Completa nombre y semestre válido.')
    return nombre, semestre, docente_id


@app.route('/')
def inicio():
    return mostrar()


@app.route('/docentes/crear', methods=['POST'])
def crear_docente():
    try:
        modelo.crear_docente(*datos_docente())
        flash('Docente registrado.', 'success')
    except (ValueError, KeyError, sqlite3.IntegrityError) as error:
        flash(f'No se pudo registrar: {error}', 'danger')
    return redirect(url_for('inicio'))


@app.route('/docentes/editar/<int:id>', methods=['GET', 'POST'])
def editar_docente(id):
    docente = modelo.obtener_docente(id)
    if docente is None:
        abort(404)
    if request.method == 'POST':
        try:
            modelo.actualizar_docente(id, *datos_docente())
            flash('Docente actualizado.', 'success')
            return redirect(url_for('inicio'))
        except (ValueError, KeyError, sqlite3.IntegrityError) as error:
            flash(f'No se pudo actualizar: {error}', 'danger')
    return mostrar(docente=docente)


@app.route('/docentes/eliminar/<int:id>', methods=['POST'])
def eliminar_docente(id):
    try:
        if modelo.eliminar_docente(id) == 0:
            abort(404)
        flash('Docente eliminado.', 'success')
    except sqlite3.IntegrityError:
        flash('No puedes eliminar un docente con estudiantes asignados. Reasígnalos primero.', 'warning')
    return redirect(url_for('inicio'))


@app.route('/estudiantes/crear', methods=['POST'])
def crear_estudiante():
    try:
        modelo.crear_estudiante(*datos_estudiante())
        flash('Estudiante registrado.', 'success')
    except (ValueError, KeyError, sqlite3.IntegrityError) as error:
        flash(f'No se pudo registrar: {error}', 'danger')
    return redirect(url_for('inicio'))


@app.route('/estudiantes/editar/<int:id>', methods=['GET', 'POST'])
def editar_estudiante(id):
    estudiante = modelo.obtener_estudiante(id)
    if estudiante is None:
        abort(404)
    if request.method == 'POST':
        try:
            modelo.actualizar_estudiante(id, *datos_estudiante())
            flash('Estudiante actualizado.', 'success')
            return redirect(url_for('inicio'))
        except (ValueError, KeyError, sqlite3.IntegrityError) as error:
            flash(f'No se pudo actualizar: {error}', 'danger')
    return mostrar(estudiante=estudiante)


@app.route('/estudiantes/eliminar/<int:id>', methods=['POST'])
def eliminar_estudiante(id):
    if modelo.eliminar_estudiante(id) == 0:
        abort(404)
    flash('Estudiante eliminado.', 'success')
    return redirect(url_for('inicio'))


if __name__ == '__main__':
    modelo.crear_tabla()
    app.run(debug=True)
