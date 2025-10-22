// Welcome quotes
const welcomeQuotes = [
    "Let's make sense of the fine print, {name}",
    "Ready to decode the legal jargon?",
    "Alright {name}, let's make law simple",
    "I've got your back, legally speaking",
    "Your legal clarity starts now",
    "Time to see what the law really says"
];

const suggestionCards = [
    { icon: '📋', title: 'Case Research', prompt: 'Help me research relevant case law' },
    { icon: '⚖️', title: 'Legal Reasoning', prompt: 'Explain the legal reasoning behind this' },
    { icon: '📖', title: 'Statute Analysis', prompt: 'Analyze this statute for me' },
    { icon: '🔍', title: 'Precedent Search', prompt: 'Find precedents for my case' }
];

// State management
let messages = [];
let sessionId = null;
let isSending = false;
let sidebarCollapsed = false;
let chats = [];
let activeChat = null;
let searchQuery = '';
let currentUser = null;
let csrfToken = null;

function getRandomQuote() {
    const quote = welcomeQuotes[Math.floor(Math.random() * welcomeQuotes.length)];
    const userName = currentUser ? currentUser.name.split(' ')[0] : 'there';
    return quote.replace(/{name}/g, userName);
}

// DOM elements
const sidebar = document.getElementById('sidebar');
const toggleBtn = document.getElementById('toggleBtn');
const newChatBtn = document.getElementById('newChatBtn');
const searchInput = document.getElementById('searchInput');
const chatList = document.getElementById('chatList');
const chatMessages = document.getElementById('chatMessages');
const welcomeSection = document.getElementById('welcomeSection');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const inputContainer = document.getElementById('inputContainer');
const mainContent = document.getElementById('mainContent');

// Initialize
function init() {
    checkAuth();
    setupEventListeners();
}

async function checkAuth() {
    try {
        const response = await fetch('/auth/user', {
            credentials: 'include'
        });
        
        if (!response.ok) {
            throw new Error('Not authenticated');
        }
        
        currentUser = await response.json();
        csrfToken = currentUser.csrf_token;
        updateUserProfile();
        loadChatsFromStorage();
        renderMessages();
    } catch (error) {
        console.error('Auth check failed:', error);
        window.location.href = '/login';
    }
}

