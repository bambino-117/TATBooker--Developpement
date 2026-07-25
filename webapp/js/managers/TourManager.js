/**
 * TourManager - Gère la logique complexe de création et de gestion des tours.
 * Extrait de app.js conformément à la roadmap.
 */
const TourManager = {

    // Helper pour accéder à l'état du tour
    get tourState() {
        return StateStore.state.tour;
    },

    /**
     * Ajoute un partenaire au tour en cours.
     * Gère la localité et le type de partenaire (hébergement/activité).
     * @param {number} partnerId - L'ID du partenaire à ajouter.
     */
    async addPartnerToTour(partnerId) {
        const partner = StateStore.state.allPartners.find(p => p.id === partnerId);
        if (!partner) return;

        const t = this.tourState;

        // Si le tour n'a pas encore de localité, on l'initialise
        if (!t.locality) {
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
        await Router.navigateTo('tour'); // Re-render TourTab
    },

    /**
     * Lie les événements UI spécifiques à l'étape actuelle du tour.
     * Cette méthode est appelée par TourTab.render().
     */
    async bindTourEvents() {
        const t = this.tourState;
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
        const t = this.tourState;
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
        this.tourState.step--;
        Router.navigateTo('tour'); // Re-render TourTab
    },

    /**
     * Réinitialise la sélection de partenaires pour le tour.
     */
    resetTourSelection() {
        this.tourState.housing = null;
        this.tourState.activity = null;
        Router.navigateTo('tour'); // Re-render TourTab
        UiService.showToast("Sélection réinitialisée", "info");
    },

    /**
     * Vérifie la disponibilité des partenaires sélectionnés pour les dates données.
     */
    async checkTourAvailability() {
        const t = this.tourState;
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
        const t = this.tourState;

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

        // Re-rendu de la vue Tour via le Router pour mettre à jour l'UI
        await Router.navigateTo('tour');
    },

    /**
     * Lance le processus de finalisation du tour (Aperçu + Sauvegarde).
     */
    async finalizeTour() {
        const t = this.tourState;
        const clientName = document.getElementById('tour-client-name')?.value.trim() || '';
        
        if (!clientName) {
            UiService.showToast('Veuillez saisir le nom du client pour la facture.', 'warning');
            return;
        }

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
            
            if (!previewData || !previewData.pdf_base64) throw new Error(previewData.error || 'Échec de la génération de l\'aperçu.');
            
            this._showPreviewModal(previewData.pdf_base64, async () => {
                await this._executeFinalSave(clientName);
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
    _showPreviewModal(base64, onConfirm) {
        const modal = document.createElement('div');
        modal.className = 'preview-modal-overlay glass-aero fade-in';
        modal.innerHTML = `
            <div class="preview-modal-content glass-aero">
                <h3>Aperçu de la Facture</h3>
                <iframe src="data:application/pdf;base64,${base64}" width="100%" height="500px"></iframe>
                <div class="actions" style="margin-top:15px; display:flex; gap:10px; justify-content: flex-end;">
                    <button class="btn-secondary" onclick="this.closest('.preview-modal-overlay').remove()">Modifier</button>
                    <button class="btn-primary" id="confirm-pdf-save">Confirmer et Sauvegarder</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        document.getElementById('confirm-pdf-save').onclick = async () => {
            modal.remove();
            await onConfirm();
        };
    },

    /**
     * Exécute l'enregistrement final du fichier et la mise à jour en base.
     */
    async _executeFinalSave(clientName) {
        const t = this.tourState;
        try {
            const initialFileName = `Facture_${t.locality}_${new Date().toISOString().slice(0,10)}.pdf`;
            const fileTypes = [['PDF Documents', '*.pdf']];
            const file_path = await ApiService.showSaveFileDialog(initialFileName, fileTypes);
            
            if (!file_path) {
                UiService.showToast('Génération de facture annulée.', 'info');
                return;
            }

            const [success, invoice_num] = await ApiService.finalizeTour({
                locality: t.locality,
                housing: t.housing,
                activity: t.activity,
                start_date: t.startDate,
                end_date: t.endDate,
                activity_date: t.activityDate,
                user_id: StateStore.state.currentUser?.id || 0,
                client_name: clientName
            }, file_path);

            if (success) {
                UiService.showToast(`Tour validé et facture ${invoice_num} générée !`, 'success');
                // Réinitialisation de l'état du tour
                StateStore.state.tour = {
                    step: 0,
                    locality: '',
                    housing: null,
                    activity: null,
                    startDate: '',
                    endDate: '',
                    activityDate: '',
                    clientName: ''
                };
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