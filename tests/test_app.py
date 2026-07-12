import pytest
import json
import tempfile
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from app import app, init_db, get_all_tasks, get_pending_tasks, get_task_by_id, get_db

@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    app.config['DATABASE'] = db_path
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret'
    
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client
    
    # Close all connections before removing file
    import sqlite3
    try:
        conn = sqlite3.connect(db_path)
        conn.close()
    except:
        pass
    try:
        os.close(db_fd)
    except:
        pass
    try:
        os.unlink(db_path)
    except:
        pass

@pytest.fixture
def sample_tasks(client):
    """Create sample tasks for testing."""
    with app.app_context():
        from app import get_db
        db = get_db()
        db.execute(
            'INSERT INTO tasks (descripcion, completada, fecha_creacion) VALUES (?, 0, ?)',
            ('Tarea 1', '2024-01-01 10:00:00')
        )
        db.execute(
            'INSERT INTO tasks (descripcion, completada, fecha_creacion) VALUES (?, 0, ?)',
            ('Tarea 2', '2024-01-01 11:00:00')
        )
        db.execute(
            'INSERT INTO tasks (descripcion, completada, fecha_creacion) VALUES (?, 1, ?)',
            ('Tarea 3 completada', '2024-01-01 12:00:00')
        )
        db.commit()
    return [1, 2, 3]


class TestGetTasks:
    def test_get_all_tasks_empty(self, client):
        with app.app_context():
            tasks = get_all_tasks()
            assert tasks == []

    def test_get_all_tasks(self, client, sample_tasks):
        with app.app_context():
            tasks = get_all_tasks()
            assert len(tasks) == 3
            assert tasks[0]['descripcion'] == 'Tarea 1'
            assert tasks[1]['descripcion'] == 'Tarea 2'
            assert tasks[2]['descripcion'] == 'Tarea 3 completada'

    def test_get_pending_tasks(self, client, sample_tasks):
        with app.app_context():
            pending = get_pending_tasks()
            assert len(pending) == 2
            assert all(not t['completada'] for t in pending)

    def test_get_task_by_id(self, client, sample_tasks):
        with app.app_context():
            task = get_task_by_id(1)
            assert task is not None
            assert task['descripcion'] == 'Tarea 1'

    def test_get_task_by_id_not_found(self, client):
        with app.app_context():
            task = get_task_by_id(999)
            assert task is None


