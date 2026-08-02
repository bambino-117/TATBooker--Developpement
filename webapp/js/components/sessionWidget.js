/**
 * SessionWidget.js
 * Gère le widget de session de travail (bouton et minuteur).
 */
const SessionWidget = {
    timerInterval: null,
    sessionStartTime: null,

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
    },

    async startWorkSession() {
        const sessionBtn = document.getElementById('session-btn');
        sessionBtn.textContent = '🔄 Démarrage...';
        sessionBtn.disabled = true;

        const res = await ApiService.call('dashboard', 'start_work_session');

        if (res && res.success) {
            UiService.showToast("Session de travail démarrée. Base de données chargée.", "success");
            sessionBtn.textContent = '✅ Actif';
            
            // Démarrer le minuteur
            this.sessionStartTime = Date.now();
            if (this.timerInterval) clearInterval(this.timerInterval); // Sécurité
            this.timerInterval = setInterval(() => this.updateTimer(), 1000);

            // Rafraîchir les statistiques du dashboard
            if (window.DashboardTab && typeof window.DashboardTab.loadStats === 'function') {
                window.DashboardTab.loadStats();
            }
        } else {
            UiService.showToast(res.error || "Erreur lors du démarrage de la session.", "error");
            sessionBtn.textContent = 'Démarrer';
            sessionBtn.disabled = false;
        }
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