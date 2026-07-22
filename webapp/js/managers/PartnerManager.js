/**
 * PartnerManager - Gestion de la logique métier des partenaires
 */
const PartnerManager = {
    
    // État interne pour la gestion du tri
    _sortConfig: { column: 'nom', direction: 'asc' },

    /**
     * Initialise le tri automatique sur les en-têtes d'un tableau.
     * Recherche les éléments 'th' possédant l'attribut 'data-sort'.
     * @param {string} tableSelector - Sélecteur CSS du tableau cible.
     */
    initTableSorting(tableSelector = '#partners-table') {
        const table = document.querySelector(tableSelector);
        if (!table) return;

        console.log(`[PartnerManager] Initialisation du tri pour la table: ${tableSelector}`);
        table.querySelectorAll('th[data-sort]').forEach(th => {
            th.style.cursor = 'pointer';
            th.title = "Cliquer pour trier cette colonne";
            
            th.onclick = (e) => {
                e.preventDefault();
                const column = th.getAttribute('data-sort');
                this.sortPartners(column);
            };
        });

        // Initialisation visuelle des icônes
        this.updateSortVisuals(tableSelector);
    },

    /**
     * Trie la liste globale des partenaires et demande le rafraîchissement de la vue.
     * @param {string} column - La clé de l'objet partenaire (ex: 'nom', 'localite').
     */
    sortPartners(column) {
        const store = window.StateStore;
        const partners = store?.state?.allPartners;
        if (!partners || partners.length === 0) return;
        console.log(`[PartnerManager] Tri des partenaires par colonne: ${column}`);

        // Inversion de la direction si on trie sur la même colonne
        if (this._sortConfig.column === column) {
            this._sortConfig.direction = this._sortConfig.direction === 'asc' ? 'desc' : 'asc';
        } else {
            this._sortConfig.column = column;
            this._sortConfig.direction = 'asc';
        }

        const dir = this._sortConfig.direction === 'asc' ? 1 : -1;

        partners.sort((a, b) => {
            let valA = (a[column] || '').toString().toLowerCase();
            let valB = (b[column] || '').toString().toLowerCase();

            if (valA < valB) return -1 * dir;
            if (valA > valB) return 1 * dir;
            return 0;
        });

        // Mise à jour visuelle des en-têtes
        this.updateSortVisuals();

        // Rafraîchir l'affichage du tableau
        if (window.PartnersTab && typeof window.PartnersTab.updateView === 'function') {
            window.PartnersTab.updateView();
        } else if (window.PartnersTab && typeof window.PartnersTab.render === 'function') {
            window.PartnersTab.render();
        }
    },

    /**
     * Met à jour les indicateurs visuels de tri dans les en-têtes du tableau.
     */
    updateSortVisuals(tableSelector = '#partners-table') {
        const table = document.querySelector(tableSelector);
        if (!table) return;
        console.log(`[PartnerManager] Mise à jour des indicateurs visuels de tri pour: ${tableSelector}`);

        table.querySelectorAll('th[data-sort]').forEach(th => {
            const column = th.getAttribute('data-sort');
            const existing = th.querySelector('.sort-indicator');
            if (existing) existing.remove();

            const icon = document.createElement('span');
            icon.className = 'sort-indicator';
            icon.textContent = this._getSortIndicator(column);
            th.appendChild(icon);
        });
    },

    _getSortIndicator(column) {
        if (this._sortConfig.column !== column) return '↕';
        return this._sortConfig.direction === 'asc' ? '↑' : '↓';
    },

    async managePartnerTypes() {
        console.log("[PartnerManager] Ouverture de la modale de gestion des types de partenaires.");
        const types = await ApiService.getPartnerTypes();
        const userRole = window.StateStore?.state?.currentUser?.role;
        const canDelete = ['Admin', 'Company'].includes(userRole);

        const modal = document.createElement('div');
        modal.className = 'preview-modal-overlay glass-aero fade-in';
        modal.style.zIndex = "10002";
        modal.innerHTML = `
            <div class="preview-modal-content glass-aero" style="max-width: 400px;">
                <h3>Gestion des Types</h3>
                <div id="type-list-container" class="custom-scroll" style="margin: 20px 0; max-height: 200px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px;">
                    ${types.map(t => `
                        <div style="display:flex; justify-content:space-between; align-items:center; padding: 8px 12px; background: var(--hover-bg); border-radius: 6px;">
                            <span>${t}</span>
                            ${canDelete ? `<button class="btn-icon btn-delete" data-action="delete-type" data-type="${t}" title="Supprimer">✕</button>` : ''}
                        </div>
                    `).join('')}
                </div>
                <div style="display:flex; gap:10px; margin-top:20px;">
                    <input type="text" id="new-type-input" placeholder="Nouveau type..." style="flex:1;">
                    <button class="btn-primary" id="btn-add-type">Ajouter</button>
                </div>
                <div style="margin-top:20px; text-align:right;">
                    <button class="btn-secondary" id="btn-close-types">Fermer</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);

        // Liaison des événements sans onclick inline
        modal.querySelector('#btn-add-type').onclick = () => this.addPartnerType();
        modal.querySelector('#btn-close-types').onclick = () => modal.remove();
        modal.querySelectorAll('[data-action="delete-type"]').forEach(btn => {
            btn.onclick = () => this.deletePartnerType(btn.dataset.type);
        });
    },

    async addPartnerType() {
        const input = document.getElementById('new-type-input');
        const newType = input?.value.trim();
        console.log(`[PartnerManager] Tentative d'ajout du type: ${newType}`);
        if (!newType) return;

        let types = await ApiService.getPartnerTypes();
        if (types.includes(newType)) {
            UiService.showToast("Ce type existe déjà", "warning");
            return;
        }

        types.push(newType);
        await ApiService.savePartnerTypes(types);
        
        document.querySelector('.preview-modal-overlay')?.remove();
        await this.managePartnerTypes();
        UiService.showToast(`Type "${newType}" ajouté`, "success");
    },

    async deletePartnerType(typeName) {
        console.log(`[PartnerManager] Demande de suppression du type: ${typeName}`);
        TemplateService.showConfirm(
            "Supprimer le type",
            `Voulez-vous vraiment supprimer le type "${typeName}" ? Cette action est irréversible.`,
            async () => {
                let types = await ApiService.getPartnerTypes();
                types = types.filter(t => t !== typeName);
                await ApiService.savePartnerTypes(types);
                document.querySelector('.preview-modal-overlay')?.remove();
                await this.managePartnerTypes();
                UiService.showToast(`Type "${typeName}" supprimé`, "info");
            }
        );
    },

    async toggleFavoritePartner(partnerId) {
        const store = window.StateStore;
        const partnerIndex = store?.state?.allPartners?.findIndex(p => p.id === partnerId);
        if (partnerIndex > -1) {
            console.log(`[PartnerManager] Basculement du statut favori pour le partenaire ID: ${partnerId}`);
            const partner = store.state.allPartners[partnerIndex];
            const newFavoriteStatus = !partner.isFavorite;
            try {
                const success = await ApiService.toggleFavoritePartner(partnerId, newFavoriteStatus);
                if (success) {
                    partner.isFavorite = newFavoriteStatus;
                    UiService.showToast(`Partenaire "${partner.nom}" ${newFavoriteStatus ? 'ajouté aux favoris' : 'retiré des favoris'}`, 'info');
                    return true;
                }
            } catch (e) {
                UiService.showToast("Erreur lors de la mise à jour des favoris", "error");
            }
        }
        return false;
    },

    /**
     * Récupère la liste des partenaires et met à jour le StateStore.
     * (Étape 3 de l'Obj 55)
     */
    async fetchPartners() {
        console.log("[PartnerManager] Récupération de la liste des partenaires...");
        try {
            const partners = await ApiService.getPartners();
            if (window.StateStore) {
                StateStore.state.allPartners = partners;
            }
            // Rafraîchissement conditionnel de la vue si l'onglet est actif
            if (window.PartnersTab && typeof window.PartnersTab.updateView === 'function') {
                window.PartnersTab.updateView();
            }
            return partners;
        } catch (e) {
            console.error("[PartnerManager] Erreur lors du fetch:", e);
            return [];
        }
    },

    async handleNegotiation(partnerId, currentPrice) {
        try {
            console.log(`[PartnerManager] Demande de négociation pour le partenaire ID: ${partnerId}, prix actuel: ${currentPrice}`);
            const discount = 10; // Valeur par défaut
            const proposal = await ApiService.call('requestPriceNegotiation', partnerId, parseFloat(currentPrice), discount);
            
            if (proposal && proposal.token) {
                UiService.showToast(`Négociation initiée : Nouveau prix estimé ${proposal.new_total} EUR`, "success");
                return proposal;
            }
        } catch (e) {
            UiService.showToast("Erreur lors de la négociation.", "error");
        }
        return null;
    },

    async savePartner(partnerData) {
        try {
            console.log(`[PartnerManager] Tentative de sauvegarde du partenaire: ${partnerData.nom}`);
            UiService.updateNetworkActivity(1);
            const success = await ApiService.savePartner(partnerData);
            UiService.updateNetworkActivity(-1);

            // Accepter 0 comme succès (cas d'un UPDATE sans changement de données)
            if (success !== null && success !== undefined && success !== false) {
                UiService.showToast(`Données enregistrées avec succès`, "success");
                return true;
            }
        } catch (e) {
            UiService.updateNetworkActivity(-1);
            UiService.showToast("Erreur lors de l'enregistrement", "error");
        }
        return false;
    },

    /**
     * Affiche la modale de détail pour un partenaire.
     * @param {number} partnerId - L'ID du partenaire.
     */
    async showPartnerDetail(partnerId) {
        console.log(`[PartnerManager] Ouverture modale pour ID: ${partnerId}`);
        const partner = StateStore.state.allPartners.find(p => p.id === partnerId);
        if (!partner) return;
        if (window.ModalService && typeof window.ModalService.showPartnerDetailModal === 'function') {
            ModalService.showPartnerDetailModal(partner);
        } else {
            console.error("[PartnerManager] ModalService.showPartnerDetailModal non disponible.");
            UiService.showToast("Service de modale non chargé.", "error");
        }
    }
};

window.PartnerManager = PartnerManager;