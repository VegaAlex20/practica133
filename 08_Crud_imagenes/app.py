from flask import Flask, render_template, request, redirect, url_for, flash, abort, send_from_directory
from pathlib import Path
from uuid import uuid4
from werkzeug.utils import secure_filename
import sqlite3
import math
import modelo
from PIL import Image

app = Flask(__name__)
app.secret_key = 'solo-practica-local'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # máximo de la petición: 5 MiB
CARPETA = Path(__file__).resolve().parent / 'static/uploads'
CARPETA.mkdir(parents=True, exist_ok=True)
EXTENSIONES = {'webp', 'png', 'jpg', 'jpeg'}


def guardar_archivo(archivo):
    # request.files recibe archivos de un formulario multipart/form-data.
    nombre_original = secure_filename(archivo.filename)
    extension = Path(nombre_original).suffix.lower().lstrip('.')
    if extension not in EXTENSIONES:
        raise ValueError('Tipo de archivo no permitido.')
    # Comprobar que el contenido sea una imagen real del tipo anunciado.
    try:
        with Image.open(archivo.stream) as img:
            formato = img.format.lower()
            if formato != ('jpeg' if extension == 'jpg' else extension):
                raise ValueError('El contenido no coincide con la extensión.')
            if img.width * img.height > 20_000_000:
                raise ValueError('Imagen demasiado grande.')
            img.verify()
    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError('Imagen inválida.') from error
    finally:
        archivo.stream.seek(0)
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
    precio = float(request.form['precio'])
    if not math.isfinite(precio) or precio < 0:
        raise ValueError('Precio inválido.')
    return nombre, precio


def guardar(registro=None):
    # Primero validamos el formulario y luego gestionamos el archivo opcional.
    nuevo = None
    anterior = registro['imagen'] if registro else None
    original = None
    try:
        datos = datos_formulario()
        archivo = request.files.get('imagen')
        nombre = anterior
        if archivo and archivo.filename:
            nuevo, original = guardar_archivo(archivo)
            nombre = nuevo
        elif request.form.get('quitar'):
            nombre, original = None, None
        valores = (*datos, nombre)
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
    borrar_archivo(registro['imagen'])
    flash('Registro eliminado.', 'success')
    return redirect(url_for('inicio'))


TITULO = 'Catálogo de productos con imágenes'

if __name__ == '__main__':
    modelo.crear_tabla()
    app.run(debug=True)
