/**
 * P2PManager.js
 * Gère la logique de communication Peer-to-Peer (messagerie, etc.).
 * Orchestre les fenêtres de chat et la communication avec le backend.
 */

const P2PManager = {
    init() {
        console.log("[P2PManager] Initialisation du manager P2P.");
        // La méthode handleBackendEvent sera appelée par le bridge Python
    },

    /**
     * Ouvre une fenêtre de chat avec un pair spécifique.
     * @param {object} peerInfo - Les informations sur le pair.
     */
    openChatWith(peerInfo) {
        const currentUserRole = StateStore.state.currentUser?.role;
        const targetUserRole = peerInfo.role;

        // Règle de sécurité : un employé ne peut pas initier une conversation avec un autre employé.
        if (currentUserRole === 'Employee' && targetUserRole === 'Employee') {
            UiService.showToast("Les employés ne peuvent pas initier de conversation entre eux.", "warning");
            return;
        }

        if (!peerInfo || !peerInfo.employee_id) {
            console.error("[P2PManager] Informations sur le pair invalides.", peerInfo);
            UiService.showToast("Impossible d'ouvrir la conversation.", "error");
            return;
        }
        console.log(`[P2PManager] Ouverture d'une fenêtre de chat avec ${peerInfo.employee_id}.`);
        ChatWindow.create(peerInfo);
    },

    /**
     * Envoie un message à un pair via le backend.
     * @param {object} peerInfo - Le destinataire.
     * @param {string} message - Le message à envoyer.
     */
    async sendMessage(peerInfo, message) {
        console.log(`[P2PManager] Envoi du message "${message}" à ${peerInfo.employee_id}`);
        try {
            const result = await ApiService.call('p2p', 'send_p2p_message', {
                recipient_employee_id: peerInfo.employee_id,
                message: message
            });
            if (!result.success) {
                UiService.showToast(result.error || "Échec de l'envoi du message.", "error");
            }
        } catch (error) {
            console.error("Erreur d'envoi de message P2P:", error);
            UiService.showToast("Erreur de communication P2P.", "error");
        }
    },

    /**
     * Gère la réception d'un message entrant.
     * @param {object} senderInfo - Les informations sur l'expéditeur.
     * @param {string} message - Le message reçu.
     */
    receiveMessage(senderInfo, message) {
        console.log(`[P2PManager] Message reçu de ${senderInfo.employee_id}: ${message}`);
        ChatWindow.receiveMessage(senderInfo, message);
    },

    /**
     * Crée un groupe de discussion en appelant le backend pour la médiation.
     * @param {Array<object>} participants - Liste des objets peerInfo des participants.
     */
    async createGroupChat(participants) {
        if (!participants || participants.length < 1) {
            UiService.showToast("Veuillez sélectionner au moins un participant.", "warning");
            return;
        }
        console.log("[P2PManager] Création d'un groupe avec:", participants.map(p => p.employee_id));
        try {
            const result = await ApiService.call('p2p', 'mediate_group_chat', { participants });
            if (result.success) {
                UiService.showToast("Invitations de groupe envoyées.", "success");
            } else {
                UiService.showToast(result.error || "Échec de la création du groupe.", "error");
            }
        } catch (error) {
            console.error("Erreur lors de la médiation de groupe:", error);
            UiService.showToast("Erreur de communication pour la création du groupe.", "error");
        }
    },

    handleBackendEvent(payload) {
        console.log("[P2PManager] Événement reçu du backend:", payload);
        if (payload.type === 'chat_message') {
            this.receiveMessage(payload.sender, payload.message);
        } else if (payload.type === 'group_invite') {
            // Pour l'instant, on ouvre une fenêtre de chat simple avec l'initiateur
            // Une vraie gestion de groupe nécessiterait d'adapter ChatWindow
            UiService.showToast(`Vous avez été invité à un groupe par ${payload.initiator}`, "info");
            const initiatorPeerInfo = payload.members.find(m => m.employee_id === payload.initiator);
            if (initiatorPeerInfo) {
                this.openChatWith(initiatorPeerInfo);
            }
        }
    },

    /**
     * Affiche un menu contextuel pour partager du contenu avec des pairs en ligne.
     * @param {MouseEvent} event - L'événement du clic droit.
     * @param {object} context - L'objet de contexte (ex: { type: 'partner', id: 123 }).
     */
    async showShareContextMenu(event, context) {
        this._removeContextMenu(); // Nettoyer les menus précédents

        const response = await ApiService.call('p2p', 'get_online_peers');
        if (!response.success) {
            UiService.showToast("Impossible de récupérer les utilisateurs en ligne.", "error");
            return;
        }
        const peers = response.data;

        const menu = document.createElement('div');
        menu.id = 'p2p-context-menu';
        menu.className = 'context-menu glass-aero';
        menu.style.left = `${event.clientX}px`;
        menu.style.top = `${event.clientY}px`;

        let menuItems = '<div class="context-menu-header">Envoyer un fichier à...</div>';
        if (peers.length > 0) {
            menuItems += peers.map(peer => `
                <div class="context-menu-item" data-peer-info='${JSON.stringify(peer).replace(/'/g, '&apos;')}'>
                    <i class="fas fa-user-circle"></i> ${peer.employee_id}
                </div>
            `).join('');
        } else {
            menuItems += '<div class="context-menu-item-dim">Aucun utilisateur en ligne</div>';
        }

        menu.innerHTML = menuItems;
        document.body.appendChild(menu);

        menu.addEventListener('click', (e) => {
            const menuItem = e.target.closest('.context-menu-item');
            if (menuItem && menuItem.dataset.peerInfo) {
                const peerInfo = JSON.parse(menuItem.dataset.peerInfo);
                this.initiateFileSend(peerInfo, context);
            }
            this._removeContextMenu();
        });

        document.addEventListener('click', () => this._removeContextMenu(), { once: true });
    },

    async initiateFileSend(peerInfo, context) {
        try {
            const fileResult = await ApiService.call('system', 'select_file', { title: "Choisir un fichier à envoyer" });
            
            if (fileResult.success && fileResult.path) {
                const filePath = fileResult.path;
                UiService.showToast(`Envoi de "${filePath.split(/[\\/]/).pop()}" à ${peerInfo.employee_id}...`, "info");

                const sendResult = await ApiService.call('p2p', 'send_file_to_peer', {
                    peer_employee_id: peerInfo.employee_id,
                    file_path: filePath
                });

                if (sendResult.success) UiService.showToast("Fichier envoyé avec succès !", "success");
                else UiService.showToast(sendResult.error || "Échec de l'envoi du fichier.", "error");
            }
        } catch (error) {
            console.error("Erreur lors de l'envoi du fichier P2P:", error);
            UiService.showToast("Erreur technique lors de l'envoi.", "error");
        }
    },

    _removeContextMenu() {
        const existingMenu = document.getElementById('p2p-context-menu');
        if (existingMenu) existingMenu.remove();
    }
};

// Initialiser le manager et l'exposer globalement
window.P2PManager = P2PManager;
window.P2PManager.init();