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

            const prospects = Array.isArray(StateStore.state.allProspects) && StateStore.state.allProspects.length > 0
                ? [...StateStore.state.allProspects]
                : await ProspectManager.fetchProspects();
            StateStore.state.allProspects = Array.isArray(prospects) ? prospects : [];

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
                const allProspects = Array.isArray(StateStore.state.allProspects) ? StateStore.state.allProspects : [];
                const filtered = Utils.filterCollection(
                    allProspects,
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
            tbody.addEventListener('click', async (e) => {
                const target = e.target;
                const actionEl = e.target.closest('[data-action="convert"]');
                if (actionEl) {
                    const id = parseInt(actionEl.dataset.id);
                    ProspectManager.convertProspect(id);
                    return;
                }

                const exportAction = target.closest('[data-action="export-to-tour"]');
                if (exportAction) {
                    const prospectId = exportAction.dataset.id;
                    const prospectData = StateStore.state.allProspects.find(p => p.id == prospectId);
                    
                    if (prospectData) {
                        await TourManager.startTourFromProspect(prospectData);
                    }
                }
            });
        }
    },

    _renderRows(prospects, isDiscreetMode) {
        if (!Array.isArray(prospects)) return '';

        const statusStyles = {
            'Nouveau': { color: '#3498db', icon: 'fa-star' },
            'Contacté': { color: '#f1c40f', icon: 'fa-phone' },
            'En négociation': { color: '#e67e22', icon: 'fa-comments' },
            'Converti': { color: '#2ecc71', icon: 'fa-check-circle' },
            'Abandonné': { color: '#95a5a6', icon: 'fa-times-circle' }
        };

        return prospects.map(p => {
            const statusInfo = statusStyles[p.statut] || { color: '#bdc3c7', icon: 'fa-question-circle' };
            return `
                <tr data-prospect-id="${p.id}">
                    <td>${p.nom || 'N/A'}</td>
                    <td>${p.localite || 'N/A'}</td>
                    <td>
                        <span class="badge" style="background-color: ${statusInfo.color}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.8em;">
                            <i class="fas ${statusInfo.icon}" style="margin-right: 5px;"></i>${p.statut}
                        </span>
                    </td>
                    <td class="actions" style="text-align: right;">
                        <button class="btn-secondary btn-sm" data-action="convert" data-id="${p.id}" title="Convertir en partenaire">
                            <i class="fas fa-sync-alt"></i> Convertir
                        </button>
                        <button class="btn-info btn-sm" data-action="export-to-tour" data-id="${p.id}" title="Créer un tour pour ce prospect">
                            <i class="fas fa-route"></i> Export to Tour
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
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
        const prospects = Array.isArray(StateStore.state.allProspects) ? StateStore.state.allProspects : [];
        tbody.innerHTML = this._renderRows(prospects, isDiscreetMode);
        console.log("[ProspectsTab] Vue des données rafraîchie.");
    }
};

window.ProspectsTab = ProspectsTab;
