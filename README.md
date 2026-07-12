# To-Do Web App

Una versión web de nuestra aplicación de lista de tareas (To-Do) que originalmente funcionaba en consola. Permite a los usuarios crear, leer, actualizar y borrar tareas directamente desde el navegador de forma sencilla e intuitiva.

## Stack

- **Lenguaje**: Python (Backend) y HTML/CSS/JavaScript (Frontend)
- **Framework / runtime**: Flask
- **Base de datos**: SQLite
- **Tests**: Pytest

## Estructura del proyecto

```
TO-DO/
├── app.py                 # Archivo principal que inicializa el servidor y define las rutas
├── requirements.txt       # Dependencias de Python
├── .gitignore            # Archivos ignorados por git
├── tasks.db              # Base de datos SQLite (se crea al ejecutar)
├── templates/
│   └── index.html        # Plantilla HTML principal
├── static/
│   ├── style.css         # Estilos CSS
│   └── script.js         # JavaScript del frontend
└── tests/
    └── test_app.py       # Pruebas unitarias y de integración
```

## Comandos

```bash
# Instalar dependencias
pip install -r requirements.txt

# Arranca el servidor en local (modo desarrollo)
flask run
# o
python app.py

# Ejecuta los tests (deben pasar antes de cada commit)
pytest

# Revisa y formatea el estilo de código
flake8
black .

# Guarda y actualiza las dependencias para producción
pip freeze > requirements.txt
```

## Funcionalidades

- **Crear tareas**: Agregar nuevas tareas con descripción
- **Listar tareas**: Ver todas las tareas con estado (pendiente/completada) y fecha de creación
- **Actualizar tareas**: Modificar la descripción de una tarea existente
- **Completar tareas**: Marcar tareas como completadas (respetando orden cronológico)
- **Eliminar tarea individual**: Borrar una tarea específica
- **Eliminar tareas completadas**: Borrado masivo de todas las tareas completadas
- **Eliminar tareas pendientes**: Borrado selectivo por índices (ej. `todas`, `1,3`, `1-3`)

## Reglas de negocio (mantenidas de la versión consola)

1. **Orden cronológico obligatorio**: Solo se puede completar la tarea pendiente más antigua
2. **Índices simplificados**: Las tareas se muestran con índices 1, 2, 3... para el usuario
3. **Validación de entrada**: Descripciones no vacías, formato correcto en selecciones múltiples
4. **Persistencia en SQLite**: Todas las tareas se guardan en base de datos

## API Endpoints

### API REST (JSON)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/tasks` | Listar todas las tareas |
| POST | `/api/tasks` | Crear nueva tarea |
| GET | `/api/tasks/<id>` | Obtener una tarea |
| PATCH | `/api/tasks/<id>` | Actualizar descripción |
| POST | `/api/tasks/<id>/complete` | Completar tarea |
| DELETE | `/api/tasks/<id>` | Eliminar tarea |
| POST | `/api/tasks/delete-completed` | Eliminar completadas |
| POST | `/api/tasks/delete-pending` | Eliminar pendientes (body: `{"selection": "todas|1,3|1-3"}`) |

### Rutas de formulario (HTML)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Página principal |
| POST | `/tasks` | Crear tarea |
| POST | `/tasks/<id>/update` | Actualizar tarea |
| POST | `/tasks/<id>/complete` | Completar tarea |
| POST | `/tasks/<id>/delete` | Eliminar tarea |
| POST | `/tasks/delete-completed` | Eliminar completadas |
| POST | `/tasks/delete-pending` | Eliminar pendientes |

## Modelo de datos

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    descripcion TEXT NOT NULL,
    completada BOOLEAN NOT NULL DEFAULT 0,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

## Convenciones

- **Python**: `snake_case` para variables y funciones
- **JavaScript**: `camelCase` para variables
- **Tests**: En carpeta `tests/`, archivos con prefijo `test_`
- **Errores**: Códigos HTTP apropiados (400, 404, 500) con mensajes claros
- **Validación**: Siempre validar entrada antes de interactuar con la BD

## No hacer

- No instalar dependencias nuevas sin avisar o justificar su uso
- No tocar la lógica base migrada de la versión consola salvo adaptación web
- No subir `.env`, `tasks.db`, `__pycache__/` al repositorio
- No usar variables globales para estado de tareas; todo en BD

## Flujo de trabajo

1. Antes de tarea no trivial, proponer plan y esperar OK
2. Una tarea a la vez; al terminar, comunicar cambios para revisión
3. Si no estás seguro al 80%, preguntar. No inventar.

## Documentación adicional

- `harness.md` - Especificaciones originales del proyecto
- `todo.py` - Versión original en consola (referencia)