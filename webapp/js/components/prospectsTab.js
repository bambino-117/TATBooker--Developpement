/**
 * webapp/js/components/prospectsTab.js
 * Composant autonome pour la gestion de la vue Prospects.
 */
console.log("[Component] prospectsTab.js: Chargement du composant Prospects...");

const ProspectsTab = {
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        console.log("[ProspectsTab] Initialisation du rendu...");

        try { 
            const discreetModeSetting = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
            const isDiscreetMode = discreetModeSetting === 'True';

            const prospects = await ProspectManager.fetchProspects();

            viewport.innerHTML = `
                <div class="prospects-view fade-in">
                    <div class="view-header" style="margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; gap: 20px;">
                        <h2 style="margin:0; flex-shrink: 0;">Pipeline des Prospects</h2>
                        ${TemplateService.searchEntry('prospect-search', 'Rechercher un prospect...')}
                        <button class="btn-primary" id="btn-prospect-add" style="padding: 8px 16px; border-radius: 6px;">+ Nouveau Prospect</button>
                    </div>
                    <div class="table-container">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Nom / Établissement</th>
                                    <th>Ville</th>
                                    <th>Statut Actuel</th>
                                    <th style="text-align: right;">Actions</th>
                                </tr>
                            </thead>
                            <tbody id="prospects-tbody">
                                ${this._renderRows(prospects, isDiscreetMode)}
                            </tbody>
                        </table>
                    </div>
                </div>`;

            this.bindEvents(viewport, isDiscreetMode);

            console.log("[ProspectsTab] Rendu terminé.");
        } catch (e) {
            console.error("[ProspectsTab] Error rendering:", e);
            UiService.showToast("Erreur lors du chargement des prospects", "error");
        }
    },

    /**
     * Attache les écouteurs d'événements aux éléments du DOM injectés.
     */
    bindEvents(container, isDiscreetMode) {
        // 1. Bouton "Nouveau Prospect"
        const addProspectBtn = container.querySelector('#btn-prospect-add');
        if (addProspectBtn) {
            addProspectBtn.addEventListener('click', () => ProspectManager.addProspect());
        }

        // 2. Recherche locale
        const searchInput = container.querySelector('#prospect-search');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                const query = e.target.value.toLowerCase();
                const filtered = Utils.filterCollection(
                    StateStore.state.allProspects, 
                    query, 
                    ['nom', 'localite', 'statut']
                );
                const tbody = container.querySelector('#prospects-tbody');
                if (tbody) tbody.innerHTML = this._renderRows(filtered, isDiscreetMode);
            });
        }

        // 3. Actions du tableau (Délégation d'événements sur le tbody)
        const tbody = container.querySelector('#prospects-tbody');
        if (tbody) {
            tbody.addEventListener('click', (e) => {
                const actionEl = e.target.closest('[data-action="convert"]');
                if (actionEl) {
                    const id = parseInt(actionEl.dataset.id);
                    ProspectManager.convertProspect(id);
                }
            });
        }
    },

    _renderRows(prospects, isDiscreetMode) {
        return prospects.map(p => TemplateService.prospectRow(p, isDiscreetMode)).join('');
    },

    /**
     * Rafraîchit uniquement les données du tableau sans re-rendre toute la structure.
     * Utile pour les mises à jour après action (conversion, statut).
     */
    async updateView() {
        const tbody = document.getElementById('prospects-tbody');
        if (!tbody) return;

        const discreetModeSetting = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
        const isDiscreetMode = discreetModeSetting === 'True';

        // On utilise les données du cache Store rafraîchies par le manager
        const prospects = StateStore.state.allProspects;
        tbody.innerHTML = this._renderRows(prospects, isDiscreetMode);
        console.log("[ProspectsTab] Vue des données rafraîchie.");
    }
};

window.ProspectsTab = ProspectsTab;
