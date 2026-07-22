/**
 * webapp/js/components/maintenanceTab.js (Anciennement MaintenancePage.js)
 * Affiche l'état du système et la progression des patchs.
 */
const MaintenanceTab = {
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        const updateState = window.StateStore.state.update;
        
        viewport.innerHTML = this.getHTML(updateState);
        this.bindEvents(viewport);
    },

    bindEvents(container) {
        const checkBtn = container.querySelector('[data-action="check-updates"]');
        if (checkBtn) {
            checkBtn.addEventListener('click', () => ApiService.call('checkForUpdates'));
        }

        const applyBtn = container.querySelector('[data-action="apply-update"]');
        if (applyBtn) {
            applyBtn.addEventListener('click', () => ApiService.call('applyUpdate'));
        }
    },

    getHTML(updateState) {
        return `
        <div class="maintenance-container animate-fade-in">
            <h2 class="modal-title">📦 Maintenance Système</h2>
            <p class="text-dim">Objectif 49 : Gestion des correctifs et patchs</p>
            
            <div class="update-card glass mt-4">
                ${updateState.status === 'downloading' || updateState.status === 'ready' ? `
                    <div class="update-info">
                        <p>Téléchargement du patch : <span class="version-tag">${updateState.newVersion || 'vNext'}</span></p>
                        <div class="progress-wrapper">
                            <div class="progress-bar" style="width: ${updateState.progress}%"></div>
                        </div>
                        <p class="text-dim small">${updateState.details}</p>
                        <p class="text-main">${updateState.progress}% complété</p>
                    </div>
                ` : `
                    <div class="update-idle">
                        <p>Votre système est à jour.</p>
                        <button class="btn-primary mt-3" data-action="check-updates">
                            Vérifier maintenant
                        </button>
                    </div>
                `}

                ${updateState.status === 'ready' ? `
                    <button class="btn-primary mt-4 w-100" data-action="apply-update">
                        Installer et Redémarrer
                    </button>
                ` : ''}
            </div>

            <div class="info-section mt-5">
                <p class="small text-dim">
                    <i class="icon-info"></i> Les patchs sont signés numériquement (SHA256) pour garantir l'intégrité de TATBooker.
                </p>
            </div>
        </div>
    `;
    }
};

window.MaintenanceTab = MaintenanceTab;