class TestCreateTask:
    def test_create_task_api(self, client):
        response = client.post('/api/tasks', 
            data=json.dumps({'descripcion': 'Nueva tarea'}),
            content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['descripcion'] == 'Nueva tarea'
        assert data['completada'] == 0

    def test_create_task_empty_description(self, client):
        response = client.post('/api/tasks',
            data=json.dumps({'descripcion': ''}),
            content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_create_task_no_json(self, client):
        response = client.post('/api/tasks',
            data='not json',
            content_type='text/plain')
        # Flask returns 415 for unsupported media type
        assert response.status_code in (400, 415)


class TestUpdateTask:
    def test_update_task_api(self, client, sample_tasks):
        response = client.patch('/api/tasks/1',
            data=json.dumps({'descripcion': 'Tarea actualizada'}),
            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['descripcion'] == 'Tarea actualizada'

    def test_update_task_not_found(self, client):
        response = client.patch('/api/tasks/999',
            data=json.dumps({'descripcion': 'No existe'}),
            content_type='application/json')
        assert response.status_code == 404

    def test_update_task_empty_description(self, client, sample_tasks):
        response = client.patch('/api/tasks/1',
            data=json.dumps({'descripcion': ''}),
            content_type='application/json')
        assert response.status_code == 400


class TestCompleteTask:
    def test_complete_task_api(self, client, sample_tasks):
        response = client.post('/api/tasks/1/complete')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['completada'] == 1

    def test_complete_already_completed(self, client, sample_tasks):
        response = client.post('/api/tasks/3/complete')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_complete_out_of_order(self, client, sample_tasks):
        response = client.post('/api/tasks/2/complete')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['oldest_pending_id'] == 1


class TestDeleteTask:
    def test_delete_task_api(self, client, sample_tasks):
        response = client.delete('/api/tasks/1')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_delete_task_not_found(self, client):
        response = client.delete('/api/tasks/999')
        assert response.status_code == 404


class TestDeleteCompleted:
    def test_delete_completed_api(self, client, sample_tasks):
        response = client.post('/api/tasks/delete-completed')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['deleted_count'] == 1

    def test_delete_completed_none(self, client):
        with app.app_context():
            from app import get_db
            db = get_db()
            db.execute('DELETE FROM tasks WHERE completada = 1')
            db.commit()
        
        response = client.post('/api/tasks/delete-completed')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['deleted_count'] == 0


class TestDeletePending:
    def test_delete_pending_all(self, client, sample_tasks):
        response = client.post('/api/tasks/delete-pending',
            data=json.dumps({'selection': 'todas'}),
            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['deleted_count'] == 2

    def test_delete_pending_range(self, client, sample_tasks):
        with app.app_context():
            from app import get_db
            db = get_db()
            db.execute('INSERT INTO tasks (descripcion, completada, fecha_creacion) VALUES (?, 0, ?)', ('Tarea 4', '2024-01-01 13:00:00'))
            db.commit()
        
        response = client.post('/api/tasks/delete-pending',
            data=json.dumps({'selection': '1-2'}),
            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['deleted_count'] == 2

    def test_delete_pending_selection(self, client, sample_tasks):
        # Only 2 pending tasks exist (IDs 1 and 2), selection '1,3' only matches index 1
        response = client.post('/api/tasks/delete-pending',
            data=json.dumps({'selection': '1,2'}),
            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['deleted_count'] == 2


class TestTemplateRoutes:
    def test_index_page(self, client):
        response = client.get('/')
        assert response.status_code == 200
        assert b'Gestor de Tareas' in response.data

    def test_create_task_form(self, client):
        response = client.post('/tasks', data={'descripcion': 'Tarea desde formulario'})
        assert response.status_code == 302
        with app.app_context():
            tasks = get_all_tasks()
            assert len(tasks) == 1
            assert tasks[0]['descripcion'] == 'Tarea desde formulario'

    def test_create_task_form_empty(self, client):
        response = client.post('/tasks', data={'descripcion': ''})
        assert response.status_code == 302

    def test_update_task_form(self, client, sample_tasks):
        response = client.post('/tasks/1/update', data={'descripcion': 'Actualizada'})
        assert response.status_code == 302

    def test_complete_task_form(self, client, sample_tasks):
        response = client.post('/tasks/1/complete')
        assert response.status_code == 302
        with app.app_context():
            task = get_task_by_id(1)
            assert task['completada'] == 1

    def test_complete_task_form_out_of_order(self, client, sample_tasks):
        response = client.post('/tasks/2/complete')
        assert response.status_code == 302
        with app.app_context():
            task = get_task_by_id(2)
            assert task['completada'] == 0

    def test_delete_task_form(self, client, sample_tasks):
        response = client.post('/tasks/1/delete')
        assert response.status_code == 302
        with app.app_context():
            task = get_task_by_id(1)
            assert task is None

    def test_delete_completed_form(self, client, sample_tasks):
        response = client.post('/tasks/delete-completed')
        assert response.status_code == 302
        with app.app_context():
            tasks = get_all_tasks()
            assert len(tasks) == 2

    def test_delete_pending_form(self, client, sample_tasks):
        response = client.post('/tasks/delete-pending', data={'selection': 'todas'})
        assert response.status_code == 302
        with app.app_context():
            tasks = get_all_tasks()
            assert len(tasks) == 1
            assert tasks[0]['completada'] == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])