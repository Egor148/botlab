// Базовый URL API
const API_URL = 'http://127.0.0.1:8000';

// --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---
function showMessage(elementId, text, type) {
    const el = document.getElementById(elementId);
    if (!el) return;
    el.textContent = text;
    el.className = `message ${type}`;
}

function getToken() {
    return localStorage.getItem('access_token');
}

function saveToken(token) {
    localStorage.setItem('access_token', token);
}

function clearToken() {
    localStorage.removeItem('access_token');
}

// --- ПЕРЕКЛЮЧЕНИЕ ВКЛАДОК ---
function showTab(tab) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));

    document.getElementById(`${tab}-tab`).classList.add('active');
    document.querySelector(`[onclick="showTab('${tab}')"]`).classList.add('active');
}

// --- РЕГИСТРАЦИЯ ---
document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const email = document.getElementById('register-email').value;
            const password = document.getElementById('register-password').value;

            try {
                const response = await fetch(`${API_URL}/auth/register`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });

                const data = await response.json();

                if (response.ok) {
                    showMessage('register-message', '✅ Регистрация успешна! Теперь войдите.', 'success');
                    document.getElementById('register-form').reset();
                    showTab('login');
                } else {
                    showMessage('register-message', `❌ ${data.detail || 'Ошибка регистрации'}`, 'error');
                }
            } catch (error) {
                showMessage('register-message', '❌ Ошибка соединения с сервером', 'error');
            }
        });
    }

    // --- ВХОД ---
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const email = document.getElementById('login-email').value;
            const password = document.getElementById('login-password').value;

            // Используем form-data (как требует OAuth2)
            const formData = new URLSearchParams();
            formData.append('username', email);
            formData.append('password', password);

            try {
                const response = await fetch(`${API_URL}/auth/login`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: formData
                });

                const data = await response.json();

                if (response.ok) {
                    saveToken(data.access_token);
                    showMessage('login-message', '✅ Вход выполнен! Переход в кабинет...', 'success');
                    setTimeout(() => {
                        window.location.href = '/static/dashboard.html';
                    }, 1000);
                } else {
                    showMessage('login-message', `❌ ${data.detail || 'Ошибка входа'}`, 'error');
                }
            } catch (error) {
                showMessage('login-message', '❌ Ошибка соединения с сервером', 'error');
            }
        });
    }

    // --- СОЗДАНИЕ БОТА (на странице dashboard) ---
    const createForm = document.getElementById('create-bot-form');
    if (createForm) {
        loadBots(); // Загружаем список ботов при открытии страницы

        createForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const name = document.getElementById('bot-name').value;
            const welcome = document.getElementById('bot-welcome').value || 'Здравствуйте! Чем я могу помочь?';
            const template = document.getElementById('bot-template').value;

            const token = getToken();
            if (!token) {
                showMessage('create-message', '❌ Вы не авторизованы. Войдите заново.', 'error');
                return;
            }

            try {
                const response = await fetch(`${API_URL}/bots/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify({ name, welcome_message: welcome, template })
                });

                const data = await response.json();

                if (response.ok) {
                    showMessage('create-message', '✅ Бот создан!', 'success');
                    document.getElementById('create-bot-form').reset();
                    loadBots(); // Обновляем список
                } else {
                    showMessage('create-message', `❌ ${data.detail || 'Ошибка создания бота'}`, 'error');
                }
            } catch (error) {
                showMessage('create-message', '❌ Ошибка соединения с сервером', 'error');
            }
        });
    }
});

// --- ЗАГРУЗКА СПИСКА БОТОВ ---
async function loadBots() {
    const container = document.getElementById('bots-container');
    if (!container) return;

    const token = getToken();
    if (!token) {
        container.innerHTML = '<p>Пожалуйста, войдите в систему</p>';
        return;
    }

    try {
        const response = await fetch(`${API_URL}/bots/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.status === 401) {
            container.innerHTML = '<p>❌ Сессия истекла. Войдите заново.</p>';
            return;
        }

        const data = await response.json();

        if (response.ok) {
            if (data.length === 0) {
                container.innerHTML = '<p>У вас пока нет ботов. Создайте первого!</p>';
            } else {
                container.innerHTML = data.map(bot => `
                    <div class="bot-card">
                        <h3>🤖 ${bot.name}</h3>
                        <p class="template">Шаблон: ${bot.template || 'свой'}</p>
                        <p>ID: ${bot.id}</p>
                        <button class="delete-btn" onclick="deleteBot(${bot.id})">Удалить</button>
                    </div>
                `).join('');
            }
        } else {
            container.innerHTML = `<p>❌ Ошибка: ${data.detail || 'Неизвестная ошибка'}</p>`;
        }
    } catch (error) {
        container.innerHTML = '<p>❌ Ошибка соединения с сервером</p>';
    }
}

// --- УДАЛЕНИЕ БОТА ---
async function deleteBot(botId) {
    if (!confirm('Вы уверены, что хотите удалить этого бота?')) return;

    const token = getToken();
    if (!token) {
        alert('Вы не авторизованы');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/bots/${botId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            loadBots(); // Обновляем список
        } else {
            alert('Ошибка при удалении бота');
        }
    } catch (error) {
        alert('Ошибка соединения с сервером');
    }
}

// --- ВЫХОД ---
function logout() {
    clearToken();
    window.location.href = '/static/index.html';
}