/**
 * ChatWindow.js
 * Composant pour une fenêtre de chat flottante et draggable.
 */

const ChatWindow = {
    create(peerInfo) {
        // Vérifier si une fenêtre pour ce pair existe déjà
        const existingWindow = document.getElementById(`chat-window-${peerInfo.employee_id}`);
        if (existingWindow) {
            existingWindow.style.display = 'block';
            existingWindow.style.zIndex = (parseInt(existingWindow.style.zIndex) || 1050) + 1;
            return;
        }

        const chatWindow = document.createElement('div');
        chatWindow.id = `chat-window-${peerInfo.employee_id}`;
        chatWindow.className = 'chat-window glass-aero fade-in';
        chatWindow.style.position = 'absolute';
        chatWindow.style.left = `${Math.random() * 200 + 50}px`;
        chatWindow.style.top = `${Math.random() * 200 + 50}px`;
        chatWindow.style.zIndex = '1050';

        chatWindow.innerHTML = `
            <div class="chat-header">
                <span class="chat-title">
                    <i class="fas fa-comment-dots" style="margin-right: 8px;"></i>
                    Chat avec <strong>${peerInfo.employee_id}</strong>
                </span>
                <button class="btn-icon btn-close-chat" title="Fermer">&times;</button>
            </div>
            <div class="chat-messages custom-scroll">
                <!-- Les messages apparaîtront ici -->
                <p class="text-dim" style="text-align: center; font-size: 0.8rem; padding: 10px;">Début de la conversation.</p>
            </div>
            <div class="chat-input-area">
                <input type="text" class="chat-input glass-aero" placeholder="Votre message...">
                <button class="btn-primary btn-send-chat">
                    <i class="fas fa-paper-plane"></i>
                </button>
            </div>
        `;

        document.body.appendChild(chatWindow);
        this.bindEvents(chatWindow, peerInfo);
    },

    bindEvents(chatWindow, peerInfo) {
        const header = chatWindow.querySelector('.chat-header');
        const closeBtn = chatWindow.querySelector('.btn-close-chat');
        const sendBtn = chatWindow.querySelector('.btn-send-chat');
        const input = chatWindow.querySelector('.chat-input');

        // Fermer la fenêtre
        closeBtn.onclick = () => {
            chatWindow.style.display = 'none'; // On la cache au lieu de la détruire
        };

        // Envoyer un message
        const sendMessage = () => {
            const messageText = input.value.trim();
            if (messageText) {
                console.log(`[Chat] Envoi à ${peerInfo.employee_id}: ${messageText}`);
                this.addMessage(chatWindow, 'Moi', messageText);
                input.value = '';

                window.P2PManager.sendMessage(peerInfo, messageText);
            }
        };

        sendBtn.onclick = sendMessage;
        input.onkeydown = (e) => {
            if (e.key === 'Enter') sendMessage();
        };

        // Rendre la fenêtre draggable
        let isDragging = false;
        let offsetX, offsetY;

        header.onmousedown = (e) => {
            isDragging = true;
            offsetX = e.clientX - chatWindow.offsetLeft;
            offsetY = e.clientY - chatWindow.offsetTop;
            chatWindow.style.cursor = 'grabbing';
        };

        document.onmousemove = (e) => {
            if (isDragging) {
                chatWindow.style.left = `${e.clientX - offsetX}px`;
                chatWindow.style.top = `${e.clientY - offsetY}px`;
            }
        };

        document.onmouseup = () => {
            isDragging = false;
            chatWindow.style.cursor = 'default';
        };
    },

    addMessage(chatWindow, sender, message) {
        const messagesContainer = chatWindow.querySelector('.chat-messages');
        const initialMsg = messagesContainer.querySelector('p.text-dim');
        if (initialMsg) initialMsg.remove();

        const messageEl = document.createElement('div');
        messageEl.className = `chat-message ${sender === 'Moi' ? 'sent' : 'received'}`;
        messageEl.innerHTML = `<div class="message-bubble"><strong>${sender}:</strong><p>${message}</p></div>`;
        messagesContainer.appendChild(messageEl);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    },

    receiveMessage(peerInfo, message) {
        let chatWindow = document.getElementById(`chat-window-${peerInfo.employee_id}`);
        if (!chatWindow) {
            this.create(peerInfo);
            chatWindow = document.getElementById(`chat-window-${peerInfo.employee_id}`);
        }
        chatWindow.style.display = 'block';
        this.addMessage(chatWindow, peerInfo.employee_id, message);
    }
};

const chatWindowStyles = `
    .chat-window { width: 350px; height: 450px; border: 1px solid var(--glass-border); border-radius: 8px; display: flex; flex-direction: column; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
    .chat-header { padding: 10px 15px; background-color: var(--primary-alpha); border-bottom: 1px solid var(--glass-border); cursor: grab; display: flex; justify-content: space-between; align-items: center; border-top-left-radius: 8px; border-top-right-radius: 8px; }
    .chat-title { font-weight: 500; }
    .btn-close-chat { background: none; border: none; font-size: 1.5rem; color: var(--text-dim); cursor: pointer; }
    .chat-messages { flex-grow: 1; padding: 10px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; }
    .chat-message .message-bubble { padding: 8px 12px; border-radius: 15px; max-width: 80%; word-wrap: break-word; }
    .chat-message .message-bubble p { margin: 4px 0 0; font-size: 0.9rem; }
    .chat-message.sent { align-self: flex-end; }
    .chat-message.sent .message-bubble { background-color: var(--primary); color: white; border-bottom-right-radius: 3px; }
    .chat-message.received { align-self: flex-start; }
    .chat-message.received .message-bubble { background-color: var(--bg-medium); border: 1px solid var(--glass-border); border-bottom-left-radius: 3px; }
    .chat-input-area { display: flex; padding: 10px; border-top: 1px solid var(--glass-border); }
    .chat-input { flex-grow: 1; border: none; padding: 10px; margin-right: 10px; }
    .btn-send-chat { width: 40px; height: 40px; border-radius: 50%; }
`;

const p2pSharedStyles = `
    .context-menu { position: absolute; z-index: 1100; min-width: 220px; border-radius: 8px; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border: 1px solid var(--glass-border); padding: 5px; }
    .context-menu-header { padding: 8px 12px; font-weight: bold; color: var(--primary); border-bottom: 1px solid var(--glass-border); margin-bottom: 5px; }
    .context-menu-item { padding: 8px 12px; border-radius: 6px; cursor: pointer; display: flex; align-items: center; gap: 10px; }
    .context-menu-item:hover { background-color: var(--primary-alpha); }
    .context-menu-item-dim { padding: 8px 12px; color: var(--text-dim); font-style: italic; }
`;

if (!document.getElementById('p2p-styles')) {
    const styleSheet = document.createElement("style");
    styleSheet.id = 'p2p-styles';
    styleSheet.innerText = chatWindowStyles + p2pSharedStyles;
    document.head.appendChild(styleSheet);
}

window.ChatWindow = ChatWindow;