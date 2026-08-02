/**
 * webapp/js/components/tourTab.js
 * Composant autonome pour la gestion de la vue Tour.
 */
console.log("[Component] tourTab.js: Chargement du composant Tour...");

const TourTab = {
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        console.log("[TourTab] Initialisation du rendu...");
        const allPartners = Array.isArray(StateStore.state.allPartners) ? StateStore.state.allPartners : [];
        if (allPartners.length === 0) {
            console.log("[TourTab] Chargement des partenaires depuis l'API (cache vide)...");
            try {
                await PartnerManager.fetchPartners();
            } catch (e) {
                console.error('[TourTab] Erreur de chargement des partenaires :', e);
                UiService.showToast('Erreur de chargement des localités', 'error');
            }
        }

        console.log("[TourTab] Appel de renderTourUI.");
        this.renderTourUI();
    },

    renderTourUI() {
        const viewport = document.getElementById('app-viewport');
        const t = StateStore.state.tour || { step: 0, locality: '', housing: null, activity: null, startDate: '', endDate: '', activityDate: '', clientName: '' };
        console.log(`[TourTab-UI] Rendu de l'étape ${t.step}.`);
        if (!viewport) return;

        viewport.innerHTML = `
            <div class="tour-container fade-in">
                <div class="tour-stepper">
                    <div class="step ${t.step >= 0 ? 'active' : ''}">1. Localité</div>
                    <div class="step ${t.step >= 1 ? 'active' : ''}">2. Sélection</div>
                    <div class="step ${t.step >= 2 ? 'active' : ''}">3. Validation</div>
                </div>

                <div id="tour-content" class="tour-content-box">
                    ${this._getTourStepHTML()}
                </div>
            </div>
        `;
        console.log("[TourTab-UI] Liaison des événements du tour.");
        this._bindTourEvents();
        this.bindEvents(viewport);
    },

    _getTourStepHTML() {
        const t = StateStore.state.tour || { step: 0, locality: '', housing: null, activity: null, startDate: '', endDate: '', activityDate: '', clientName: '' };
        console.log(`[TourTab-HTML] Génération HTML pour l'étape ${t.step}.`);
        switch (t.step) {
            case 0:
                return `
                    <div class="step-view center-content">
                        <h3>Où souhaitez-vous organiser ce tour ?</h3>
                        <div class="locality-selector-container">
                            <div class="locality-selector">
                                <input type="text" id="tour-locality-input" placeholder="Entrez une ville (ex: Cape Town)..." value="${t.locality}" autocomplete="off">
                                <button id="tour-next-btn" class="btn-primary" ${!t.locality ? 'disabled' : ''} data-action="next-step">Continuer</button>
                            </div>
                            <div id="locality-suggestions" class="suggestions-dropdown glass-aero"></div>
                        </div>
                    </div>`;
            case 1:
                return `
                    <div class="step-view">
                        <div class="view-header" style="margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center;">
                            <h3 style="margin:0;">Composez votre itinéraire à ${t.locality}</h3>
                            <button class="btn-secondary" data-action="prev-step">Retour</button>
                        </div>

                        <div class="date-range-picker glass-aero" style="margin-bottom: 20px;">
                            <div class="date-input-row">
                                <label>Date d'arrivée</label>
                                <input type="date" id="tour-start-date" value="${t.startDate || ''}">
                            </div>
                            <div class="date-input-row">
                                <label>Date de départ</label>
                                <input type="date" id="tour-end-date" value="${t.endDate || ''}">
                            </div>
                            <div style="display: flex; align-items: flex-end; gap: 10px;">
                                <button class="btn-secondary" id="check-availability-btn" style="padding: 8px 15px;">Vérifier Disponibilité</button>
                                <span id="availability-status" style="font-size: 0.85rem; font-weight: 600;"></span>
                            </div>
                        </div>

                        <div class="selection-summary glass-aero" style="padding:15px; margin-bottom:20px; display:flex; gap:20px; font-size: 0.9rem; align-items: center;">
                            <div style="flex:1">⌂ <b>Hébergement :</b> ${t.housing ? t.housing.nom : '<span style="color:var(--text-dim)">Non sélectionné</span>'}</div>
                            <div style="flex:1">⎈ <b>Activité :</b> ${t.activity ? t.activity.nom : '<span style="color:var(--text-dim)">Non sélectionnée</span>'}</div>
                            <button class="btn-secondary" style="padding: 5px 10px; font-size: 0.8rem;" data-action="reset-tour">Réinitialiser</button>
                        </div>
                        
                        <div id="tour-partners-list" class="dashboard-grid tour-grid">
                            <div class="loading-spinner">Chargement des partenaires...</div>
                        </div>

                        <div style="margin-top:30px; text-align:right;">
                            <button id="tour-continue-btn" class="btn-primary" data-action="next-step" ${!(t.housing || t.activity) ? 'disabled' : ''}>Passer au Résumé</button>
                        </div>
                    </div>`;
            case 2:
                return `
                    <div class="step-view center-content">
                        <h3>Résumé de votre Itinéraire</h3>
                        <div class="summary-card glass-aero">
                            <p><strong>📍 Localité :</strong> ${t.locality}</p>
                            <p><strong>⌂ Hébergement :</strong> ${t.housing ? t.housing.nom : ''} <br><small>(du ${t.startDate} au ${t.endDate})</small></p>
                            <p><strong>⎈ Activité :</strong> ${t.activity ? t.activity.nom : ''}</p>
                        </div>

                        <div class="client-info glass-aero" style="margin-top:20px; padding:15px; width:100%; max-width:400px; text-align: left;">
                            <label for="tour-client-name" style="display:block; margin-bottom:8px; font-weight:bold;">Nom du Client :</label>
                            <input type="text" id="tour-client-name" placeholder="Ex: Jean Dupont" style="width:100%; padding:10px; border-radius:6px; border:1px solid var(--border-color); background:var(--bg-card); color:inherit;" value="${t.clientName || ''}">
                        </div>

                        <div class="actions" style="margin-top:20px; display:flex; gap:10px;">
                            <button class="btn-secondary" data-action="prev-step">Modifier</button>
                            <button class="btn-primary" data-action="finalize-tour">Valider & Générer PDF</button>
                        </div>
                    </div>`;
            default:
                return '';
        }
    },

    async _bindTourEvents() {
        console.log("[TourTab-Events] Délégation de la liaison des événements au TourManager...");
        await TourManager.bindTourEvents();
    },

    bindEvents(container) {
        container.addEventListener('click', (e) => {
            const actionEl = e.target.closest('[data-action]');
            if (!actionEl) return;

            const action = actionEl.dataset.action;
            if (action === 'next-step') TourManager.nextTourStep();
            if (action === 'prev-step') TourManager.prevTourStep();
            if (action === 'reset-tour') TourManager.resetTourSelection();
            if (action === 'finalize-tour') TourManager.finalizeTour();
        });
    }
};

window.TourTab = TourTab;
