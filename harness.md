# To-Do Web App
Una versión web de nuestra aplicación de lista de tareas (To-Do) que originalmente funcionaba en consola. Permite a los usuarios crear, leer, actualizar y borrar tareas directamente desde el navegador de forma sencilla e intuitiva.

## Stack
- Lenguaje: Python (Backend) y HTML/CSS/JavaScript (Frontend)
- Framework / runtime: Flask (o FastAPI)
- Base de datos: SQLite (ideal para desarrollo rápido) o PostgreSQL
- Tests: Pytest

## Comandos
- `flask run` — arranca el servidor en local (modo desarrollo)
- `pytest` — ejecuta los tests (deben pasar antes de cada commit)
- `flake8` / `black .` — revisa y formatea el estilo de código (antes de cada PR)
- `pip freeze > requirements.txt` — guarda y actualiza las dependencias para el entorno de producción

## Estructura del proyecto
- `app.py` (o `main.py`) — Archivo principal que inicializa el servidor y define las rutas.
- `templates/` — Contiene los archivos HTML de la interfaz de usuario.
- `static/` — Contiene los archivos estáticos (CSS, scripts de JavaScript de la vista, imágenes).
- `tests/` — Contiene todas las pruebas unitarias y de integración.

## Convenciones
- Estilo de nombres: `snake_case` para variables y funciones en Python; `camelCase` para variables en JavaScript.
- Dónde van los tests: En la carpeta `tests/`, cada archivo de prueba debe empezar con `test_` (ej. `test_app.py`).
- Manejo de errores: Capturar excepciones en las rutas y devolver códigos de estado HTTP adecuados (400, 404, 500) junto con mensajes claros para el usuario o plantillas de error dedicadas.
- Patrón a seguir: Validar siempre los datos de entrada de los formularios web antes de interactuar con la base de datos para evitar inyecciones.

## No hagas
- No instalar dependencias nuevas sin avisar o justificar su uso.
- No tocar la lógica base que ya migramos de la versión de consola a menos que sea estrictamente necesario para su adaptación web.
- No subir archivos `.env`, la base de datos local (`.sqlite` / `.db`), o carpetas `__pycache__/` al repositorio (asegurar que estén en el `.gitignore`).
- No usar variables globales para almacenar el estado de las tareas; todo debe persistir en la base de datos.

## Flujo de trabajo
- Antes de una tarea no trivial, propón un plan y espera mi OK.
- Una tarea a la vez; al terminar, dime qué cambiaste para que lo revise.
- Si no estás seguro al 80%, pregunta. No inventes.

## Documentación
- Referencias a más reglas, contexto, documentación de las APIs usadas y especificaciones de la interfaz gráfica irán aquí.