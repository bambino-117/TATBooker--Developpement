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
    }
};

window.UiService = UiService;
console.log("[Service] UiService prêt et exposé globalement.");