function updateUserProfile() {
    if (!currentUser) return;
    
    document.getElementById('userName').textContent = currentUser.name;
    
    // Show trial info if applicable
    const emailEl = document.getElementById('userEmail');
    if (currentUser.trial_days_remaining !== null && currentUser.trial_days_remaining !== undefined) {
        emailEl.textContent = `${currentUser.email} (Trial: ${currentUser.trial_days_remaining} days left)`;
        if (currentUser.trial_days_remaining <= 3) {
            emailEl.style.color = '#e74c3c';
        }
    } else {
        emailEl.textContent = currentUser.email;
    }
    
    const avatar = document.getElementById('userAvatar');
    if (currentUser.picture) {
        avatar.src = currentUser.picture;
    } else {
        avatar.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(currentUser.name)}&background=6b8e78&color=fff`;
    }
    
    // Update welcome title with random quote
    const welcomeTitle = document.querySelector('.welcome-title');
    if (welcomeTitle) {
        welcomeTitle.textContent = getRandomQuote();
    }
    
    // Check if trial expired
    if (!currentUser.is_trial_active) {
        showTrialExpiredModal();
    }
}

function showTrialExpiredModal() {
    const modal = document.createElement('div');
    modal.style.cssText = 'position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,0.8);display:flex;align-items:center;justify-content:center;z-index:10000';
    modal.innerHTML = `
        <div style="background:#fff;padding:40px;border-radius:12px;max-width:500px;text-align:center">
            <h2 style="color:#e74c3c;margin-bottom:20px">Free Trial Expired</h2>
            <p style="color:#333;margin-bottom:30px;line-height:1.6">
                Your 14-day free trial has ended. To continue using Vyoma.AI, please upgrade to a paid plan.
            </p>
            <button onclick="handleLogout()" style="background:#6b8e78;color:#fff;border:none;padding:12px 30px;border-radius:8px;cursor:pointer;font-size:16px">
                Logout
            </button>
        </div>
    `;
    document.body.appendChild(modal);
}

async function handleLogout() {
    try {
        await fetch('/auth/logout', {
            method: 'POST',
            credentials: 'include'
        });
    } catch (error) {
        console.error('Logout error:', error);
    }
    window.location.href = '/login';
}

// Event listeners
function setupEventListeners() {
    toggleBtn.addEventListener('click', toggleSidebar);
    newChatBtn.addEventListener('click', createNewChat);
    searchInput.addEventListener('input', handleSearch);
    userInput.addEventListener('input', handleInputChange);
    userInput.addEventListener('keydown', handleKeyPress);
    sendButton.addEventListener('click', sendMessage);
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    document.getElementById('shareChatBtn').addEventListener('click', shareChat);
}

function toggleSidebar() {
    sidebarCollapsed = !sidebarCollapsed;
    sidebar.classList.toggle('collapsed');
    mainContent.classList.toggle('expanded');
}

function handleInputChange() {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + 'px';
    sendButton.disabled = !userInput.value.trim() || isSending;
}

function handleKeyPress(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
}

function handleSearch(e) {
    searchQuery = e.target.value.toLowerCase();
    renderChatList();
}

// Chat management
async function createNewChat() {
    try {
        const response = await fetch('/chats', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRF-Token': csrfToken
            },
            credentials: 'include',
            body: JSON.stringify({
                name: 'New Chat',
                session_id: `session_${Date.now()}`
            })
        });
        
        if (response.status === 403) {
            const data = await response.json();
            if (data.detail === 'trial_expired') {
                showTrialExpiredModal();
                return;
            }
        }
        
        const newChat = await response.json();
        const chatObj = {
            id: newChat.chat_id,
            name: newChat.name,
            created_at: new Date().toISOString(),
            last_activity: new Date().toISOString()
        };
        
        chats.unshift(chatObj);
        activeChat = chatObj.id;
        messages = [];
        sessionId = newChat.session_id;
        
        // Update welcome title with new random quote and animation
        const welcomeTitle = document.querySelector('.welcome-title');
        if (welcomeTitle) {
            welcomeTitle.style.animation = 'none';
            setTimeout(() => {
                welcomeTitle.textContent = getRandomQuote();
                welcomeTitle.style.animation = 'fadeInUp 0.8s ease-out';
            }, 10);
        }
        
        renderChatList();
        renderMessages();
    } catch (error) {
        console.error('Error creating chat:', error);
    }
}

async function switchChat(chatId) {
    activeChat = chatId;
    const chat = chats.find(c => c.id === chatId);
    sessionId = chat ? chat.session_id : null;
    await loadChatMessages(chatId);
    renderChatList();
}

async function deleteChat(chatId) {
    if (chats.length <= 1) return;
    
    try {
        await fetch(`/chats/${chatId}`, {
            method: 'DELETE',
            headers: { 'X-CSRF-Token': csrfToken },
            credentials: 'include'
        });
        chats = chats.filter(chat => chat.id !== chatId);
        
        if (activeChat === chatId) {
            activeChat = chats[0].id;
            await loadChatMessages(activeChat);
        }
        
        renderChatList();
    } catch (error) {
        console.error('Error deleting chat:', error);
    }
}

// Rendering
function renderChatList() {
    const filteredChats = chats.filter(chat => 
        chat.name.toLowerCase().includes(searchQuery)
    );
    
    chatList.innerHTML = filteredChats.map(chat => `
        <div class="chat-item ${activeChat === chat.id ? 'active' : ''}" onclick="switchChat('${chat.id}')">
            <span class="chat-name">${chat.name}</span>
            ${chats.length > 1 ? `
                <div class="chat-actions">
                    <button class="delete-btn" onclick="event.stopPropagation(); deleteChat('${chat.id}')" title="Delete chat">
                        <svg viewBox="0 0 24 24" fill="none">
                            <path d="M3 6h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                            <path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </button>
                </div>
            ` : ''}
        </div>
    `).join('');
}

function renderMessages() {
    const hasUserMessages = messages.length > 0 && messages.some(msg => msg.isUser);
    
    if (!hasUserMessages) {
        welcomeSection.style.display = 'flex';
        chatMessages.classList.add('centered');
        inputContainer.classList.add('centered-input');
    } else {
        welcomeSection.style.display = 'none';
        chatMessages.classList.remove('centered');
        inputContainer.classList.remove('centered-input');
    }
    
    const messagesHTML = messages.filter(msg => msg.isUser || !hasUserMessages || msg.id !== 1).map(msg => `
        <div class="message ${msg.isUser ? 'user-message' : 'bot-message'} ${msg.isError ? 'error-message' : ''}" data-msg-id="${msg.id}">
            ${!msg.isUser ? `<div class="agent-label">${msg.agent || 'Vyoma AI'}</div>` : ''}
            <div class="message-content">${msg.content.replace(/\n/g, '<br>')}</div>
            ${!msg.isUser ? `
                <button class="copy-button" onclick="copyMessage(${msg.id})">
                    <svg class="copy-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2" stroke-width="2"/>
                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" stroke-width="2"/>
                    </svg>
                    <span>Copy</span>
                </button>
            ` : ''}
        </div>
    `).join('');
    
    const existingMessages = chatMessages.querySelectorAll('.message');
    existingMessages.forEach(el => el.remove());
    
    chatMessages.insertAdjacentHTML('beforeend', messagesHTML);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Send message
async function sendMessage() {
    if (!userInput.value.trim() || isSending) return;

    const userMessage = {
        id: Date.now(),
        content: userInput.value,
        isUser: true
    };

    messages.push(userMessage);
    userInput.value = '';
    userInput.style.height = 'auto';
    isSending = true;
    sendButton.disabled = true;
    
    renderMessages();
    
    // Show loading
    const loadingMsg = {
        id: Date.now() + 1,
        content: 'Processing your request...',
        isUser: false,
        agent: 'Vyoma AI',
        isLoading: true
    };
    messages.push(loadingMsg);
    
    const loadingHTML = `
        <div class="message bot-message loading-message" data-id="${loadingMsg.id}">
            <div class="agent-label">Vyoma AI</div>
            <div class="loading">
                <div class="loading-spinner"></div>
                <span>Processing your request...</span>
            </div>
        </div>
    `;
    chatMessages.insertAdjacentHTML('beforeend', loadingHTML);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRF-Token': csrfToken
            },
            credentials: 'include',
            body: JSON.stringify({ 
                message: userMessage.content,
                session_id: sessionId,
                chat_id: activeChat
            })
        });

        if (response.status === 400) {
            const data = await response.json();
            
            // Remove loading message
            messages = messages.filter(m => m.id !== loadingMsg.id);
            document.querySelector(`[data-id="${loadingMsg.id}"]`)?.remove();
            
            // Remove the user message that caused the error
            messages = messages.filter(m => m.id !== userMessage.id);
            
            // Show error message in chat
            const errorMsg = {
                id: Date.now() + 3,
                content: data.detail || 'Your input was flagged as unsafe. Please enter a normal question.',
                isUser: false,
                agent: 'System',
                isError: true
            };
            messages.push(errorMsg);
            renderMessages();
            
            isSending = false;
            sendButton.disabled = false;
            return;
        }

        const data = await response.json();
        
        if (data.session_id) {
            sessionId = data.session_id;
        }
        
        // Remove loading message
        messages = messages.filter(m => m.id !== loadingMsg.id);
        document.querySelector(`[data-id="${loadingMsg.id}"]`)?.remove();
        
        const botMessage = {
            id: Date.now() + 2,
            content: data.response,
            isUser: false,
            agent: 'Vyoma AI'
        };

        messages.push(botMessage);
        updateChatName();
        
        // Remove loading and render with copy button
        const botHTML = `
            <div class="message bot-message" data-msg-id="${botMessage.id}">
                <div class="agent-label">Vyoma AI</div>
                <div class="message-content">${botMessage.content.replace(/\n/g, '<br>')}</div>
                <button class="copy-button" onclick="copyMessage(${botMessage.id})">
                    <svg class="copy-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2" stroke-width="2"/>
                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" stroke-width="2"/>
                    </svg>
                    <span>Copy</span>
                </button>
            </div>
        `;
        chatMessages.insertAdjacentHTML('beforeend', botHTML);
        chatMessages.scrollTop = chatMessages.scrollHeight;

    } catch (error) {
        messages = messages.filter(m => m.id !== loadingMsg.id);
        document.querySelector(`[data-id="${loadingMsg.id}"]`)?.remove();
        
        const errorMessage = {
            id: Date.now() + 2,
            content: `Sorry, I encountered an error: ${error.message}`,
            isUser: false,
            agent: 'System',
            isError: true
        };
        messages.push(errorMessage);
        renderMessages();
    } finally {
        isSending = false;
        sendButton.disabled = false;
    }
}

// Storage


async function loadChatsFromStorage() {
    try {
        const response = await fetch('/chats', {
            credentials: 'include'
        });
        
        if (response.status === 403) {
            const data = await response.json();
            if (data.detail === 'trial_expired') {
                showTrialExpiredModal();
                return;
            }
        }
        
        chats = await response.json();
        
        if (chats.length > 0) {
            activeChat = chats[0].id;
            sessionId = chats[0].session_id;
            await loadChatMessages(activeChat);
        } else {
            await createNewChat();
        }
    } catch (error) {
        console.error('Error loading chats:', error);
        await createNewChat();
    }
    
    renderChatList();
}

async function loadChatMessages(chatId) {
    try {
        const response = await fetch(`/chats/${chatId}/messages`, {
            credentials: 'include'
        });
        const msgs = await response.json();
        messages = msgs.map((m, i) => ({
            id: i + 1,
            content: m.content,
            isUser: m.role === 'user',
            agent: m.role === 'assistant' ? 'Vyoma AI' : undefined
        }));
        renderMessages();
    } catch (error) {
        console.error('Error loading messages:', error);
    }
}



async function updateChatName() {
    const currentChat = chats.find(c => c.id === activeChat);
    if (currentChat && currentChat.name === 'New Chat') {
        const firstUserMessage = messages.find(msg => msg.isUser);
        if (firstUserMessage) {
            const words = firstUserMessage.content.trim().split(' ');
            let chatName = words.slice(0, 3).join(' ');
            if (chatName.length > 30) {
                chatName = chatName.substring(0, 30) + '...';
            }
            try {
                await fetch(`/chats/${activeChat}?name=${encodeURIComponent(chatName)}`, {
                    method: 'PUT',
                    headers: { 'X-CSRF-Token': csrfToken },
                    credentials: 'include'
                });
                currentChat.name = chatName;
                renderChatList();
            } catch (error) {
                console.error('Error updating chat name:', error);
            }
        }
    }
}

// Copy message function
function copyMessage(msgId) {
    const msg = messages.find(m => m.id === msgId);
    if (!msg) return;
    
    const textToCopy = msg.content.replace(/<br>/g, '\n');
    
    navigator.clipboard.writeText(textToCopy).then(() => {
        const button = document.querySelector(`[data-msg-id="${msgId}"] .copy-button`);
        if (button) {
            const originalHTML = button.innerHTML;
            button.classList.add('copied');
            button.innerHTML = `
                <svg class="copy-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <polyline points="20 6 9 17 4 12" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <span>Copied!</span>
            `;
            
            setTimeout(() => {
                button.classList.remove('copied');
                button.innerHTML = originalHTML;
            }, 2000);
        }
    }).catch(err => {
        console.error('Failed to copy:', err);
    });
}

async function shareChat() {
    if (!activeChat) {
        alert('No active chat to share');
        return;
    }
    
    try {
        const response = await fetch(`/chats/${activeChat}/share`, {
            method: 'POST',
            headers: { 'X-CSRF-Token': csrfToken },
            credentials: 'include'
        });
        
        if (!response.ok) throw new Error('Failed to generate share link');
        
        const data = await response.json();
        showShareModal(data.share_url, data.share_id);
    } catch (error) {
        console.error('Error sharing chat:', error);
        alert('Failed to generate share link');
    }
}

async function revokeShare(shareId) {
    try {
        const response = await fetch(`/chats/${activeChat}/share/${shareId}`, {
            method: 'DELETE',
            headers: { 'X-CSRF-Token': csrfToken },
            credentials: 'include'
        });
        
        if (!response.ok) throw new Error('Failed to revoke share');
        alert('Share link revoked successfully');
        document.querySelector('.share-modal')?.remove();
    } catch (error) {
        console.error('Error revoking share:', error);
        alert('Failed to revoke share link');
    }
}

function showShareModal(shareUrl, shareId) {
    const modal = document.createElement('div');
    modal.className = 'share-modal';
    modal.innerHTML = `
        <div class="share-modal-content">
            <div class="share-modal-header">
                <h2>Share Chat</h2>
                <button class="close-modal-btn" onclick="this.closest('.share-modal').remove()">&times;</button>
            </div>
            <div class="share-link-container">
                <input type="text" class="share-link-input" value="${shareUrl}" readonly>
                <button class="copy-link-btn" onclick="copyShareLink(this, '${shareUrl}')">
                    Copy
                </button>
            </div>
            <p class="share-info">
                Anyone with this link can view this conversation.
            </p>
            <button class="revoke-share-btn" onclick="revokeShare('${shareId}')" style="background:#e74c3c;color:#fff;border:none;padding:8px 16px;border-radius:6px;cursor:pointer;margin-top:10px;">
                Revoke Link
            </button>
        </div>
    `;
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.remove();
    });
    
    document.body.appendChild(modal);
}

function copyShareLink(button, url) {
    navigator.clipboard.writeText(url).then(() => {
        button.textContent = 'Copied!';
        button.classList.add('copied');
        setTimeout(() => {
            button.textContent = 'Copy';
            button.classList.remove('copied');
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy:', err);
        alert('Failed to copy link');
    });
}

// Initialize app
init();