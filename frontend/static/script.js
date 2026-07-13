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

function updateStats(tasks) {
    const total = tasks.length;
    const completed = tasks.filter(t => t.completada).length;
    const pending = total - completed;

    document.getElementById('stat-total').textContent = total;
    document.getElementById('stat-completed').textContent = completed;
    document.getElementById('stat-pending').textContent = pending;
}

function updateTaskIndexes() {
    document.querySelectorAll('.task-item').forEach((item, index) => {
        item.querySelector('.task-index').textContent = `#${index + 1}`;
    });
}

function renderTasks(tasks) {
    const container = document.getElementById('tasks-container');
    const taskList = document.getElementById('task-list');
    const emptyState = document.getElementById('empty-state');

    if (!tasks || tasks.length === 0) {
        taskList.style.display = 'none';
        emptyState.style.display = 'block';
        updateStats([]);
        return;
    }

    emptyState.style.display = 'none';
    taskList.style.display = 'block';
    taskList.innerHTML = tasks.map((task, index) => `
        <li class="task-item ${task.completada ? 'completed' : ''}" data-id="${task.id}">
            <div class="task-main">
                <span class="task-index">#${index + 1}</span>
                <span class="task-date">${task.fecha_creacion}</span>
            </div>
            <div class="task-content">
                <span class="task-desc">${escapeHtml(task.descripcion)}</span>
                ${!task.completada 
                    ? `<button type="button" class="btn btn-small btn-complete" onclick="completeTask(${task.id})">✔️ Completar</button>`
                    : `<span class="badge completed">✅ Completada</span>`
                }
            </div>
            <div class="task-actions">
                <button type="button" class="btn btn-small btn-edit" onclick="openEditModal(${task.id}, '${escapeHtml(task.descripcion)}')">
                    ✏️ Editar
                </button>
                <button type="button" class="btn btn-small btn-delete" onclick="deleteTask(${task.id})">
                    🗑️ Eliminar
                </button>
            </div>
        </li>
    `).join('');

    updateStats(tasks);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

async function loadTasks() {
    try {
        const tasks = await apiRequest(`${API_BASE}/tasks`);
        renderTasks(tasks);
    } catch (error) {
        showFlash(error.message, 'error');
        renderTasks([]);
    }
}

async function createTask(descripcion) {
    const data = await apiRequest(`${API_BASE}/tasks`, {
        method: 'POST',
        body: JSON.stringify({ descripcion })
    });
    return data;
}

async function completeTask(taskId) {
    try {
        const data = await apiRequest(`${API_BASE}/tasks/${taskId}/complete`, {
            method: 'POST'
        });
        showFlash('Tarea completada ✅', 'success');
        renderTasks(await apiRequest(`${API_BASE}/tasks`));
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
        await apiRequest(`${API_BASE}/tasks/${taskId}`, {
            method: 'PATCH',
            body: JSON.stringify({ descripcion })
        });
        showFlash('Tarea actualizada ✏️', 'success');
        closeEditModal();
        renderTasks(await apiRequest(`${API_BASE}/tasks`));
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

async function deleteTask(taskId) {
    if (!confirm('¿Eliminar esta tarea?')) return;

    try {
        await apiRequest(`${API_BASE}/tasks/${taskId}`, {
            method: 'DELETE'
        });
        showFlash('Tarea eliminada 🗑️', 'success');
        renderTasks(await apiRequest(`${API_BASE}/tasks`));
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

async function deleteCompletedTasks() {
    if (!confirm('¿Eliminar TODAS las tareas completadas?')) return;

    try {
        const data = await apiRequest(`${API_BASE}/tasks/delete-completed`, {
            method: 'POST'
        });
        showFlash(`${data.deleted_count} tareas completadas eliminadas 🧹`, 'success');
        renderTasks(await apiRequest(`${API_BASE}/tasks`));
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
        const data = await apiRequest(`${API_BASE}/tasks/delete-pending`, {
            method: 'POST',
            body: JSON.stringify({ selection })
        });
        showFlash(`${data.deleted_count} tareas pendientes eliminadas 🧹`, 'success');
        document.getElementById('pending-selection').value = '';
        renderTasks(await apiRequest(`${API_BASE}/tasks`));
    } catch (error) {
        showFlash(error.message, 'error');
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    loadTasks();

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
            await createTask(descripcion);
            showFlash('Tarea creada ✅', 'success');
            document.getElementById('descripcion').value = '';
            renderTasks(await apiRequest(`${API_BASE}/tasks`));
        } catch (error) {
            showFlash(error.message, 'error');
        }
    });

    document.getElementById('delete-completed-form').addEventListener('submit', (e) => {
        e.preventDefault();
        deleteCompletedTasks();
    });
});