# 7 CRUD con Flask, SQLite y Bootstrap

Ejemplos educativos, independientes, con datos ficticios precargados. No requieren API, servidor de base de datos ni conexión a internet para los estilos. Bootstrap 5.3.6 CSS se incluye en cada carpeta.

## Ejecutar (Windows CMD)

Desde la carpeta Ejemplos-crud:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd 01_Crud_simple
python app.py
```

Abre http://127.0.0.1:5000/ en el navegador. Detén con Ctrl+C antes de iniciar otro ejemplo. Para cambiar, ejecuta `cd ..`, luego `cd 02_Crud_relacionado` y `python app.py`. Todos usan el mismo puerto; ejecuta uno a la vez. La instalación inicial de Flask requiere internet si no está instalado.

## Orden de estudio

| Carpeta | Ejemplo | Conceptos |
|---|---|---|
| 01_Crud_simple | Productos | INSERT, SELECT, UPDATE, DELETE |
| 02_Crud_relacionado | Docentes y estudiantes | FK 1:N, JOIN, select HTML y restricción de borrado |
| 03_Crud_buscador | Libros | request.args, LIKE y parámetros SQL |
| 04_Crud_atributos | Eventos | date, time, textarea, select, checkbox, decimal |
| 05_Crud_filtros | Tareas | Filtros combinados por estado y prioridad |
| 06_Crud_paginacion | Clientes | COUNT, LIMIT, OFFSET, 5 registros por página |
| 07_Crud_calculos | Ventas | cantidad x precio y SUM, sin almacenar el importe redundante |

## Estructura de cada proyecto

- `app.py`: rutas Flask, lectura de formularios, validación y redirecciones.
- `modelo.py`: conexión SQLite y consultas SQL parametrizadas.
- `templates/index.html`: formulario de alta/edición y tabla Jinja2.
- `static/bootstrap.min.css`: Bootstrap local.
- Archivo `.db`: base SQLite real con registros de prueba.

## Cómo funciona

`GET /` lista; `POST /crear` inserta; `GET /editar/<id>` carga el formulario, `POST /editar/<id>` actualiza; `POST /eliminar/<id>` elimina. El ejemplo relacionado usa rutas separadas para docentes y estudiantes. Los formularios HTML nativos usan GET y POST, por eso no se necesita JavaScript para PUT o DELETE. Después de guardar se redirige a la lista con `redirect(url_for('inicio'))`.

Los cambios persisten al cerrar Flask. Si borras la base, `python app.py` recrea la estructura vacía; para recuperar los datos iniciales, extrae de nuevo el archivo `.db` original del ZIP. No se sobrescriben los registros al reiniciar. Las bases se abren junto a `modelo.py` independientemente de la carpeta de ejecución.

## Alcance

Diseñado para aprendizaje local. Las validaciones son básicas, los formularios no incluyen autenticación ni protección CSRF y se usa `debug=True` y una clave de sesión de ejemplo. No publicar tal cual en producción. Los importes usan REAL como ejercicio; para contabilidad real conviene usar centavos enteros o una estrategia decimal exacta. Las fechas y horas se guardan como texto ISO y los booleanos como 0/1. LIKE de SQLite no garantiza equivalencia de acentos ni mayúsculas Unicode. Bootstrap está bajo licencia MIT (ver LICENSE-BOOTSTRAP.txt).
