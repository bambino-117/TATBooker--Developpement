/**
 * TourManager - Gère la logique complexe de création et de gestion des tours.
 * Extrait de app.js conformément à la roadmap.
 */
const TourManager = {

    STORAGE_KEY: 'tat_tour_sessions', // Clé pour le localStorage

    // Helper pour accéder à l'état de gestion des tours
    get toursState() {
        if (!StateStore.state.tours) {
            this.loadSessions(); // Tente de charger depuis le localStorage
        }
        if (!StateStore.state.tours) {
            StateStore.state.tours = { sessions: [], activeSessionId: null };
        }
        return StateStore.state.tours;
    },

    // Helper pour accéder à la session de tour active
    get activeTourState() {
        const { sessions, activeSessionId } = this.toursState;
        if (!activeSessionId) return null;
        return sessions.find(s => s.id === activeSessionId);
    },

    /**
     * Sauvegarde les sessions de tour actuelles dans le localStorage.
     * Les objets partenaires sont réduits à leur ID pour alléger le stockage.
     */
    saveSessions() {
        try {
            const stateToSave = JSON.parse(JSON.stringify(this.toursState));
            stateToSave.sessions.forEach(session => {
                if (session.housing) session.housing = { id: session.housing.id };
                if (session.activity) session.activity = { id: session.activity.id };
            });
            localStorage.setItem(this.STORAGE_KEY, JSON.stringify(stateToSave));
            console.log('[TourManager] Sessions de tour sauvegardées dans localStorage.');
        } catch (e) {
            console.error('[TourManager] Erreur lors de la sauvegarde des sessions:', e);
        }
    },

    /**
     * Charge les sessions de tour depuis le localStorage et les "réhydrate".
     * Doit être appelé après le chargement des partenaires dans StateStore.
     */
    loadSessions() {
        try {
            const savedState = localStorage.getItem(this.STORAGE_KEY);
            if (savedState) {
                const parsed = JSON.parse(savedState);
                if (parsed && Array.isArray(parsed.sessions)) {
                    // Réhydrater les partenaires à partir de leurs IDs
                    parsed.sessions.forEach(session => {
                        if (session.housing?.id) session.housing = StateStore.state.allPartners.find(p => p.id === session.housing.id) || null;
                        if (session.activity?.id) session.activity = StateStore.state.allPartners.find(p => p.id === session.activity.id) || null;
                    });
                    StateStore.state.tours = parsed;
                    console.log('[TourManager] Sessions de tour chargées et réhydratées depuis localStorage.');
                }
            }
        } catch (e) {
            console.error('[TourManager] Erreur lors du chargement des sessions:', e);
            localStorage.removeItem(this.STORAGE_KEY); // Nettoyer en cas d'erreur
        }
    },

    /**
     * Supprime toutes les sessions de tour du localStorage et de l'état.
     * Appelé depuis l'onglet Paramètres.
     */
    async clearAllTourSessions() {
        try {
            // Vider le localStorage
            localStorage.removeItem(this.STORAGE_KEY);

            // Réinitialiser l'état dans StateStore
            StateStore.state.tours = { sessions: [], activeSessionId: null };
            
            console.log('[TourManager] Toutes les sessions de tour ont été effacées.');
            UiService.showToast('Toutes les sessions de tour en cours ont été effacées.', 'success');

            // Si l'utilisateur est sur l'onglet tour, le rediriger pour éviter un état incohérent
            if (StateStore.state.activeTab === 'tour') {
                await Router.navigateTo('dashboard');
            }
        } catch (e) {
            console.error('[TourManager] Erreur lors du nettoyage des sessions:', e);
            UiService.showToast('Erreur lors du nettoyage des sessions.', 'error');
        }
    },

    /**
     * Crée une nouvelle session de tour, la rend active et retourne son ID.
     * @param {object} initialData - Données initiales pour la session.
     * @returns {string} L'ID de la nouvelle session.
     */
    _createTourSession(initialData = {}) {
        const newId = `tour_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        const newSession = {
            id: newId,
            step: 0,
            locality: '',
            housing: null,
            activity: null,
            startDate: '',
            endDate: '',
            activityDate: '',
            clientName: '',
            ...initialData
        };
        this.toursState.sessions.push(newSession);
        this.toursState.activeSessionId = newId;
        console.log(`[TourManager] Nouvelle session de tour créée : ${newId}`);
        this.saveSessions();
        return newId;
    },

    /**
     * Change la session de tour active.
     * @param {string} sessionId - L'ID de la session à activer.
     */
    async setActiveTourSession(sessionId) {
        if (this.toursState.sessions.some(s => s.id === sessionId)) {
            this.toursState.activeSessionId = sessionId;
            console.log(`[TourManager] Passage à la session de tour : ${sessionId}`);
            this.saveSessions();
            await Router.navigateTo('tour'); // Re-render the tour tab
        }
    },

    /**
     * Démarre une nouvelle session de tour vierge.
     */
    async startBlankTour() {
        this._createTourSession({ clientName: 'Nouveau Tour' });
        await Router.navigateTo('tour');
    },

    /**
     * Démarre la création d'un tour à partir d'une fiche prospect.
     * @param {object} prospectData - Les données du prospect.
     */
    async startTourFromProspect(prospectData) {
        console.log(`[TourManager] Création d'un onglet de tour depuis le prospect ID: ${prospectData.id}`);
        
        // Vérifie si un tour pour ce prospect est déjà ouvert
        const existingTour = this.toursState.sessions.find(s => s.prospectId === prospectData.id);
        if (existingTour) {
            await this.setActiveTourSession(existingTour.id);
            UiService.showToast(`L'onglet pour ${prospectData.nom} est déjà ouvert.`, 'info');
            return;
        }

        // Crée une nouvelle session
        this._createTourSession({
            clientName: prospectData.nom || 'Nouveau Tour',
            prospectId: prospectData.id // Lie la session au prospect
        });

        // Bascule vers l'onglet de tour et notifie
        await Router.navigateTo('tour');
        UiService.showToast(`Nouvel onglet de tour créé pour ${prospectData.nom}.`, 'info');
    },

    /**
     * Ajoute un partenaire au tour en cours.
     * Gère la localité et le type de partenaire (hébergement/activité).
     * @param {number} partnerId - L'ID du partenaire à ajouter.
     */
    async addPartnerToTour(partnerId) {
        const partner = StateStore.state.allPartners.find(p => p.id === partnerId);
        if (!partner) return;

        const t = this.activeTourState;
        if (!t) return;

        // Si le tour n'a pas encore de localité, on l'initialise
        if (t.step === 0 && !t.locality) { // Ne définit la localité qu'à l'étape 0
            t.locality = partner.localite;
            UiService.showToast(`Localité fixée sur : ${partner.localite}`, 'info');
        } else if (t.locality.toLowerCase() !== partner.localite.toLowerCase()) {
            UiService.showToast(`Ce partenaire est à ${partner.localite}, mais votre tour est à ${t.locality}.`, 'error');
            return;
        }

        // Détection automatique du type
        if (partner.type === 'Hébergement') {
            t.housing = partner;
        } else {
            t.activity = partner;
        }

        UiService.showToast(`${partner.nom} ajouté au tour !`, 'success');
        this.saveSessions();
        await Router.navigateTo('tour'); // Re-render TourTab
    },

    /**
     * Lie les événements UI spécifiques à l'étape actuelle du tour. 
     * Cette méthode est appelée par TourTab.render().
     */
    async bindTourEvents() {
        const t = this.activeTourState;
        if (!t) return; // Pas de session active, rien à lier

        if (t.step === 0) {
            const input = document.getElementById('tour-locality-input');
            const nextBtn = document.getElementById('tour-next-btn');
            const suggestions = document.getElementById('locality-suggestions');

            if (input && nextBtn && suggestions) {
                // Extraire les localités uniques de la DB
                const localities = [...new Set(StateStore.state.allPartners.map(p => p.localite).filter(l => l))];

                // Séparer les localités favorites des autres
                const favoriteLocalities = [...new Set(StateStore.state.allPartners.filter(p => p.isFavorite).map(p => p.localite).filter(l => l))];
                const nonFavoriteLocalities = localities.filter(l => !favoriteLocalities.includes(l));

                input.addEventListener('input', () => {
                    const val = input.value.trim().toLowerCase();
                    const exists = localities.some(l => l.toLowerCase() === val);

                    if (val === '') {
                        input.classList.remove('invalid');
                        nextBtn.disabled = true;
                        suggestions.classList.remove('show');
                    } else if (!exists) {
                        input.classList.add('invalid');
                        nextBtn.disabled = true;

                        // Filtrer les suggestions
                        let matches = [];
                        const favMatches = favoriteLocalities.filter(l => l.toLowerCase().includes(val));
                        const nonFavMatches = nonFavoriteLocalities.filter(l => l.toLowerCase().includes(val));

                        matches = [...favMatches, ...nonFavMatches.filter(l => !favMatches.includes(l))]; // Ensure no duplicates
                        if (matches.length > 0) {
                            suggestions.innerHTML = matches.map(m => `
                                <div class="suggestion-item" data-action="select-locality" data-value="${m}">${m}</div>
                            `).join('');
                            suggestions.classList.add('show');
                        } else {
                            suggestions.classList.remove('show');
                        }
                    } else {
                        input.classList.remove('invalid');
                        nextBtn.disabled = false;
                        suggestions.classList.remove('show');
                    }
                });

                // Gestion déléguée des clics sur les suggestions (Standard V2.92)
                suggestions.addEventListener('click', (e) => {
                    const item = e.target.closest('[data-action="select-locality"]');
                    if (item) {
                        this.selectLocalitySuggestion(item.dataset.value);
                    }
                });

                // Fermer les suggestions si on clique ailleurs
                document.addEventListener('click', (e) => {
                    if (!input.contains(e.target) && !suggestions.contains(e.target)) {
                        suggestions.classList.remove('show');
                    }
                });
            }
        }

        if (t.step === 1) {
            const checkBtn = document.getElementById('check-availability-btn');
            const startDateInput = document.getElementById('tour-start-date');
            const endDateInput = document.getElementById('tour-end-date');

            if (checkBtn) checkBtn.onclick = () => this.checkTourAvailability();
            
            const clearStatus = () => {
                const statusLabel = document.getElementById('availability-status');
                if (statusLabel) statusLabel.textContent = '';
            };
            if (startDateInput) startDateInput.onchange = clearStatus;
            if (endDateInput) endDateInput.onchange = clearStatus;

            try {
                const partners = await ApiService.getPartners({ locality: t.locality });
                const filtered = partners.filter(p =>
                    (p.type === 'Hébergement' || p.type === 'Activité') &&
                    p.localite && p.localite.toLowerCase() === t.locality.toLowerCase()
                );
                filtered.sort((a, b) => (a.isFavorite === b.isFavorite) ? 0 : a.isFavorite ? -1 : 1);

                const container = document.getElementById('tour-partners-list');
                if (container) {
                    if (filtered.length === 0) {
                        container.innerHTML = `<p class="empty-msg">Aucun partenaire trouvé à ${t.locality}.</p>`;
                    } else {
                        container.innerHTML = filtered.map(p => {
                            const isSelected = (t.housing?.id === p.id) || (t.activity?.id === p.id);
                            return TemplateService.partnerTile(p, isSelected);
                        }).join('');

                        // Liaison des clics pour la sélection (V2.93 - Délégation)
                        container.onclick = (e) => {
                            const tile = e.target.closest('.dashboard-card') || e.target.closest('[onclick*="selectTourPartner"]');
                            const partnerId = tile?.dataset?.id || tile?.getAttribute('data-id');
                            if (partnerId) this.selectTourPartner(parseInt(partnerId));
                        };
                    }
                }
            } catch (e) {
                console.error("[TourManager] Erreur chargement partenaires étape 1:", e);
                UiService.showToast('Erreur lors de la récupération des partenaires', 'error');
            }
        }
    },

    /**
     * Passe à l'étape suivante de l'assistant de tour.
     */
    async nextTourStep() {
        const t = this.activeTourState;
        if (!t) return;

        if (t.step === 0) {
            const input = document.getElementById('tour-locality-input');
            const val = input.value.trim();

            // Double vérification de sécurité
            const localities = [...new Set(StateStore.state.allPartners.map(p => p.localite).filter(l => l))];
            const exists = localities.some(l => l.toLowerCase() === val.toLowerCase());
            if (!val || !exists) {
                UiService.showToast("Veuillez sélectionner une localité valide.", "error");
                return;
            }

            t.locality = val;
        } else if (t.step === 1) {
            // Sauvegarde et Validation des dates et sélections
            const startInput = document.getElementById('tour-start-date');
            const endInput = document.getElementById('tour-end-date');
            if (startInput) t.startDate = startInput.value;
            if (endInput) t.endDate = endInput.value;

            if (!t.startDate || !t.endDate) {
                UiService.showToast("Veuillez sélectionner les dates de séjour", "error");
                return;
            }
            if (!t.housing && !t.activity) {
                UiService.showToast("Veuillez sélectionner au moins un partenaire", "error");
                return;
            }

            // Validation finale des conflits via le moteur Python avant de passer au résumé
            const events = [];
            if (t.housing) {
                events.push({
                    nom: `Hébergement (${t.housing.nom})`,
                    date_debut: t.startDate,
                    date_fin: t.endDate
                });
            }
            if (t.activity) {
                const actDate = t.activityDate || t.startDate;
                events.push({
                    nom: `Activité (${t.activity.nom})`,
                    date_debut: actDate,
                    date_fin: actDate
                });
            }

            const conflicts = await ApiService.checkConflicts(events);
            if (conflicts.length > 0) {
                const c = conflicts[0];
                UiService.showToast(`Progression bloquée : Conflit détecté entre ${c[0].nom} et ${c[1].nom}`, "error");
                return; // Interrompt la progression vers l'étape suivante (résumé)
            }
        }
        t.step++;
        this.saveSessions();
        await Router.navigateTo('tour'); // Re-render TourTab
    },

    /**
     * Gère la sélection d'une suggestion de localité.
     * @param {string} value - La valeur de la suggestion sélectionnée.
     */
    selectLocalitySuggestion(value) {
        const input = document.getElementById('tour-locality-input');
        if (input) {
            input.value = value;
            // Déclencher manuellement la validation
            input.dispatchEvent(new Event('input'));
        }
    },

    /**
     * Revient à l'étape précédente de l'assistant de tour.
     */
    prevTourStep() {
        const t = this.activeTourState;
        if (t && t.step > 0) {
            t.step--;
            this.saveSessions();
            Router.navigateTo('tour'); // Re-render TourTab
        }
    },

    /**
     * Ferme une session de tour.
     * @param {string} sessionId - L'ID de la session à fermer.
     */
    async closeTourSession(sessionId) {
        const { sessions, activeSessionId } = this.toursState;
        const index = sessions.findIndex(s => s.id === sessionId);
        if (index > -1) {
            sessions.splice(index, 1);
            console.log(`[TourManager] Session de tour fermée : ${sessionId}`);

            if (activeSessionId === sessionId) {
                if (sessions.length > 0) {
                    const newActiveIndex = Math.max(0, index - 1);
                    this.toursState.activeSessionId = sessions[newActiveIndex].id;
                } else {
                    this.toursState.activeSessionId = null;
                }
            }
            this.saveSessions();
            await Router.navigateTo('tour');
        }
    },

    /**
     * Réinitialise la sélection de partenaires pour le tour actif.
     */
    resetTourSelection() {
        const t = this.activeTourState;
        if (!t) return;
        t.housing = null;
        t.activity = null;
        this.saveSessions();
        Router.navigateTo('tour'); // Re-render TourTab
        UiService.showToast("Sélection réinitialisée", "info");
    },

    /**
     * Vérifie la disponibilité des partenaires sélectionnés pour les dates données.
     */
    async checkTourAvailability() {
        const t = this.activeTourState;
        if (!t) return;

        const statusLabel = document.getElementById('availability-status');
        if (!statusLabel) return;

        statusLabel.textContent = 'Vérification...';
        statusLabel.style.color = 'var(--text-dim)';

        const startDate = document.getElementById('tour-start-date').value;
        const endDate = document.getElementById('tour-end-date').value;

        if (!startDate || !endDate) {
            statusLabel.textContent = 'Veuillez choisir les dates.';
            statusLabel.style.color = 'var(--status-warning)';
            return;
        }

        const selStart = new Date(startDate);
        const selEnd = new Date(endDate);

        if (selEnd <= selStart) {
            statusLabel.textContent = 'Date de fin > Date de début.';
            statusLabel.style.color = 'var(--status-warning)';
            return;
        }

        try {
            // Préparation des événements pour le moteur de conflits Python
            const events = [];

            if (t.housing) {
                events.push({
                    nom: `Hébergement (${t.housing.nom})`,
                    date_debut: startDate,
                    date_fin: endDate
                });
            }
            if (t.activity) {
                const actDate = t.activityDate || startDate;
                events.push({
                    nom: `Activité (${t.activity.nom})`,
                    date_debut: actDate,
                    date_fin: actDate
                });
            }
            const conflicts = await ApiService.checkConflicts(events);
            if (conflicts.length === 0) {
                statusLabel.textContent = '✅ Cohérence validée (Python Engine)';
                statusLabel.style.color = 'var(--status-success)';
            } else {
                const c = conflicts[0];
                const isLegal = c.some(evt => evt.source === 'legal_calendar');

                if (isLegal) {
                    statusLabel.innerHTML = '<i class="fas fa-calendar-times" style="color: #ff4a4a; margin-right: 8px;"></i>' + 
                                          `Conflit Légal : ${c[0].nom || c[0].summary} chevauche ${c[1].nom || c[1].summary}`;
                } else {
                    statusLabel.textContent = `❌ Conflit : ${c[0].nom} chevauche ${c[1].nom}`;
                }
                statusLabel.style.color = 'var(--status-pending-color)';
                UiService.showToast("Chevauchement détecté dans l'itinéraire", 'warning');
            }
        } catch (e) {
            statusLabel.textContent = 'Erreur de vérification.';
            statusLabel.style.color = 'var(--status-pending-color)';
            console.error('[TourTab] checkTourAvailability error:', e);
        }
    },

    /**
     * Gère la sélection (et le basculement) d'un partenaire dans le tour.
     * @param {number} id - L'ID du partenaire.
     */
    async selectTourPartner(id) {
        const startInput = document.getElementById('tour-start-date');
        const endInput = document.getElementById('tour-end-date');
        const t = this.activeTourState;
        if (!t) return;

        // Sauvegarde des dates avant de re-rendre
        if (startInput) t.startDate = startInput.value;
        if (endInput) t.endDate = endInput.value;

        console.log(`[TourManager-Selection] Sélection du partenaire ID: ${id}.`);

        const partner = StateStore.state.allPartners.find(p => p.id === id);
        if (!partner) return;

        if (partner.type === 'Hébergement') {
            t.housing = (t.housing?.id === partner.id) ? null : partner;
        } else if (partner.type === 'Activité') {
            t.activity = (t.activity?.id === partner.id) ? null : partner;
        }

        this.saveSessions();
        // Re-rendu de la vue Tour via le Router pour mettre à jour l'UI
        await Router.navigateTo('tour');
    },

    /**
     * Lance le processus de finalisation du tour (Aperçu + Sauvegarde).
     */
    async finalizeTour() {
        const t = this.activeTourState;
        if (!t) return;

        const clientName = document.getElementById('tour-client-name')?.value.trim() || '';

        if (!clientName) {
            UiService.showToast('Veuillez saisir le nom du client pour la facture.', 'warning');
            return;
        }
        t.clientName = clientName;
        this.saveSessions();

        App.setStatus('Préparation de la facture...', 'info');

        try {
            const previewData = await ApiService.getTourPreview({
                client_name: clientName,
                housing: t.housing,
                activity: t.activity,
                user_id: StateStore.state.currentUser?.id || 0,
                start_date: t.startDate,
                end_date: t.endDate
            });

            if (!previewData || !previewData.pdf_base64) {
                throw new Error(previewData?.error || 'Échec de la génération de l\'aperçu.');
            }

            this._showPreviewModal(previewData, async () => {
                const fullTourData = {
                    locality: t.locality,
                    housing: t.housing,
                    activity: t.activity,
                    start_date: t.startDate,
                    end_date: t.endDate,
                    activity_date: t.activityDate,
                    user_id: StateStore.state.currentUser?.id || 0,
                    client_name: clientName,
                    html_content: previewData.html_content || null
                };
                await this._executeFinalSave(fullTourData);
            });
        } catch (e) {
            console.error('[TourManager] finalizeTour error:', e);
            UiService.showToast(e.message || 'Erreur lors de la préparation de la facture.', 'error');
        } finally {
            App.setStatus('Prêt');
        }
    },

    /**
     * Affiche la modale d'aperçu PDF.
     */
    _showPreviewModal(previewData, onConfirm) {
        const { pdf_base64, html_content, tour_data } = previewData;
        const clientLabel = (tour_data && tour_data.clientName) || this.activeTourState?.clientName || 'devis';

        const modal = document.createElement('div');
        modal.className = 'preview-modal-overlay glass-aero fade-in';
        modal.innerHTML = `
            <div class="preview-modal-content glass-aero">
                <h3>Aperçu de la Facture</h3>
                <iframe src="data:application/pdf;base64,${pdf_base64}" width="100%" height="500px"></iframe>
                <div class="actions" style="margin-top:15px; display:flex; gap:10px; justify-content: flex-end;">
                    <button class="btn-secondary" onclick="this.closest('.preview-modal-overlay').remove()">Modifier</button>
                    <button class="btn-outline" id="btn-edit-document" style="margin-left: 10px;">
                        <i class="fas fa-edit" style="margin-right: 8px;"></i>Éditer le devis
                    </button>
                    <button class="btn-primary" id="confirm-pdf-save">Confirmer et Sauvegarder</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        document.getElementById('confirm-pdf-save').onclick = async () => {
            modal.remove();
            await onConfirm();
        };
        document.getElementById('btn-edit-document').onclick = () => {
            modal.remove();
            DocumentEditorService.open(
                `Édition du devis : ${clientLabel}`,
                html_content,
                async (modifiedHtml) => {
                    UiService.showToast("Génération du PDF personnalisé...", "info");
                    const fullTourData = this._prepareFullTourData(clientLabel, modifiedHtml);
                    await this._executeFinalSave(fullTourData);
                    const editorModal = document.getElementById('document-editor-modal');
                    if (editorModal) editorModal.closest('.modal-overlay').remove();
                }
            );
        };
    },

    /**
     * Prépare l'objet de données complet du tour à envoyer au backend.
     */
    _prepareFullTourData(clientName, modifiedHtml = null) {
        const t = this.activeTourState;
        if (!t) return null;
        return {
            locality: t.locality,
            housing: t.housing,
            activity: t.activity,
            start_date: t.startDate,
            end_date: t.endDate,
            activity_date: t.activityDate,
            user_id: StateStore.state.currentUser?.id || 0,
            client_name: clientName,
            html_content: modifiedHtml // Envoi du HTML modifié au backend
        };
    },

    /**
     * Exécute l'enregistrement final du fichier et la mise à jour en base.
     * @param {object} fullTourData - L'objet complet contenant les données du tour.
     */
    async _executeFinalSave(fullTourData) {
        const t = this.activeTourState;
        if (!t || !fullTourData) return;

        try {
            const initialFileName = `Facture_${t.locality}_${new Date().toISOString().slice(0,10)}.pdf`;
            const fileTypes = [['PDF Documents', '*.pdf']];
            const file_path = await ApiService.showSaveFileDialog(initialFileName, fileTypes);
            
            if (!file_path) {
                UiService.showToast('Génération de facture annulée.', 'info');
                return;
            }

            const [success, invoice_num] = await ApiService.finalizeTour(fullTourData, file_path);

            if (success) {
                UiService.showToast(`Tour validé et facture ${invoice_num} générée !`, 'success');
                await this.closeTourSession(t.id);
                await Router.navigateTo('dashboard');
            } else {
                UiService.showToast('Erreur lors de la génération de la facture.', 'error');
            }
        } catch (e) {
            console.error('[TourManager] _executeFinalSave error:', e);
            UiService.showToast('Erreur de communication avec le service de facturation.', 'error');
        }
    }
};

window.TourManager = TourManager;