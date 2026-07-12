import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')

app = Flask(__name__, 
            template_folder=os.path.join(FRONTEND_DIR, 'templates'),
            static_folder=os.path.join(FRONTEND_DIR, 'static'))
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

def get_db():
    db_path = app.config.get('DATABASE', os.path.join(BASE_DIR, 'tasks.db'))
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descripcion TEXT NOT NULL,
                completada BOOLEAN NOT NULL DEFAULT 0,
                fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()

def get_all_tasks():
    conn = get_db()
    tasks = conn.execute('SELECT * FROM tasks ORDER BY fecha_creacion ASC').fetchall()
    conn.close()
    return tasks

def get_pending_tasks():
    conn = get_db()
    tasks = conn.execute(
        'SELECT * FROM tasks WHERE completada = 0 ORDER BY fecha_creacion ASC'
    ).fetchall()
    conn.close()
    return tasks

def get_task_by_id(task_id):
    conn = get_db()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()
    return task

# ===== API Routes (JSON) =====

@app.route('/api/tasks', methods=['GET'])
def api_get_tasks():
    tasks = get_all_tasks()
    return jsonify([dict(t) for t in tasks])

@app.route('/api/tasks', methods=['POST'])
def api_create_task():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400
    
    descripcion = data.get('descripcion', '').strip()
    if not descripcion:
        return jsonify({'error': 'La descripción no puede estar vacía'}), 400
    
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO tasks (descripcion, completada, fecha_creacion) VALUES (?, 0, ?)',
        (descripcion, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    )
    task_id = cursor.lastrowid
    conn.commit()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()
    return jsonify(dict(task)), 201

@app.route('/api/tasks/<int:task_id>', methods=['PATCH'])
def api_update_task(task_id):
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Tarea no encontrada'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400
    
    nueva_desc = data.get('descripcion', '').strip()
    if not nueva_desc:
        return jsonify({'error': 'La descripción no puede estar vacía'}), 400
    
    conn = get_db()
    conn.execute('UPDATE tasks SET descripcion = ? WHERE id = ?', (nueva_desc, task_id))
    conn.commit()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()
    return jsonify(dict(task))

@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def api_complete_task(task_id):
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Tarea no encontrada'}), 404
    
    if task['completada']:
        return jsonify({'error': 'La tarea ya está completada'}), 400
    
    pending_tasks = get_pending_tasks()
    if pending_tasks and pending_tasks[0]['id'] != task_id:
        oldest = pending_tasks[0]
        return jsonify({
            'error': 'Debe completar las tareas en orden cronológico',
            'oldest_pending_id': oldest['id'],
            'oldest_pending_desc': oldest['descripcion']
        }), 400
    
    conn = get_db()
    conn.execute('UPDATE tasks SET completada = 1 WHERE id = ?', (task_id,))
    conn.commit()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()
    return jsonify(dict(task))

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def api_delete_task(task_id):
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Tarea no encontrada'}), 404
    
    conn = get_db()
    conn.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'task_id': task_id})

@app.route('/api/tasks/<int:task_id>/delete', methods=['POST'])
def api_delete_task_post(task_id):
    return api_delete_task(task_id)

@app.route('/api/tasks/delete-completed', methods=['POST'])
def api_delete_completed():
    conn = get_db()
    cursor = conn.execute('DELETE FROM tasks WHERE completada = 1')
    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    return jsonify({'success': True, 'deleted_count': deleted_count})

@app.route('/api/tasks/delete-pending', methods=['POST'])
def api_delete_pending():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400
    
    selection = data.get('selection', '').strip()
    pending_tasks = get_pending_tasks()
    
    if not pending_tasks:
        return jsonify({'error': 'No hay tareas pendientes para eliminar'}), 400
    
    ids_to_delete = set()
    
    try:
        if selection.lower() == 'todas':
            ids_to_delete = {t['id'] for t in pending_tasks}
        elif '-' in selection:
            start, end = map(int, selection.split('-'))
            for i in range(start - 1, end):
                if 0 <= i < len(pending_tasks):
                    ids_to_delete.add(pending_tasks[i]['id'])
        elif ',' in selection:
            indices = map(int, selection.split(','))
            for i in indices:
                if 1 <= i <= len(pending_tasks):
                    ids_to_delete.add(pending_tasks[i - 1]['id'])
        else:
            idx = int(selection)
            if 1 <= idx <= len(pending_tasks):
                ids_to_delete.add(pending_tasks[idx - 1]['id'])
    except ValueError:
        return jsonify({'error': 'Formato inválido. Use "todas", "1,3" o "1-3"'}), 400
    
    if ids_to_delete:
        placeholders = ','.join('?' * len(ids_to_delete))
        conn = get_db()
        conn.execute(f'DELETE FROM tasks WHERE id IN ({placeholders})', list(ids_to_delete))
        conn.commit()
        deleted_count = len(ids_to_delete)
        conn.close()
    else:
        deleted_count = 0
    
    return jsonify({'success': True, 'deleted_count': deleted_count})

