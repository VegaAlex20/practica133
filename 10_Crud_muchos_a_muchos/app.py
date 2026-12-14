from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3
import modelo

app = Flask(__name__)
app.secret_key = 'solo-practica-local'


def mostrar(tipo=None, edicion=None):
    return render_template('index.html', titulo='Inscripciones a materias',
        estudiantes=modelo.listar_entidad('estudiantes'),
        materias=modelo.listar_entidad('materias'),
        inscripciones=modelo.listar_inscripciones(), tipo=tipo, edicion=edicion)


@app.route('/')
def inicio():
    return mostrar()


def validar_tipo(tipo):
    if tipo not in modelo.TABLAS:
        abort(404)


def nombre_formulario():
    nombre = request.form['nombre'].strip()
    if not nombre:
        raise ValueError('Nombre obligatorio.')
    return nombre


@app.route('/entidad/<tipo>/crear', methods=['POST'])
def crear_entidad(tipo):
    validar_tipo(tipo)
    try:
        modelo.guardar_entidad(tipo, nombre_formulario())
        flash('Registro creado.', 'success')
    except (ValueError, KeyError, sqlite3.IntegrityError) as error:
        flash(str(error), 'danger')
    return redirect(url_for('inicio'))


@app.route('/entidad/<tipo>/editar/<int:id>', methods=['GET', 'POST'])
def editar_entidad(tipo, id):
    validar_tipo(tipo)
    registro = modelo.obtener_entidad(tipo, id)
    if registro is None:
        abort(404)
    if request.method == 'POST':
        try:
            modelo.guardar_entidad(tipo, nombre_formulario(), id)
            flash('Registro actualizado.', 'success')
            return redirect(url_for('inicio'))
        except (ValueError, KeyError, sqlite3.IntegrityError) as error:
            flash(str(error), 'danger')
    return mostrar(tipo, registro)


@app.route('/entidad/<tipo>/eliminar/<int:id>', methods=['POST'])
def eliminar_entidad(tipo, id):
    validar_tipo(tipo)
    if not modelo.eliminar_entidad(tipo, id):
        abort(404)
    flash('Registro e inscripciones asociadas eliminados.', 'success')
    return redirect(url_for('inicio'))


def datos_inscripcion():
    gestion = request.form['gestion'].strip()
    if not gestion:
        raise ValueError('Gestión obligatoria.')
    return int(request.form['estudiante_id']), int(request.form['materia_id']), gestion


@app.route('/inscribir', methods=['POST'])
def inscribir():
    try:
        modelo.guardar_inscripcion(datos_inscripcion())
        flash('Inscripción registrada.', 'success')
    except (ValueError, KeyError, sqlite3.IntegrityError):
        flash('Verifica los datos: no se permiten inscripciones repetidas en la misma gestión.', 'danger')
    return redirect(url_for('inicio'))


@app.route('/inscripcion/editar/<int:id>', methods=['GET', 'POST'])
def editar_inscripcion(id):
    registro = modelo.obtener_inscripcion(id)
    if registro is None:
        abort(404)
    if request.method == 'POST':
        try:
            modelo.guardar_inscripcion(datos_inscripcion(), id)
            flash('Inscripción actualizada.', 'success')
            return redirect(url_for('inicio'))
        except (ValueError, KeyError, sqlite3.IntegrityError):
            flash('Datos incorrectos o inscripción repetida.', 'danger')
    return mostrar('inscripciones', registro)


@app.route('/inscripcion/eliminar/<int:id>', methods=['POST'])
def eliminar_inscripcion(id):
    if not modelo.eliminar_inscripcion(id):
        abort(404)
    flash('Inscripción eliminada.', 'success')
    return redirect(url_for('inicio'))


if __name__ == '__main__':
    modelo.crear_tabla()
    app.run(debug=True)
