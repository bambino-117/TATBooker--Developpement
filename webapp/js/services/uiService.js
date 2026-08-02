/**
 * Service UI & Feedback - TATBooker
 * Gère les notifications, la barre d'état et les indicateurs visuels.
 */
console.log("[Service] uiService.js: Initialisation du service UI...");

const UiService = {
    _statusTimeout: null,
    _networkTasks: 0,

    /**
     * Délègue l'affichage au NotificationManager pour unification.
     */
    showToast(message, type = 'info') {
        if (window.NotificationManager) {
            window.NotificationManager.showToast(message, type);
        } else {
            console.warn(`[UI-Toast-Fallback] ${type.toUpperCase()}: ${message}`);
        }
    },

    /**
     * Met à jour le message de la barre d'état (Footer).
     */
    setStatus(message, level = 'info') {
        console.log(`[UI-Status] ${level.toUpperCase()}: ${message}`);
        
        const statusMsg = document.getElementById('status-message');
        if (!statusMsg) return;

        if (this._statusTimeout) clearTimeout(this._statusTimeout);

        statusMsg.textContent = message;
        
        const colors = {
            info: 'var(--text-dim)',
            success: 'var(--status-success)',
            error: 'var(--status-error)',
            'warning': 'var(--status-warning)'
        };
        statusMsg.style.color = colors[level] || colors.info;

        const statusBar = document.querySelector('.status-bar');
        if (statusBar) {
            statusBar.classList.remove('status-glow-animation');
            void statusBar.offsetWidth; // Force reflow
            statusBar.classList.add('status-glow-animation');
            setTimeout(() => statusBar.classList.remove('status-glow-animation'), 1500);
        }

        if (message !== 'Prêt') {
            this._statusTimeout = setTimeout(() => {
                statusMsg.textContent = "Prêt";
                statusMsg.style.color = 'var(--text-dim)';
            }, 3000);
        }
    },

    /**
     * Gère l'animation de l'indicateur d'activité réseau.
     */
    updateNetworkActivity(delta) {
        this._networkTasks += delta;
        if (this._networkTasks < 0) this._networkTasks = 0;

        console.log(`[UI-Network] Tasks active: ${this._networkTasks} (Delta: ${delta})`);

        const indicator = document.getElementById('network-activity');
        if (indicator) {
            if (this._networkTasks > 0) indicator.classList.add('pulsing');
            else indicator.classList.remove('pulsing');
        }
    },

    /**
     * Raccourci pour nettoyer l'activité réseau après un certain temps.
     */
    cleanupNetworkStatus() {
        if (this._networkTasks === 0) this.setStatus('Prêt');
    },

    /**
     * Filtre les éléments du DOM selon les permissions de l'utilisateur.
     * Lit les droits directement depuis le StateStore.
     */
    applyPermissions() {
        const currentUser = window.StateStore?.state?.currentUser || {};
        const userPermissions = Array.isArray(currentUser.permissions) ? currentUser.permissions : [];
        const isGlobalAdmin = currentUser.role === 'Admin' || userPermissions.includes('*');

        console.log('[UiService] Application du filtrage des permissions (Store)...', {
            role: currentUser.role,
            permissions: userPermissions,
            isGlobalAdmin: isGlobalAdmin
        });
        document.querySelectorAll('[data-perm]').forEach(el => {
            if (isGlobalAdmin) {
                el.style.display = ''; // Tout afficher pour l'admin
                return;
            }
            const requiredPerm = el.getAttribute('data-perm'); // Permission spécifique requise par l'élément
            const hasPerm = userPermissions.includes(requiredPerm);
            el.style.display = hasPerm ? '' : 'none'; // Afficher si la permission est présente, sinon masquer
        });

        // Confirmation dans la barre d'état (Status Bar)
        this.setStatus("Permissions: matrice des rôles initialisée.", "success");
    },

    /**
     * Affiche un bandeau persistant pour le mode sans échec.
     */
    showSafeModeBanner: function() {
        // S'assurer qu'un seul bandeau est affiché
        if (document.getElementById('safe-mode-banner')) {
            return;
        }

        const banner = document.createElement('div');
        banner.id = 'safe-mode-banner';
        banner.innerHTML = `
            <i class="fas fa-shield-alt"></i>
            <span><strong>Mode Sans Échec Activé.</strong> Certaines fonctionnalités (réseau, synchronisations) sont désactivées. L'application a peut-être rencontré des erreurs au démarrage.</span>
            <button onclick="this.parentElement.style.display='none'">&times;</button>
        `;
        
        // Ajout des styles
        const style = document.createElement('style');
        style.textContent = `
            #safe-mode-banner {
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                background-color: #ffc107;
                color: #333;
                padding: 10px 15px;
                text-align: center;
                z-index: 9999;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 15px;
                font-size: 0.9em;
                box-shadow: 0 2px 5px rgba(0,0,0,0.2);
            }
            #safe-mode-banner button {
                background: none;
                border: none;
                font-size: 1.5em;
                cursor: pointer;
                color: #333;
                padding: 0 5px;
                line-height: 1;
            }
        `;
        document.head.appendChild(style);
        document.body.prepend(banner);
    },

    /**
     * Affiche un panneau flottant et déplaçable.
     * @param {string} title - Titre du panneau.
     * @param {string} content - Contenu HTML du panneau.
     * @param {function} onDisplay - Callback exécuté après l'affichage.
     */
    showDraggablePanel(title, content, onDisplay) {
        const panelId = 'draggable-panel-' + Date.now();
        const panelHtml = `
            <div id="${panelId}" class="draggable-panel" style="
                position: fixed;
                top: 50px;
                right: 50px;
                width: 500px;
                max-height: 80vh;
                background: var(--glass-bg);
                backdrop-filter: blur(10px);
                border: 1px solid var(--glass-border);
                border-radius: 12px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                z-index: 1000;
                overflow: hidden;
                cursor: move;
            ">
                <div class="panel-header" style="
                    padding: 15px 20px;
                    background: rgba(0,0,0,0.1);
                    border-bottom: 1px solid var(--glass-border);
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    cursor: move;
                ">
                    <h3 style="margin: 0; font-size: 1.1em;">${title}</h3>
                    <button class="btn-close" data-action="close" style="
                        background: none;
                        border: none;
                        font-size: 1.5em;
                        cursor: pointer;
                        color: var(--text-dim);
                        padding: 0 5px;
                        line-height: 1;
                    ">&times;</button>
                </div>
                <div class="panel-body" style="
                    padding: 20px;
                    max-height: calc(80vh - 60px);
                    overflow-y: auto;
                ">
                    ${content}
                </div>
            </div>
        `;
        
        const container = document.createElement('div');
        container.innerHTML = panelHtml;
        const panelEl = container.firstElementChild;
        document.body.appendChild(panelEl);

        // Ajouter la fonctionnalité de déplacement
        this._makeDraggable(panelEl);

        if (onDisplay) {
            onDisplay(panelEl);
        }
    },

    /**
     * Rend un élément déplaçable.
     * @param {HTMLElement} element - L'élément à rendre déplaçable.
     */
    _makeDraggable(element) {
        let pos1 = 0, pos2 = 0, pos3 = 0, pos4 = 0;
        
        const dragMouseDown = (e) => {
            e = e || window.event;
            e.preventDefault();
            // Obtenir la position de la souris au démarrage
            pos3 = e.clientX;
            pos4 = e.clientY;
            document.onmouseup = closeDragElement;
            document.onmousemove = elementDrag;
        };

        const elementDrag = (e) => {
            e = e || window.event;
            e.preventDefault();
            // Calculer la nouvelle position
            pos1 = pos3 - e.clientX;
            pos2 = pos4 - e.clientY;
            pos3 = e.clientX;
            pos4 = e.clientY;
            // Définir la nouvelle position de l'élément
            element.style.top = (element.offsetTop - pos2) + "px";
            element.style.left = (element.offsetLeft - pos1) + "px";
        };

        const closeDragElement = () => {
            // Arrêter le déplacement lorsque le bouton de la souris est relâché
            document.onmouseup = null;
            document.onmousemove = null;
        };

        // Ajouter les écouteurs d'événements sur l'en-tête
        const header = element.querySelector('.panel-header');
        if (header) {
            header.onmousedown = dragMouseDown;
        }
    }
};

window.UiService = UiService;
console.log("[Service] UiService prêt et exposé globalement.");