# ===== Template Routes (HTML forms) =====

@app.route('/')
def index():
    tasks = get_all_tasks()
    return render_template('index.html', tasks=tasks)

@app.route('/tasks', methods=['POST'])
def create_task():
    descripcion = request.form.get('descripcion', '').strip()
    if not descripcion:
        flash('La descripción no puede estar vacía', 'error')
        return redirect(url_for('index'))
    
    conn = get_db()
    conn.execute(
        'INSERT INTO tasks (descripcion, completada, fecha_creacion) VALUES (?, 0, ?)',
        (descripcion, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    )
    conn.commit()
    conn.close()
    flash('Tarea creada con éxito', 'success')
    return redirect(url_for('index'))

@app.route('/tasks/<int:task_id>/update', methods=['POST'])
def update_task(task_id):
    task = get_task_by_id(task_id)
    if not task:
        flash('Tarea no encontrada', 'error')
        return redirect(url_for('index'))
    
    nueva_desc = request.form.get('descripcion', '').strip()
    if not nueva_desc:
        flash('La descripción no puede estar vacía', 'error')
        return redirect(url_for('index'))
    
    conn = get_db()
    conn.execute('UPDATE tasks SET descripcion = ? WHERE id = ?', (nueva_desc, task_id))
    conn.commit()
    conn.close()
    flash('Descripción actualizada', 'success')
    return redirect(url_for('index'))

@app.route('/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    task = get_task_by_id(task_id)
    if not task:
        flash('Tarea no encontrada', 'error')
        return redirect(url_for('index'))
    
    if task['completada']:
        flash('La tarea ya está completada', 'error')
        return redirect(url_for('index'))
    
    pending_tasks = get_pending_tasks()
    if pending_tasks and pending_tasks[0]['id'] != task_id:
        oldest = pending_tasks[0]
        flash(f'Debe completar primero la tarea #{oldest["id"]} ("{oldest["descripcion"]}")', 'error')
        return redirect(url_for('index'))
    
    conn = get_db()
    conn.execute('UPDATE tasks SET completada = 1 WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    flash('Tarea marcada como completada', 'success')
    return redirect(url_for('index'))

@app.route('/tasks/<int:task_id>/delete', methods=['POST'])
def delete_task(task_id):
    task = get_task_by_id(task_id)
    if not task:
        flash('Tarea no encontrada', 'error')
        return redirect(url_for('index'))
    
    conn = get_db()
    conn.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    flash('Tarea eliminada', 'success')
    return redirect(url_for('index'))

@app.route('/tasks/delete-completed', methods=['POST'])
def delete_completed():
    conn = get_db()
    cursor = conn.execute('DELETE FROM tasks WHERE completada = 1')
    conn.commit()
    conn.close()
    flash(f'Se han eliminado {cursor.rowcount} tareas completadas', 'success')
    return redirect(url_for('index'))

@app.route('/tasks/delete-pending', methods=['POST'])
def delete_pending():
    selection = request.form.get('selection', '').strip()
    pending_tasks = get_pending_tasks()
    
    if not pending_tasks:
        flash('No hay tareas pendientes para eliminar', 'error')
        return redirect(url_for('index'))
    
    ids_to_delete = set()
    
    try:
        if selection.lower() == 'todas':
            ids_to_delete = {t['id'] for t in pending_tasks}
        elif '-' in selection:
            start, end = map(int, selection.split('-'))
            for i in range(start - 1, end):
                if 0 <= i < len(pending_tasks):
                    ids_to_delete.add(pending_tasks[i]['id'])
        elif ',' in selection:
            indices = map(int, selection.split(','))
            for i in indices:
                if 1 <= i <= len(pending_tasks):
                    ids_to_delete.add(pending_tasks[i - 1]['id'])
        else:
            idx = int(selection)
            if 1 <= idx <= len(pending_tasks):
                ids_to_delete.add(pending_tasks[idx - 1]['id'])
    except ValueError:
        flash('Formato inválido. Use "todas", "1,3" o "1-3"', 'error')
        return redirect(url_for('index'))
    
    if ids_to_delete:
        placeholders = ','.join('?' * len(ids_to_delete))
        conn = get_db()
        conn.execute(f'DELETE FROM tasks WHERE id IN ({placeholders})', list(ids_to_delete))
        conn.commit()
        deleted_count = len(ids_to_delete)
        conn.close()
    else:
        deleted_count = 0
    
    flash(f'Se han eliminado {deleted_count} tareas pendientes', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)