/**
 * SessionWidget.js
 * Gère le widget de session de travail (bouton et minuteur).
 */
const SessionWidget = {
    timerInterval: null,
    sessionStartTime: null,
    USER_STATUS_SELECTOR_ID: 'user-status-select',

    _updateStatusSelectorState(enabled) {
        const selector = document.getElementById(this.USER_STATUS_SELECTOR_ID);
        if (selector) {
            selector.disabled = !enabled;
            // Cibler le parent pour le style visuel (grisé)
            const parentContainer = selector.closest('.status-selector');
            if (parentContainer) {
                parentContainer.classList.toggle('disabled', !enabled);
            }
        }
    },

    render(containerId) {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`[SessionWidget] Conteneur '${containerId}' non trouvé.`);
            return;
        }

        container.innerHTML = `
            <button id="session-btn" class="btn-primary" onclick="SessionWidget.startWorkSession()" style="padding: 4px 10px; font-size: 0.75rem;">
                Démarrer
            </button>
            <span id="session-timer" style="font-weight: bold; color: var(--text-main); font-size: 0.85rem; min-width: 60px; text-align: center;">
                --:--:--
            </span>
        `;
        this.checkExistingSession();
        // Si aucune session n'est restaurée, on s'assure que le sélecteur est désactivé.
        if (!localStorage.getItem('work_session_start_time')) {
            this._updateStatusSelectorState(false);
        }
    },

    checkExistingSession() {
        const startTime = localStorage.getItem('work_session_start_time');
        if (startTime) {
            console.log("[SessionWidget] Session existante détectée, restauration...");
            this.sessionStartTime = parseInt(startTime, 10);
            
            const sessionBtn = document.getElementById('session-btn');
            sessionBtn.textContent = 'Terminer la session';
            sessionBtn.setAttribute('onclick', 'SessionWidget.endWorkSession()');

            if (this.timerInterval) clearInterval(this.timerInterval);
            this.timerInterval = setInterval(() => this.updateTimer(), 1000);
            this.updateTimer(); // Mise à jour immédiate

            this._updateStatusSelectorState(true);
        }
    },

    async startWorkSession() {
        const sessionBtn = document.getElementById('session-btn');
        sessionBtn.textContent = '🔄 Démarrage...';
        sessionBtn.disabled = true;

        const res = await ApiService.call('dashboard', 'start_work_session');

        if (res && res.success) {
            UiService.showToast("Session de travail démarrée. Base de données chargée.", "success");
            sessionBtn.textContent = 'Terminer la session';
            sessionBtn.setAttribute('onclick', 'SessionWidget.endWorkSession()');
            sessionBtn.disabled = false;
            
            // Démarrer le minuteur
            this.sessionStartTime = Date.now();
            localStorage.setItem('work_session_start_time', this.sessionStartTime);
            if (this.timerInterval) clearInterval(this.timerInterval); // Sécurité
            this.timerInterval = setInterval(() => this.updateTimer(), 1000);

            // Rafraîchir les statistiques du dashboard
            if (window.DashboardTab && typeof window.DashboardTab.loadStats === 'function') {
                window.DashboardTab.loadStats();
            }
            this._updateStatusSelectorState(true);
        } else {
            UiService.showToast(res.error || "Erreur lors du démarrage de la session.", "error");
            sessionBtn.textContent = 'Démarrer';
            sessionBtn.disabled = false;
            this._updateStatusSelectorState(false);
        }
    },

    async endWorkSession() {
        const sessionBtn = document.getElementById('session-btn');
        sessionBtn.textContent = '🔄 Arrêt...';
        sessionBtn.disabled = true;

        // Sauvegarde de l'état de l'onglet actif
        const stateToSave = { activeTab: StateStore.state.activeTab || 'dashboard' };
        const res = await ApiService.call('dashboard', 'end_session', { state: stateToSave });

        if (res) {
            UiService.showToast("Session de travail terminée et état sauvegardé.", "success");
        } else {
            UiService.showToast("Erreur lors de la sauvegarde de la session.", "error");
        }

        // Arrêt du minuteur et nettoyage
        clearInterval(this.timerInterval);
        this.timerInterval = null;
        this.sessionStartTime = null;
        localStorage.removeItem('work_session_start_time');

        // Réinitialisation de l'UI
        document.getElementById('session-timer').textContent = '--:--:--';
        sessionBtn.textContent = 'Démarrer';
        sessionBtn.setAttribute('onclick', 'SessionWidget.startWorkSession()');
        sessionBtn.disabled = false;
        this._updateStatusSelectorState(false);
    },

    updateTimer() {
        if (!this.sessionStartTime) return;
        const elapsed = Math.floor((Date.now() - this.sessionStartTime) / 1000);
        const hours = String(Math.floor(elapsed / 3600)).padStart(2, '0');
        const minutes = String(Math.floor((elapsed % 3600) / 60)).padStart(2, '0');
        const seconds = String(elapsed % 60).padStart(2, '0');
        
        const timerEl = document.getElementById('session-timer');
        if (timerEl) {
            timerEl.textContent = `${hours}:${minutes}:${seconds}`;
        }
    }
};

window.SessionWidget = SessionWidget;