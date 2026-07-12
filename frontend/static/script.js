const API_BASE = '/api';

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers
        },
        ...options
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || `Error ${response.status}`);
    }

    return data;
}

function showFlash(message, category = 'success') {
    const container = document.querySelector('.flash-messages') || createFlashContainer();
    const flash = document.createElement('div');
    flash.className = `flash flash-${category}`;
    flash.textContent = message;
    container.appendChild(flash);
    setTimeout(() => flash.remove(), 5000);
}

function createFlashContainer() {
    const container = document.createElement('div');
    container.className = 'flash-messages';
    document.querySelector('.container').insertBefore(container, document.querySelector('.card'));
    return container;
}

function updateStats() {
    const tasks = document.querySelectorAll('.task-item');
    const total = tasks.length;
    const completed = document.querySelectorAll('.task-item.completed').length;
    const pending = total - completed;

    document.getElementById('stat-total').textContent = total;
    document.getElementById('stat-completed').textContent = completed;
    document.getElementById('stat-pending').textContent = pending;
}

function updateTaskIndexes() {
    document.querySelectorAll('.task-item').forEach((item, index) => {
        item.querySelector('.task-index').textContent = `#${index + 1}`;
    });
    updateStats();
}

async function completeTask(taskId) {
    try {
        const data = await apiRequest(`${API_BASE}/tasks/${taskId}/complete`, {
            method: 'POST'
        });
        showFlash('Tarea completada ✅', 'success');
        const taskItem = document.querySelector(`.task-item[data-id="${taskId}"]`);
        if (taskItem) {
            taskItem.classList.add('completed');
            taskItem.querySelector('.task-content').innerHTML = `
                <span class="task-desc">${taskItem.querySelector('.task-desc').textContent}</span>
                <span class="badge completed">✅ Completada</span>
            `;
            updateTaskIndexes();
        }
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

function openEditModal(taskId, currentDesc) {
    document.getElementById('edit-task-id').value = taskId;
    document.getElementById('edit-descripcion').value = currentDesc;
    document.getElementById('edit-modal').classList.add('show');
    document.getElementById('edit-descripcion').focus();
}

function closeEditModal() {
    document.getElementById('edit-modal').classList.remove('show');
    document.getElementById('edit-form').reset();
}

async function handleEditSubmit(event) {
    event.preventDefault();
    const taskId = document.getElementById('edit-task-id').value;
    const descripcion = document.getElementById('edit-descripcion').value.trim();

    if (!descripcion) {
        showFlash('La descripción no puede estar vacía', 'error');
        return;
    }

    try {
        await apiRequest(`${API_BASE}/tasks/${taskId}/update`, {
            method: 'POST',
            body: JSON.stringify({ descripcion })
        });
        showFlash('Tarea actualizada ✏️', 'success');
        const taskItem = document.querySelector(`.task-item[data-id="${taskId}"]`);
        if (taskItem) {
            taskItem.querySelector('.task-desc').textContent = descripcion;
        }
        closeEditModal();
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

async function deleteTask(taskId) {
    if (!confirm('¿Eliminar esta tarea?')) return;

    try {
        await apiRequest(`${API_BASE}/tasks/${taskId}/delete`, {
            method: 'POST'
        });
        showFlash('Tarea eliminada 🗑️', 'success');
        const taskItem = document.querySelector(`.task-item[data-id="${taskId}"]`);
        if (taskItem) {
            taskItem.remove();
            updateTaskIndexes();
        }
        checkEmptyState();
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

async function deletePendingTasks() {
    const selection = document.getElementById('pending-selection').value.trim();
    if (!selection) {
        showFlash('Ingresa una selección (todas, 1,3, 1-3)', 'error');
        return;
    }

    if (!confirm(`¿Eliminar pendientes: ${selection}?`)) return;

    try {
        await apiRequest(`${API_BASE}/tasks/delete-pending`, {
            method: 'POST',
            body: JSON.stringify({ selection })
        });
        showFlash('Tareas pendientes eliminadas 🧹', 'success');
        document.getElementById('pending-selection').value = '';
        location.reload();
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

function checkEmptyState() {
    const container = document.getElementById('tasks-container');
    const tasks = container.querySelectorAll('.task-item');
    if (tasks.length === 0) {
        container.innerHTML = '<p class="empty-state">No hay tareas registradas. ¡Crea tu primera tarea arriba! 🎉</p>';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    updateStats();

    document.getElementById('edit-form').addEventListener('submit', handleEditSubmit);
    document.getElementById('edit-modal').addEventListener('click', (e) => {
        if (e.target.id === 'edit-modal') closeEditModal();
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeEditModal();
    });

    document.getElementById('create-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const descripcion = document.getElementById('descripcion').value.trim();
        if (!descripcion) return;

        try {
            const data = await apiRequest(`${API_BASE}/tasks`, {
                method: 'POST',
                body: JSON.stringify({ descripcion })
            });
            showFlash('Tarea creada ✅', 'success');
            document.getElementById('descripcion').value = '';
            location.reload();
        } catch (error) {
            showFlash(error.message, 'error');
        }
    });
});