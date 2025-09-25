// Global state
let currentUser = null;
let currentSessionId = null;
let authToken = null;
let isLoading = false;

// API Base URL
const API_BASE = window.location.origin;

// DOM Elements
const elements = {
    loadingOverlay: null,
    authModal: null,
    app: null,
    loginForm: null,
    registerForm: null,
    chatMessages: null,
    chatInput: null,
    sendBtn: null,
    newChatBtn: null,
    logoutBtn: null,
    clearChatBtn: null,
    chatSessions: null,
    userNameSpan: null,
    headerUserNameSpan: null,
    modelSelect: null,
    startDate: null,
    endDate: null,
    clientSelect: null,
    tabButtons: null
};

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    initializeElements();
    setupEventListeners();
    checkAuthStatus();
});



function initializeElements() {
    elements.loadingOverlay = document.getElementById('loading-overlay');
    elements.authModal = document.getElementById('auth-modal');
    elements.app = document.getElementById('app');
    elements.loginForm = document.getElementById('login-form');
    elements.registerForm = document.getElementById('register-form');
    elements.chatMessages = document.getElementById('chat-messages');
    elements.chatInput = document.getElementById('chat-input');
    elements.sendBtn = document.getElementById('send-btn');
    elements.newChatBtn = document.getElementById('new-chat-btn');
    elements.logoutBtn = document.getElementById('logout-btn');
    elements.clearChatBtn = document.getElementById('clear-chat-btn');
    elements.chatSessions = document.getElementById('chat-sessions');
    elements.userNameSpan = document.getElementById('user-name');
    elements.headerUserNameSpan = document.getElementById('header-user-name');
    elements.modelSelect = document.getElementById('model-select');
    elements.startDate = document.getElementById('start-date');
    elements.endDate = document.getElementById('end-date');
    elements.clientSelect = document.getElementById('client-select');
    elements.tabButtons = document.querySelectorAll('.tab-button');
}

function setupEventListeners() {
    // Auth tabs
    elements.tabButtons.forEach(btn => {
        btn.addEventListener('click', () => switchAuthTab(btn.dataset.tab));
    });

    // Auth forms
    elements.loginForm.addEventListener('submit', handleLogin);
    elements.registerForm.addEventListener('submit', handleRegister);

    // Chat functionality
    elements.sendBtn.addEventListener('click', sendMessage);
    elements.chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Navigation
    elements.newChatBtn.addEventListener('click', createNewChat);
    elements.clearChatBtn.addEventListener('click', clearCurrentChat);
    elements.logoutBtn.addEventListener('click', logout);

    // Auto-resize chat input
    elements.chatInput.addEventListener('input', autoResizeInput);
}

// Auth functions
function switchAuthTab(tabName) {
    // Update tab buttons
    elements.tabButtons.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.toggle('active', content.id === `${tabName}-tab`);
    });
}

