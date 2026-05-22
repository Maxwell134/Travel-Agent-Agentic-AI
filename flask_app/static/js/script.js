let agents = [];
let selectedAgent = 'coordinator';
let sessionId = `session_${Date.now()}`;
let isLoading = false;

// Load agents on page load
window.addEventListener('DOMContentLoaded', async () => {
    await loadAgents();
    
    // Event listeners
    document.getElementById('sendBtn').addEventListener('click', sendMessage);
    document.getElementById('messageInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    document.getElementById('clearChatBtn').addEventListener('click', clearChat);
    
    // Auto-resize textarea
    document.getElementById('messageInput').addEventListener('input', autoResizeTextarea);
});

async function loadAgents() {
    try {
        const response = await fetch('/api/agents');
        const data = await response.json();
        agents = data.agents || [];
        renderAgents();
    } catch (error) {
        console.error('Error loading agents:', error);
    }
}

function renderAgents() {
    const agentsList = document.getElementById('agentsList');
    agentsList.innerHTML = '';
    
    agents.forEach(agent => {
        const agentCard = document.createElement('div');
        agentCard.className = `agent-card ${agent.id === selectedAgent ? 'active' : ''}`;
        agentCard.innerHTML = `
            <div class="agent-card-header">
                <span class="agent-icon">${agent.icon}</span>
                <h4>${agent.name}</h4>
            </div>
            <p>${agent.description}</p>
        `;
        agentCard.addEventListener('click', () => selectAgent(agent));
        agentsList.appendChild(agentCard);
    });
}

function selectAgent(agent) {
    selectedAgent = agent.id;
    renderAgents();
    
    // Update header
    document.getElementById('selectedAgentAvatar').textContent = agent.icon;
    document.getElementById('selectedAgentName').textContent = agent.name;
    document.getElementById('selectedAgentDesc').textContent = agent.description;
}

async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message || isLoading) return;
    
    // Clear input
    input.value = '';
    input.style.height = 'auto';
    
    // Remove welcome message if present
    const welcomeMsg = document.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }
    
    // Add user message
    addMessage(message, 'user');
    
    // Show loading
    isLoading = true;
    const loadingId = showLoading();
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId,
                agent_type: selectedAgent
            })
        });
        
        const data = await response.json();
        
        // Remove loading
        removeLoading(loadingId);
        
        // Add assistant message
        addMessage(data.response, 'assistant', data.agent);
        
    } catch (error) {
        console.error('Error sending message:', error);
        removeLoading(loadingId);
        addMessage('Sorry, there was an error processing your request. Please try again.', 'assistant', 'error');
    } finally {
        isLoading = false;
    }
}

function addMessage(content, role, agent = null) {
    const messagesContainer = document.getElementById('messagesContainer');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    let messageContent = `<div class="message-content">`;
    
    if (role === 'assistant' && agent) {
        const agentInfo = agents.find(a => a.id === agent);
        if (agentInfo) {
            messageContent += `
                <div class="agent-badge">
                    <span class="agent-badge-dot"></span>
                    ${agentInfo.name}
                </div>
            `;
        }
    }
    
    messageContent += `${formatMessage(content)}</div>`;
    messageDiv.innerHTML = messageContent;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function formatMessage(text) {
    // Simple formatting for line breaks
    return text.replace(/\n/g, '<br>');
}

function showLoading() {
    const messagesContainer = document.getElementById('messagesContainer');
    const loadingDiv = document.createElement('div');
    const loadingId = `loading_${Date.now()}`;
    loadingDiv.id = loadingId;
    loadingDiv.className = 'message assistant';
    loadingDiv.innerHTML = `
        <div class="loading-indicator">
            <div class="loading-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
            <span>AI is thinking...</span>
        </div>
    `;
    messagesContainer.appendChild(loadingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    return loadingId;
}

function removeLoading(loadingId) {
    const loadingDiv = document.getElementById(loadingId);
    if (loadingDiv) {
        loadingDiv.remove();
    }
}

function clearChat() {
    if (confirm('Are you sure you want to clear the chat history?')) {
        const messagesContainer = document.getElementById('messagesContainer');
        messagesContainer.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-icon">✨</div>
                <h2>Welcome to Trip Advisor AI!</h2>
                <p>I'm your intelligent travel assistant powered by 6 specialized AI agents using LangChain & Claude 3.5 Sonnet.</p>
                <p>Ask me about destinations, create itineraries, get budget advice, and more!</p>
            </div>
        `;
        sessionId = `session_${Date.now()}`;
    }
}

function autoResizeTextarea() {
    const textarea = document.getElementById('messageInput');
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}