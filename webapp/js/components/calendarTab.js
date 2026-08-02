/**
 * calendarTab.js
 * Gère l'affichage de l'onglet "Calendrier des tours" qui visualise les réservations.
 */
const CalendarTab = {
    allTours: [], // Pour stocker la liste complète des tours
    calendarInstance: null, // Pour garder une référence à l'instance FullCalendar
    pagination: {
        currentPage: 1,
        itemsPerPage: 15, // Nombre d'événements par page dans la vue liste
        totalItems: 0,
        totalPages: 1,
    },
    STORAGE_KEY: 'tat_calendar_filters', // Clé pour le localStorage

    async render() {
        const viewport = document.getElementById('app-viewport');
        viewport.innerHTML = `
            <div class="calendar-container">
                <div class="page-header">
                    <h1>Calendrier des Tours</h1>
                    <p>Visualisation et filtrage des réservations en cours et à venir.</p>
                </div>

                <!-- Section des filtres -->
                <div class="filter-bar glass-aero" style="padding: 15px; margin-bottom: 20px; display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-end;">
                    <div class="input-group" style="flex: 2; min-width: 200px;">
                        <label for="calendar-filter-client">Filtrer par client</label>
                        <input type="text" id="calendar-filter-client" class="input-field" placeholder="Nom du client...">
                    </div>
                    <div class="input-group" style="flex: 1; min-width: 150px;">
                        <label for="calendar-filter-status">Filtrer par statut</label>
                        <select id="calendar-filter-status" class="input-field">
                            <option value="">Tous les statuts</option>
                            <option value="Confirmé">Confirmé</option>
                            <option value="Annulé">Annulé</option>
                            <option value="Provisoire">Provisoire</option>
                        </select>
                    </div>
                    <div class="input-group" style="flex: 1; min-width: 150px;">
                        <label for="calendar-filter-start-date">Séjour après le</label>
                        <input type="date" id="calendar-filter-start-date" class="input-field">
                    </div>
                    <div class="input-group" style="flex: 1; min-width: 150px;">
                        <label for="calendar-filter-end-date">Séjour avant le</label>
                        <input type="date" id="calendar-filter-end-date" class="input-field">
                    </div>
                    <button id="calendar-filter-reset" class="btn-secondary">Réinitialiser</button>
                </div>

                <!-- Conteneur pour FullCalendar -->
                <div id="calendar-container" class="content-area glass-aero" style="padding: 20px;">
                </div>
                <!-- Conteneur pour la pagination personnalisée, masqué par défaut -->
                <div id="custom-pagination-container" class="glass-aero" style="display: none; padding: 10px; margin-top: 15px; text-align: center;">
                </div>
            </div>
        `;
        this.loadFiltersFromStorage(); // Charger les filtres avant d'initialiser
        await this.initializeCalendar();
        this.bindFilterEvents();
    },

    async initializeCalendar() {
        const calendarEl = document.getElementById('calendar-container');
        if (!calendarEl) return;

        try {
            // Appel au nouveau handler backend
            const tours = await ApiService.call('calendar', 'get_booked_tours');
            this.allTours = Array.isArray(tours) ? tours : [];

            // Initialisation de FullCalendar
            this.calendarInstance = new FullCalendar.Calendar(calendarEl, {
                initialView: 'dayGridMonth',
                headerToolbar: {
                    left: 'prev,next today',
                    center: 'title',
                    right: 'dayGridMonth,timeGridWeek,listWeek'
                },
                events: this.getFilteredEvents(),
                locale: 'fr',
                buttonText: {
                    today: "Aujourd'hui",
                    month: 'Mois',
                    week: 'Semaine',
                    list: 'Liste'
                },
                eventDidMount: function(info) {
                    // Ajout d'une infobulle (tooltip) au survol de l'événement
                    if (info.event.title) {
                        info.el.setAttribute('title', info.event.title);
                    }
                },
                viewDidMount: (viewInfo) => {
                    // Affiche la pagination si on est en vue 'list...'
                    this.togglePaginationControls(viewInfo.view.type.startsWith('list'));
                },
                viewWillUnmount: () => {
                    // Masque la pagination quand on quitte une vue
                    this.togglePaginationControls(false);
                },
                selectable: true, // Permet de visualiser la sélection
                dateClick: (info) => {
                    // Gère le clic sur une date vide du calendrier
                    // 'info.dateStr' contient la date cliquée (ex: "2026-07-30")
                    console.log('Date cliquée : ' + info.dateStr);
                    this.promptForNewTour(info.dateStr);
                },
                eventClick: (info) => {
                    // Empêche le navigateur de suivre une URL si l'événement en a une
                    info.jsEvent.preventDefault(); 
                    this.showTourDetailsModal(info.event);
                }
            });

            this.calendarInstance.render();

        } catch (error) {
            console.error("Erreur lors de l'initialisation du calendrier:", error);
            calendarEl.innerHTML = '<p class="error-msg">Impossible de charger le calendrier des tours.</p>';
        }
    },

    bindFilterEvents() {
        const clientFilter = document.getElementById('calendar-filter-client');
        const statusFilter = document.getElementById('calendar-filter-status');
        const startDateFilter = document.getElementById('calendar-filter-start-date');
        const endDateFilter = document.getElementById('calendar-filter-end-date');
        const resetBtn = document.getElementById('calendar-filter-reset');

        const apply = () => this.applyFiltersAndRender();

        clientFilter.addEventListener('input', apply);
        statusFilter.addEventListener('change', apply);
        startDateFilter.addEventListener('change', apply);
        endDateFilter.addEventListener('change', apply);

        resetBtn.addEventListener('click', () => {
            clientFilter.value = '';
            statusFilter.value = '';
            startDateFilter.value = '';
            endDateFilter.value = '';
            localStorage.removeItem(this.STORAGE_KEY); // Nettoyer le stockage
            this.applyFiltersAndRender();
        });
    },

    getFilteredEvents() {
        const clientFilter = document.getElementById('calendar-filter-client').value.toLowerCase();
        const statusFilter = document.getElementById('calendar-filter-status').value;
        const startDateFilter = document.getElementById('calendar-filter-start-date').value;
        const endDateFilter = document.getElementById('calendar-filter-end-date').value;

        // Sauvegarder les filtres actuels à chaque application
        this.saveFiltersToStorage({ client: clientFilter, status: statusFilter, startDate: startDateFilter, endDate: endDateFilter });

        const filteredTours = this.allTours.filter(tour => {
            const clientMatch = !clientFilter || (tour.client_name && tour.client_name.toLowerCase().includes(clientFilter));
            const startDateMatch = !startDateFilter || (tour.housing_start && tour.housing_start >= startDateFilter);
            const statusMatch = !statusFilter || tour.status === statusFilter;
            const endDateMatch = !endDateFilter || (tour.housing_start && tour.housing_start <= endDateFilter);
            return clientMatch && startDateMatch && endDateMatch && statusMatch;
        });

        // Mise à jour de l'état de la pagination
        this.pagination.totalItems = filteredTours.length;
        this.pagination.totalPages = Math.ceil(this.pagination.totalItems / this.pagination.itemsPerPage);
        if (this.pagination.currentPage > this.pagination.totalPages) {
            this.pagination.currentPage = 1;
        }

        // Si on est en vue liste, on pagine les résultats
        let paginatedTours = filteredTours;
        if (this.calendarInstance && this.calendarInstance.view.type.startsWith('list')) {
            const start = (this.pagination.currentPage - 1) * this.pagination.itemsPerPage;
            const end = start + this.pagination.itemsPerPage;
            paginatedTours = filteredTours.slice(start, end);
            // On met à jour l'affichage de la pagination
            this.renderPaginationControls();
        }

        // Transformation des tours en événements pour FullCalendar
        const events = [];
        const statusStyles = {
            'Confirmé': { color: '#3788d8', icon: '🏠' },
            'Annulé': { color: '#a0aec0', icon: '❌' },
            'Provisoire': { color: '#f6ad55', icon: '❓' }
        };

        paginatedTours.forEach(tour => {
            const style = statusStyles[tour.status] || statusStyles['Confirmé'];
            const titlePrefix = tour.status === 'Annulé' ? '<s>' : '';
            const titleSuffix = tour.status === 'Annulé' ? '</s>' : '';

            if (tour.housing_name && tour.housing_start && tour.housing_end) {
                events.push({
                    id: `tour_${tour.id}_housing`, // ID unique pour l'événement
                    title: `${titlePrefix}${style.icon} ${tour.housing_name} (${tour.client_name})${titleSuffix}`,
                    start: tour.housing_start,
                    end: tour.housing_end,
                    color: style.color,
                    extendedProps: {
                        tour: tour // On attache l'objet tour complet
                    }
                });
            }
            if (tour.activity_name && tour.activity_date) {
                const activityStyle = statusStyles[tour.status] || { color: '#34d399', icon: '🏄' };
                events.push({
                    id: `tour_${tour.id}_activity`, // ID unique pour l'événement
                    title: `${titlePrefix}${activityStyle.icon} ${tour.activity_name} (${tour.client_name})${titleSuffix}`,
                    start: tour.activity_date,
                    allDay: true,
                    color: activityStyle.color,
                    extendedProps: {
                        tour: tour // On attache l'objet tour complet
                    }
                });
            }
        });
        return events;
    },

    applyFiltersAndRender() {
        if (this.calendarInstance) {
            const events = this.getFilteredEvents();
            this.calendarInstance.removeAllEvents();
            this.calendarInstance.addEventSource(events);
        }
    },

    /**
     * Affiche une modale avec les détails d'un tour.
     * @param {object} event - L'objet événement de FullCalendar.
     */
    showTourDetailsModal(event) {
        const tour = event.extendedProps.tour;
        if (!tour) {
            console.error("Détails du tour non trouvés dans l'événement.");
            return;
        }

        const formatDate = (dateStr) => dateStr ? new Date(dateStr).toLocaleDateString('fr-FR', { day: '2-digit', month: 'long', year: 'numeric' }) : 'N/A';

        const statusOptions = ['Confirmé', 'Annulé', 'Provisoire']
            .map(s => `<option value="${s}" ${tour.status === s ? 'selected' : ''}>${s}</option>`)
            .join('');

        const bodyHtml = `
            <div class="tour-details-modal">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <div>
                        <p><strong><i class="fas fa-user" style="margin-right: 8px;"></i>Client :</strong> ${tour.client_name || 'N/A'}</p>
                        <p style="margin-top: 5px;"><strong><i class="fas fa-map-marker-alt" style="margin-right: 8px;"></i>Localité :</strong> ${tour.locality || 'N/A'}</p>
                    </div>
                    <div class="input-group" style="max-width: 150px;">
                        <label for="tour-status-select">Statut</label>
                        <select id="tour-status-select" class="input-field">${statusOptions}</select>
                    </div>
                </div>
                <hr style="border-color: var(--glass-border); margin: 15px 0;">
                <h4><i class="fas fa-bed" style="margin-right: 8px;"></i>Hébergement</h4>
                <p><strong>Nom :</strong> ${tour.housing_name || 'Aucun'}</p>
                <p><strong>Période :</strong> du ${formatDate(tour.housing_start)} au ${formatDate(tour.housing_end)}</p>
                <hr style="border-color: var(--glass-border); margin: 15px 0;">
                <h4><i class="fas fa-swimmer" style="margin-right: 8px;"></i>Activité</h4>
                <p><strong>Nom :</strong> ${tour.activity_name || 'Aucune'}</p>
                <p><strong>Date :</strong> ${formatDate(tour.activity_date)}</p>
                <hr style="border-color: var(--glass-border); margin: 15px 0;">
                <p><strong><i class="fas fa-euro-sign" style="margin-right: 8px;"></i>Prix Total Estimé :</strong> ${tour.total_price ? tour.total_price.toFixed(2) + ' €' : 'N/A'}</p>
            </div>
        `;

        // Utilisation du ModalService pour une apparence cohérente
        ModalService.show({
            id: `tour-detail-modal-${tour.id}`,
            title: `Détails du Tour #${tour.id}`,
            content: bodyHtml,
            footer: `
                <button class="btn-secondary" data-action="close-modal">Fermer</button>
                <button class="btn-primary" id="edit-tour-from-calendar-btn">
                    <i class="fas fa-edit" style="margin-right: 8px;"></i>Modifier ce Tour
                </button>
            `,
            onDisplay: () => {
                document.getElementById('edit-tour-from-calendar-btn').onclick = () => {
                    this.editTour(tour);
                };
                // Gérer le changement de statut
                document.getElementById('tour-status-select').onchange = async (e) => {
                    const newStatus = e.target.value;
                    const result = await ApiService.call('calendar', 'update_tour_status', { tour_id: tour.id, new_status: newStatus });
                    if (result?.success) {
                        UiService.showToast(`Statut du tour #${tour.id} mis à jour.`, 'success');
                        tour.status = newStatus; // Mettre à jour l'objet local
                        this.applyFiltersAndRender(); // Rafraîchir le calendrier
                    }
                };
            }
        });
    },

    /**
     * Prépare et navigue vers l'onglet "Make a Tour" pour modifier un tour existant.
     * @param {object} tour - L'objet tour provenant de la base de données.
     */
    editTour(tour) {
        console.log(`[CalendarTab] Demande de modification pour le tour #${tour.id}`);
        
        // Retrouver les objets partenaires complets à partir de leur nom
        const housingPartner = StateStore.state.allPartners.find(p => p.nom === tour.housing_name && p.localite === tour.locality);
        const activityPartner = StateStore.state.allPartners.find(p => p.nom === tour.activity_name && p.localite === tour.locality);

        // Reconstituer l'état du tour pour l'assistant
        StateStore.state.tour = {
            step: 2, // Aller directement à l'étape de résumé/validation
            locality: tour.locality,
            housing: housingPartner || null,
            activity: activityPartner || null,
            startDate: tour.housing_start,
            endDate: tour.housing_end,
            activityDate: tour.activity_date,
            clientName: tour.client_name
        };

        // Fermer la modale de détails
        const modal = document.getElementById(`tour-detail-modal-${tour.id}`);
        if (modal) modal.closest('.modal-overlay').remove();

        // Naviguer vers l'onglet de création de tour
        Router.navigateTo('tour');
    },

    /**
     * Affiche une modale pour demander la localité avant de créer un nouveau tour.
     * @param {string} dateStr - La date de début du tour.
     */
    promptForNewTour(dateStr) {
        // Récupérer les localités uniques depuis les partenaires dans le StateStore
        const localities = [...new Set(StateStore.state.allPartners.map(p => p.localite).filter(l => l))];
        
        if (localities.length === 0) {
            UiService.showToast("Aucune localité disponible. Veuillez d'abord ajouter des partenaires.", "warning");
            return;
        }

        const optionsHtml = localities.map(loc => `<option value="${loc}">${loc}</option>`).join('');

        const bodyHtml = `
            <p>Vous allez créer un nouveau tour débutant le <strong>${new Date(dateStr).toLocaleDateString('fr-FR')}</strong>.</p>
            <div class="input-group" style="margin-top: 15px;">
                <label for="new-tour-locality">Veuillez choisir une localité :</label>
                <select id="new-tour-locality" class="input-field">
                    ${optionsHtml}
                </select>
            </div>
        `;

        ModalService.show({
            id: 'new-tour-prompt-modal',
            title: 'Créer un nouveau Tour',
            content: bodyHtml,
            footer: `
                <button class="btn-secondary" data-action="close-modal">Annuler</button>
                <button class="btn-primary" id="confirm-new-tour-btn">Continuer</button>
            `,
            onDisplay: () => {
                document.getElementById('confirm-new-tour-btn').onclick = () => {
                    const selectedLocality = document.getElementById('new-tour-locality').value;
                    if (selectedLocality) {
                        this.createNewTour(dateStr, selectedLocality);
                        // Fermer la modale
                        document.getElementById('new-tour-prompt-modal').closest('.modal-overlay').remove();
                    }
                };
            }
        });
    },

    /**
     * Initialise l'état du tour et navigue vers l'onglet de création.
     * @param {string} startDate - La date de début.
     * @param {string} locality - La localité choisie.
     */
    createNewTour(startDate, locality) {
        // Réinitialise l'état du tour et pré-remplit les informations
        StateStore.state.tour = {
            step: 1, // On passe directement à l'étape 2 (sélection)
            locality: locality,
            startDate: startDate,
        };
        Router.navigateTo('tour');
    },

    /**
     * Sauvegarde l'état actuel des filtres dans le localStorage.
     * @param {object} filters - L'objet contenant les valeurs des filtres.
     */
    saveFiltersToStorage(filters) {
        try {
            localStorage.setItem(this.STORAGE_KEY, JSON.stringify(filters));
        } catch (e) {
            console.error("Erreur lors de la sauvegarde des filtres dans localStorage:", e);
        }
    },

    /**
     * Charge les filtres depuis le localStorage et les applique aux champs.
     */
    loadFiltersFromStorage() {
        const savedFilters = localStorage.getItem(this.STORAGE_KEY);
        if (savedFilters) {
            const filters = JSON.parse(savedFilters);
            document.getElementById('calendar-filter-client').value = filters.client || '';
            document.getElementById('calendar-filter-status').value = filters.status || '';
            document.getElementById('calendar-filter-start-date').value = filters.startDate || '';
            document.getElementById('calendar-filter-end-date').value = filters.endDate || '';
        }
    },

    /**
     * Affiche ou masque les contrôles de pagination.
     * @param {boolean} show - True pour afficher, false pour masquer.
     */
    togglePaginationControls(show) {
        const container = document.getElementById('custom-pagination-container');
        if (container) {
            container.style.display = show ? 'block' : 'none';
            if (show) {
                this.applyFiltersAndRender(); // Rafraîchir pour appliquer la pagination
            }
        }
    },

    /**
     * Génère et affiche les boutons de pagination.
     */
    renderPaginationControls() {
        const container = document.getElementById('custom-pagination-container');
        if (!container) return;

        const { currentPage, totalPages, totalItems } = this.pagination;
        if (totalPages <= 1) {
            container.innerHTML = '';
            return;
        }

        container.innerHTML = `
            <div class="pagination-controls-wrapper">
                <div class="pagination-actions">
                    <button id="print-list-btn" class="btn-secondary" title="Imprimer la liste filtrée"><i class="fas fa-print"></i> Imprimer</button>
                    <button id="export-csv-btn" class="btn-secondary" title="Exporter en CSV"><i class="fas fa-file-csv"></i> Exporter CSV</button>
                </div>
                <div class="pagination-nav">
                <button id="prev-page-btn" class="btn-secondary" ${currentPage === 1 ? 'disabled' : ''}>Précédent</button>
                <span style="margin: 0 15px; font-size: 0.9rem;">Page <strong>${currentPage}</strong> sur ${totalPages} (${totalItems} tours)</span>
                <button id="next-page-btn" class="btn-secondary" ${currentPage === totalPages ? 'disabled' : ''}>Suivant</button>
                </div>
            </div>
        `;

        document.getElementById('print-list-btn').onclick = () => this.printListView();
        document.getElementById('export-csv-btn').onclick = () => this.exportListViewAsCSV();
        document.getElementById('prev-page-btn').onclick = () => this.changePage(currentPage - 1);
        document.getElementById('next-page-btn').onclick = () => this.changePage(currentPage + 1);
    },

    changePage(newPage) {
        this.pagination.currentPage = newPage;
        this.applyFiltersAndRender(); // Rafraîchir la vue avec la nouvelle page
    },

    /**
     * Génère une vue imprimable de la liste des tours filtrés et lance l'impression.
     */
    printListView() {
        // 1. Récupérer la liste complète des tours filtrés (sans pagination)
        const clientFilter = document.getElementById('calendar-filter-client').value.toLowerCase();
        const statusFilter = document.getElementById('calendar-filter-status').value;
        const startDateFilter = document.getElementById('calendar-filter-start-date').value;
        const endDateFilter = document.getElementById('calendar-filter-end-date').value;

        const filteredTours = this.allTours.filter(tour => {
            const clientMatch = !clientFilter || (tour.client_name && tour.client_name.toLowerCase().includes(clientFilter));
            const startDateMatch = !startDateFilter || (tour.housing_start && tour.housing_start >= startDateFilter);
            const statusMatch = !statusFilter || tour.status === statusFilter;
            const endDateMatch = !endDateFilter || (tour.housing_start && tour.housing_start <= endDateFilter);
            return clientMatch && startDateMatch && endDateMatch && statusMatch;
        });

        if (filteredTours.length === 0) {
            UiService.showToast("Rien à imprimer.", "info");
            return;
        }

        // 2. Créer le contenu HTML pour l'impression
        const formatDate = (dateStr) => dateStr ? new Date(dateStr).toLocaleDateString('fr-FR') : 'N/A';
        const rowsHtml = filteredTours.map(tour => `
            <tr>
                <td>${tour.client_name || 'N/A'}</td>
                <td>${tour.locality || 'N/A'}</td>
                <td>${formatDate(tour.housing_start)}</td>
                <td>${tour.housing_end ? formatDate(tour.housing_end) : 'N/A'}</td>
                <td>${tour.housing_name || 'Aucun'}</td>
                <td>${tour.activity_name || 'Aucune'}</td>
                <td>${tour.status || 'N/A'}</td>
            </tr>
        `).join('');

        const printHtml = `
            <html><head><title>Impression - Liste des Tours</title>
            <style>
                body { font-family: sans-serif; font-size: 10pt; }
                table { width: 100%; border-collapse: collapse; margin-top: 20px; }
                th, td { border: 1px solid #ccc; padding: 6px; text-align: left; }
                th { background-color: #f2f2f2; }
                @page { size: A4 landscape; }
            </style></head><body>
            <h1>Liste des Tours (${filteredTours.length} résultats)</h1>
            <p>Imprimé le ${new Date().toLocaleString('fr-FR')}</p>
            <table><thead><tr><th>Client</th><th>Localité</th><th>Début Séjour</th><th>Fin Séjour</th><th>Hébergement</th><th>Activité</th><th>Statut</th></tr></thead><tbody>${rowsHtml}</tbody></table>
            </body></html>`;

        // 3. Ouvrir une nouvelle fenêtre et lancer l'impression
        const printWindow = window.open('', '_blank');
        printWindow.document.write(printHtml);
        printWindow.document.close();
        printWindow.print();
    },

    /**
     * Exporte la liste des tours filtrés au format CSV.
     */
    exportListViewAsCSV() {
        // 1. Récupérer la liste complète des tours filtrés (sans pagination)
        const clientFilter = document.getElementById('calendar-filter-client').value.toLowerCase();
        const statusFilter = document.getElementById('calendar-filter-status').value;
        const startDateFilter = document.getElementById('calendar-filter-start-date').value;
        const endDateFilter = document.getElementById('calendar-filter-end-date').value;

        const filteredTours = this.allTours.filter(tour => {
            const clientMatch = !clientFilter || (tour.client_name && tour.client_name.toLowerCase().includes(clientFilter));
            const startDateMatch = !startDateFilter || (tour.housing_start && tour.housing_start >= startDateFilter);
            const statusMatch = !statusFilter || tour.status === statusFilter;
            const endDateMatch = !endDateFilter || (tour.housing_start && tour.housing_start <= endDateFilter);
            return clientMatch && startDateMatch && endDateMatch && statusMatch;
        });

        if (filteredTours.length === 0) {
            UiService.showToast("Rien à exporter.", "info");
            return;
        }

        // 2. Convertir les données en chaîne CSV
        const headers = ['Client', 'Localite', 'Debut Sejour', 'Fin Sejour', 'Hebergement', 'Activite', 'Date Activite', 'Statut', 'Prix Total'];
        
        // Fonction pour échapper les virgules et les guillemets dans les champs
        const escapeCSV = (field) => {
            if (field === null || field === undefined) return '';
            let str = String(field);
            if (str.includes(',') || str.includes('"') || str.includes('\n')) {
                str = '"' + str.replace(/"/g, '""') + '"';
            }
            return str;
        };

        const csvRows = [
            headers.join(','),
            ...filteredTours.map(tour => [
                escapeCSV(tour.client_name),
                escapeCSV(tour.locality),
                escapeCSV(tour.housing_start),
                escapeCSV(tour.housing_end),
                escapeCSV(tour.housing_name),
                escapeCSV(tour.activity_name),
                escapeCSV(tour.activity_date),
                escapeCSV(tour.status),
                escapeCSV(tour.total_price ? tour.total_price.toFixed(2) : '0.00')
            ].join(','))
        ];

        const csvString = csvRows.join('\n');

        // 3. Déclencher le téléchargement
        const blob = new Blob([csvString], { type: 'text/csv;charset=utf-8;' });
        const link = document.createElement("a");
        const url = URL.createObjectURL(blob);
        link.setAttribute("href", url);
        link.setAttribute("download", `export-tours-${new Date().toISOString().slice(0, 10)}.csv`);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
};

window.CalendarTab = CalendarTab;