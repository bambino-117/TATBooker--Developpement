/**
 * webapp/js/components/partnersTab.js
 * Composant autonome pour la gestion de la vue Partenaires.
 */
console.log("[Component] partnersTab.js: Chargement du composant Partenaires...");

const PartnersTab = {
    /**
     * @param {object} [options] - Options de rendu, peut contenir { filter: string }.
     */
    async render(options = {}) {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        console.log("[PartnersTab] Initialisation du rendu...");
        
        const discreetModeSetting = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
        const isDiscreetMode = discreetModeSetting === 'True';

        let partners = Array.isArray(StateStore.state.allPartners) && StateStore.state.allPartners.length > 0
            ? [...StateStore.state.allPartners]
            : await PartnerManager.fetchPartners();
        partners = Array.isArray(partners) ? partners : [];
        StateStore.state.allPartners = partners;
        let restoredFilterValue = StateStore.state.restoredPartnerFilter || '';

        // Si un filtre a été restauré, on l'applique
        if (restoredFilterValue && !options.filter) {
            console.log(`[PartnersTab] Application du filtre de session restauré: "${restoredFilterValue}"`);
            partners = Utils.filterCollection(partners, restoredFilterValue.toLowerCase(), ['nom', 'localite', 'type']);
            delete StateStore.state.restoredPartnerFilter; // Nettoyer pour ne pas réappliquer
        }

        // Si un filtre est passé via le routeur (ex: depuis le dashboard)
        if (options.filter) {
            console.log(`[PartnersTab] Application du filtre de navigation: "${options.filter}"`);
            if (options.filter === 'expiring') {
                // Logique pour filtrer les contrats expirant bientôt (ex: dans les 30 jours)
                const thirtyDaysFromNow = new Date();
                thirtyDaysFromNow.setDate(thirtyDaysFromNow.getDate() + 30);

                partners = partners.filter(p => p.contrat_fin && new Date(p.contrat_fin) < thirtyDaysFromNow);
            }
        }

        try {
            viewport.innerHTML = `
                <style>
                    .favorite-star { cursor: pointer; color: #ccc; font-size: 1.2em; transition: color 0.2s ease-in-out; } 
                    .favorite-star.favorited { color: gold; text-shadow: 0 0 5px rgba(255, 215, 0, 0.5); }
                    .ubo-warning-badge { background-color: var(--status-warning); color: #000; padding: 2px 6px; border-radius: 4px; font-size: 0.65rem; font-weight: bold; margin-left: 8px; vertical-align: middle; cursor: help; }
                </style>
                <div class="partners-view fade-in">
                    <div class="view-header" style="margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; gap: 20px;">
                        <h2 style="margin:0; flex-shrink: 0;">Gestion des Partenaires</h2>
                        <div class="search-container" style="flex: 1; max-width: 400px;">
                            ${TemplateService.searchEntry('partners-search-input', 'Filtrer par nom, ville ou type...', restoredFilterValue)}
                        </div>
                        <button class="btn-primary" id="btn-partner-add" style="padding: 8px 16px; border-radius: 6px;">+ Ajouter</button>
                    </div>
                    <div class="table-container">
                        <table class="data-table" id="partners-table">
                            <thead>
                                <tr>
                                    <th style="width: 50px;">Détail</th>
                                    <th data-sort="nom">Nom</th>
                                    <th data-sort="localite">Localité</th>
                                    <th data-sort="type">Type</th>
                                    <th style="text-align: right;">Actions</th>
                                </tr>
                            </thead>
                            <tbody id="partners-tbody">
                                ${this._renderRows(partners, isDiscreetMode)}
                            </tbody>
                        </table>
                    </div>
                </div>`;

            // Liaison des événements (Objectif V2.90)
            this.bindEvents(viewport, isDiscreetMode);

            // Initialisation du tri (Standard V2.93)
            PartnerManager.initTableSorting('#partners-table');

            console.log("[PartnersTab] Rendu terminé.");
        } catch (e) {
            console.error("[PartnersTab] Error rendering:", e);
            UiService.showToast("Erreur lors du chargement des partenaires.", "error");
        }
    },

    /**
     * Attache les écouteurs d'événements aux éléments du DOM injectés.
     */
    bindEvents(container, isDiscreetMode) {
        // 1. Bouton Ajouter
        const addBtn = container.querySelector('#btn-partner-add');
        if (addBtn) addBtn.addEventListener('click', () => FormTab.render());

        // 2. Recherche locale
        const searchInput = container.querySelector('#partners-search-input');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                const query = e.target.value.toLowerCase();
                const allPartners = Array.isArray(StateStore.state.allPartners) ? StateStore.state.allPartners : [];
                const filtered = Utils.filterCollection(
                    allPartners,
                    query,
                    ['nom', 'localite', 'type']
                );
                const tbody = container.querySelector('#partners-tbody');
                if (tbody) tbody.innerHTML = this._renderRows(filtered, isDiscreetMode);
            });
        }

        // 3. Actions du tableau (Délégation d'événements sur le tbody)
        const tbody = container.querySelector('#partners-tbody');
        if (tbody) {
            tbody.addEventListener('click', (e) => {
                const actionEl = e.target.closest('[data-action]');
                if (!actionEl) return;

                const action = actionEl.dataset.action;
                const id = parseInt(actionEl.dataset.id);

                if (action === 'favorite') this.toggleFavorite(id);
                if (action === 'detail') this.showDetail(id);
                if (action === 'negotiate') this.handleNegotiation(id, actionEl.dataset.price);
            });
        }
    },

    _renderRows(partners, isDiscreetMode) {
        const userRole = StateStore.state.currentUser?.role;
        const canManageUbo = ['Admin', 'Company'].includes(userRole);
        const safePartners = Array.isArray(partners) ? partners : [];

        return safePartners.map(p => {
            // Calcul de l'alerte d'expiration UBO (Seuil de 5 ans RGPD)
            let uboAlertHtml = '';
            if (canManageUbo && p.ubo_nom && p.updated_at) {
                // Utilisation suggérée d'un utilitaire de date
                const yearsSinceUpdate = Utils.getYearsSince(p.updated_at);
                if (yearsSinceUpdate > 4.5) {
                    uboAlertHtml = `<span class="ubo-warning-badge" title="Données UBO expirant bientôt (Seuil 5 ans RGPD - Veuillez renouveler le consentement)">⚠️ UBO</span>`;
                }
            }

            return TemplateService.partnerRow(p, uboAlertHtml, isDiscreetMode);
        }).join('');
    },

    async toggleFavorite(partnerId) {
        await PartnerManager.toggleFavoritePartner(partnerId);
    },

    async handleNegotiation(partnerId, currentPrice) {
        await PartnerManager.handleNegotiation(partnerId, currentPrice);
    },

    showDetail(partnerId) {
        console.log(`[PartnersTab-Detail] Ouverture modale pour ID: ${partnerId}`);
        const userRole = StateStore.state.currentUser?.role;
        const partner = StateStore.state.allPartners.find(p => p.id === partnerId);
        if (!partner) return;

        // Log de l'action pour le suivi de session
        SessionManager.logAction('partner_view', { id: partner.id, name: partner.nom });

        // Utilisation du nouveau TemplateService pour générer le contenu
        const modalContent = TemplateService.partnerDetail(partner, userRole);

        // Appel à un ModalService générique
        ModalService.show({
            title: `Fiche Partenaire`,
            content: modalContent,
            onDisplay: (modalElement) => {
                // Attacher l'événement au bouton "Éditer" s'il existe
                const editBtn = modalElement.querySelector('#partner-edit-btn');
                if (editBtn) editBtn.addEventListener('click', () => FormTab.render(partner.id));
            }
        });
    },

    /**
     * Rafraîchit uniquement les lignes du tableau.
     * Appelé par PartnerManager après un tri ou une modification.
     */
    async updateView() {
        const tbody = document.getElementById('partners-tbody');
        if (!tbody) return;

        const discreetModeSetting = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
        const isDiscreetMode = discreetModeSetting === 'True';

        const partners = Array.isArray(StateStore.state.allPartners) ? StateStore.state.allPartners : [];
        tbody.innerHTML = this._renderRows(partners, isDiscreetMode);
        console.log("[PartnersTab] Vue des données rafraîchie.");
    }
};

window.PartnersTab = PartnersTab;
