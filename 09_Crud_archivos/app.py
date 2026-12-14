from flask import Flask, render_template, request, redirect, url_for, flash, abort, send_from_directory
from pathlib import Path
from uuid import uuid4
from werkzeug.utils import secure_filename
import sqlite3
import math
import modelo

app = Flask(__name__)
app.secret_key = 'solo-practica-local'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # máximo de la petición: 5 MiB
CARPETA = Path(__file__).resolve().parent / 'uploads'
CARPETA.mkdir(parents=True, exist_ok=True)
EXTENSIONES = {'pdf', 'csv', 'txt'}


def guardar_archivo(archivo):
    # request.files recibe archivos de un formulario multipart/form-data.
    nombre_original = secure_filename(archivo.filename)
    extension = Path(nombre_original).suffix.lower().lstrip('.')
    if extension not in EXTENSIONES:
        raise ValueError('Tipo de archivo no permitido.')
    # UUID evita colisiones; nunca usamos rutas enviadas por el usuario.
    nombre = f'{uuid4().hex}.{extension}'
    try:
        archivo.save(CARPETA / nombre)
    except OSError:
        (CARPETA / nombre).unlink(missing_ok=True)
        raise
    return nombre, nombre_original


def borrar_archivo(nombre):
    if nombre:
        (CARPETA / nombre).unlink(missing_ok=True)


def mostrar(edicion=None):
    return render_template('index.html', titulo=TITULO, registros=modelo.listar(), edicion=edicion)


@app.route('/')
def inicio():
    return mostrar()


def datos_formulario():
    nombre = request.form['nombre'].strip()
    if not nombre:
        raise ValueError('El nombre es obligatorio.')
    return nombre, request.form['descripcion'].strip()


def guardar(registro=None):
    # Primero validamos el formulario y luego gestionamos el archivo opcional.
    nuevo = None
    anterior = registro['archivo'] if registro else None
    original = registro['nombre_original'] if registro else None
    try:
        datos = datos_formulario()
        archivo = request.files.get('archivo')
        nombre = anterior
        if archivo and archivo.filename:
            nuevo, original = guardar_archivo(archivo)
            nombre = nuevo
        elif request.form.get('quitar'):
            nombre, original = None, None
        valores = (*datos, nombre, original)
        if registro:
            modelo.actualizar(registro['id'], valores)
        else:
            modelo.crear(valores)
    except (ValueError, KeyError, sqlite3.Error, OSError) as error:
        borrar_archivo(nuevo)
        flash(f'No se pudo guardar: {error}', 'danger')
        return False
    # Borrar el archivo anterior solo después de guardar los cambios en SQLite.
    if anterior and anterior != nombre:
        borrar_archivo(anterior)
    flash('Registro guardado.', 'success')
    return True


@app.route('/crear', methods=['POST'])
def crear():
    guardar()
    return redirect(url_for('inicio'))


@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    registro = modelo.obtener(id)
    if registro is None:
        abort(404)
    if request.method == 'POST' and guardar(registro):
        return redirect(url_for('inicio'))
    return mostrar(registro)


@app.route('/eliminar/<int:id>', methods=['POST'])
def eliminar(id):
    registro = modelo.obtener(id)
    if registro is None:
        abort(404)
    modelo.eliminar(id)
    borrar_archivo(registro['archivo'])
    flash('Registro eliminado.', 'success')
    return redirect(url_for('inicio'))


@app.route('/descargar/<int:id>')
def descargar(id):
    registro = modelo.obtener(id)
    if not registro or not registro['archivo']:
        abort(404)
    return send_from_directory(CARPETA, registro['archivo'], as_attachment=True,
                               download_name=registro['nombre_original'])


TITULO = 'Gestor de documentos adjuntos'

if __name__ == '__main__':
    modelo.crear_tabla()
    app.run(debug=True)
