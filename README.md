# 📝 Gestor de Tareas en Terminal (Python)

Este proyecto es una aplicación de lista de tareas (**To-Do List**) diseñada para ejecutarse directamente en la terminal. Desarrollada en Python, combina simplicidad y funcionalidad, permitiendo gestionar tus pendientes de manera eficiente con persistencia de datos en formato JSON.

---

## ✨ Características Principales

*   **Persistencia en JSON:** Tus tareas se guardan automáticamente en un archivo `tareas.json`.
*   **CRUD Completo:** Crea, lee, actualiza y elimina tareas con facilidad.
*   **Gestión Intuitiva:** Acceso a tareas mediante índices simplificados (1, 2, 3...) en lugar de IDs complejos.
*   **Flujo de Trabajo Enfocado:** Implementa la finalización de tareas en orden cronológico para mantener el contexto.
*   **Eliminación Avanzada:** Soporte para borrar múltiples tareas pendientes mediante **rangos** (ej. `1-3`) o **selección múltiple** (ej. `1,3,5`).
*   **Limpieza de Estado:** Funciones rápidas para borrar masivamente todas las tareas terminadas.

---

## 🚀 Requisitos

*   Tener instalado **Python 3.x**.

---

## 💻 Instalación y Uso

1.  **Clona el repositorio:**
    ```bash
    git clone [https://github.com/tu-usuario/tu-repositorio.git](https://github.com/tu-usuario/tu-repositorio.git)
    cd tu-repositorio
    ```

2.  **Ejecuta el programa:**
    ```bash
    python todo.py
    ```

---

## 📋 Menú de Opciones

Al ejecutar el programa, verás el siguiente menú interactivo:

*   **[1] Crear tarea:** Añade un nuevo pendiente.
*   **[2] Ver tareas:** Consulta el listado general con sus estados y fechas.
*   **[3] Actualizar tarea:** Modifica la descripción de una tarea existente.
*   **[4] Completar tarea:** Marca tareas como finalizadas (requiere orden cronológico).
*   **[5] Eliminar tarea:** Elimina un elemento específico.
*   **[6] Eliminar pendientes:** Borrado masivo usando `todas`, `1-3` (rango) o `1,3` (selección).
*   **[7] Borrar terminadas:** Limpia el archivo de todas las tareas completadas.
*   **[8] Salir:** Cierra la aplicación de forma segura.

---

## 🛠️ Tecnologías Utilizadas

*   **Python:** Lenguaje principal.
*   **JSON:** Formato para almacenamiento local.
*   **Librerías estándar:** `os`, `time`, `json`, `datetime`.

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo `LICENSE` para más detalles.