async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;

    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password: password || null })
        });

        const data = await response.json();

        if (response.ok) {
            authToken = data.access_token;
            currentUser = { email, name: data.user?.name || email.split('@')[0] };
            
            localStorage.setItem('authToken', authToken);
            localStorage.setItem('currentUser', JSON.stringify(currentUser));
            
            showApp();
            showToast('Login realizado com sucesso!', 'success');
        } else {
            showToast(data.detail || 'Erro no login', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const email = document.getElementById('register-email').value;
    const name = document.getElementById('register-name').value;
    const password = document.getElementById('register-password').value;

    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                email, 
                name, 
                password: password || null 
            })
        });

        const data = await response.json();

        if (response.ok) {
            showToast('Conta criada com sucesso! Faça login.', 'success');
            switchAuthTab('login');
            
            // Pre-fill login form
            document.getElementById('login-email').value = email;
        } else {
            showToast(data.detail || 'Erro no cadastro', 'error');
        }
    } catch (error) {
        console.error('Register error:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

function checkAuthStatus() {
    const savedToken = localStorage.getItem('authToken');
    const savedUser = localStorage.getItem('currentUser');
    
    if (savedToken && savedUser) {
        authToken = savedToken;
        currentUser = JSON.parse(savedUser);
        showApp();
    } else {
        showAuth();
    }
}

function showAuth() {
    showLoading(false);
    elements.authModal.style.display = 'flex';
    elements.app.style.display = 'none';
}

function showApp() {
    elements.authModal.style.display = 'none';
    elements.app.style.display = 'flex';
    
    // Update user info
    elements.userNameSpan.textContent = currentUser.name;
    elements.headerUserNameSpan.textContent = currentUser.name;
    
    // Enable chat input
    elements.chatInput.disabled = false;
    elements.sendBtn.disabled = false;
    elements.chatInput.placeholder = 'Pergunte algo sobre a performance das campanhas…';
    
    // Load initial data
    loadChatSessions();
    
    // Add initial welcome message if no sessions exist
    setTimeout(() => {
        if (elements.chatMessages.children.length === 0) {
            addMessageToChat(
                'Olá! Eu sou seu assistente virtual. Como posso ajudá-lo hoje?', 
                'assistant'
            );
        }
    }, 500);
    
    showLoading(false);
}

function logout() {
    currentUser = null;
    currentSessionId = null;
    authToken = null;
    
    // Clear localStorage
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    
    // Clear chat messages
    elements.chatMessages.innerHTML = '';
    
    // Clear chat sessions
    elements.chatSessions.innerHTML = '';
    
    // Show auth modal
    showAuth();
}

// Chat functions
async function loadChatSessions() {
    try {
        const response = await fetch(`${API_BASE}/chat/sessions`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            const sessions = await response.json();
            displayChatSessions(sessions);
            
            // Load first session if available
            if (sessions.length > 0 && !currentSessionId) {
                selectChatSession(sessions[0].id);
            }
        }
    } catch (error) {
        console.error('Error loading chat sessions:', error);
    }
}

function displayChatSessions(sessions) {
    elements.chatSessions.innerHTML = '';
    
    if (sessions.length === 0) {
        elements.chatSessions.innerHTML = '<p class="text-muted text-center">Nenhuma conversa ainda</p>';
        return;
    }
    
    sessions.forEach(session => {
        const sessionElement = document.createElement('div');
        sessionElement.className = 'chat-session';
        sessionElement.dataset.sessionId = session.id;
        
        const date = new Date(session.created_at).toLocaleDateString('pt-BR');
        const title = session.title || `Conversa ${date}`;
        
        sessionElement.innerHTML = `
            <div class="chat-session-title">${title}</div>
            <div class="chat-session-date">${date}</div>
        `;
        
        sessionElement.addEventListener('click', () => selectChatSession(session.id));
        elements.chatSessions.appendChild(sessionElement);
    });
}

async function selectChatSession(sessionId) {
    currentSessionId = sessionId;
    
    // Update UI
    document.querySelectorAll('.chat-session').forEach(el => {
        el.classList.toggle('active', el.dataset.sessionId === sessionId);
    });
    
    // Load messages
    await loadChatMessages(sessionId);
}

async function loadChatMessages(sessionId) {
    try {
        const response = await fetch(`${API_BASE}/chat/sessions/${sessionId}/messages`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            const messages = await response.json();
            displayChatMessages(messages);
        }
    } catch (error) {
        console.error('Error loading chat messages:', error);
    }
}

function displayChatMessages(messages) {
    elements.chatMessages.innerHTML = '';
    
    messages.forEach(message => {
        addMessageToChat(message.content, message.role, new Date(message.created_at));
    });
    
    scrollToBottom();
}

function addMessageToChat(content, role, timestamp = new Date()) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const avatar = role === 'user' ? 'fas fa-user' : '';
    const avatarContent = role === 'user' 
        ? `<img src="/static/user_avatar.svg" alt="User Avatar" style="width: 100%; height: 100%; object-fit: cover;">` 
        : `<img src="/static/bot-avatar.jpg" alt="Bot Avatar" style="width: 100%; height: 100%; object-fit: cover;">`;
    const author = role === 'user' ? currentUser.name : 'Assistente';
    const time = timestamp.toLocaleTimeString('pt-BR', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            ${avatarContent}
        </div>
        <div class="message-content">
            <div class="message-header">
                <span class="message-author">${author}</span>
            </div>
            <div class="message-text">${content}</div>
        </div>
        <div class="message-time-external">${time}</div>
    `;
    
    elements.chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

async function sendMessage() {
    const message = elements.chatInput.value.trim();
    if (!message || isLoading) return;
    
    // Add user message to chat
    addMessageToChat(message, 'user');
    elements.chatInput.value = '';
    autoResizeInput();
    
    // Add loading message
    const loadingMessageId = addLoadingMessage();
    
    // Disable input while processing
    setInputState(false);
    
    try {
        const response = await fetch(`${API_BASE}/chat/message`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                content: message,
                session_id: currentSessionId,
                model_name: elements.modelSelect.value
            })
        });

        const data = await response.json();

        // Remove loading message
        removeLoadingMessage(loadingMessageId);

        if (response.ok) {
            // Add assistant response
            addMessageToChat(data.message.content, 'assistant');
            
            // Update session ID if new session was created
            if (data.session && data.session.id !== currentSessionId) {
                currentSessionId = data.session.id;
                loadChatSessions(); // Refresh sessions list
            }
        } else {
            showToast(data.detail || 'Erro ao enviar mensagem', 'error');
        }
    } catch (error) {
        console.error('Error sending message:', error);
        showToast('Erro de conexão', 'error');
        // Remove loading message in case of error
        removeLoadingMessage(loadingMessageId);
    } finally {
        setInputState(true);
    }
}

async function createNewChat() {
    currentSessionId = null;
    elements.chatMessages.innerHTML = '';
    
    // Clear active session selection
    document.querySelectorAll('.chat-session').forEach(el => {
        el.classList.remove('active');
    });
    
    // Add welcome message
    addMessageToChat(
        'Olá! Eu sou seu assistente virtual. Como posso ajudá-lo hoje?', 
        'assistant'
    );
    
    showToast('Nova conversa iniciada', 'success');
}

async function clearCurrentChat() {
    if (!currentSessionId) {
        elements.chatMessages.innerHTML = '';
        addMessageToChat(
            'Olá! Sou seu analista de campanhas. Como posso ajudá-lo hoje?', 
            'assistant'
        );
        return;
    }
    
    if (confirm('Tem certeza que deseja limpar esta conversa?')) {
        elements.chatMessages.innerHTML = '';
        addMessageToChat(
            'Conversa limpa. Como posso ajudá-lo?', 
            'assistant'
        );
        showToast('Conversa limpa', 'success');
    }
}

// Utility functions
function showLoading(show) {
    isLoading = show;
    elements.loadingOverlay.style.display = show ? 'flex' : 'none';
}

function setInputState(enabled) {
    elements.chatInput.disabled = !enabled;
    elements.sendBtn.disabled = !enabled;
    
    if (enabled) {
        elements.chatInput.placeholder = 'Pergunte algo sobre a performance das campanhas…';
    } else {
        elements.chatInput.placeholder = 'Processando...';
    }
}

function scrollToBottom() {
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

function autoResizeInput() {
    elements.chatInput.style.height = 'auto';
    elements.chatInput.style.height = Math.min(elements.chatInput.scrollHeight, 120) + 'px';
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icons = {
        success: 'fas fa-check-circle',
        error: 'fas fa-exclamation-circle',
        warning: 'fas fa-exclamation-triangle',
        info: 'fas fa-info-circle'
    };
    
    toast.innerHTML = `
        <i class="toast-icon ${icons[type]}"></i>
        <span class="toast-message">${message}</span>
        <button class="toast-close">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add close functionality
    toast.querySelector('.toast-close').addEventListener('click', () => {
        toast.remove();
    });
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, 5000);
    
    document.getElementById('toast-container').appendChild(toast);
}

// Add loading message to chat
function addLoadingMessage() {
    const messageId = 'loading-' + Date.now();
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';
    messageDiv.id = messageId;
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <img src="/static/agente_avatar.png" alt="Bot Avatar" style="width: 100%; height: 100%; object-fit: cover;">
        </div>
        <div class="message-content">
            <div class="loading-message">
                <span>Analisando...</span>
                <div class="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        </div>
    `;
    
    elements.chatMessages.appendChild(messageDiv);
    scrollToBottom();
    return messageId;
}

// Remove loading message from chat
function removeLoadingMessage(messageId) {
    const messageElement = document.getElementById(messageId);
    if (messageElement) {
        messageElement.remove();
    }
}

// Initialize date inputs with current date
function initializeDateInputs() {
    const today = new Date();
    const thirtyDaysAgo = new Date(today.getTime() - (30 * 24 * 60 * 60 * 1000));
    
    elements.startDate.value = thirtyDaysAgo.toISOString().split('T')[0];
    elements.endDate.value = today.toISOString().split('T')[0];
}

// Call initialization when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(initializeDateInputs, 100);
});