/**
 * databaseTab.js
 * Interface de gestion de la base de données pour le profil Company.
 */
const DatabaseTab = {
    SQL_HISTORY_KEY: 'tat_sql_query_history',

    async render(container = null) {
        const targetContainer = container || document.getElementById('app-viewport');
        if (!targetContainer) return;

        // Si on n'est pas dans un sous-conteneur, on ajoute le header principal.
        const mainHeader = !container ? `
            <div class="content-header fade-in">
                <div class="header-main" style="display: flex; align-items: center; gap: 15px;">
                    <button class="btn-secondary" onclick="Router.navigateTo('staff')" title="Retour au personnel">
                        <i class="fas fa-arrow-left"></i>
                    </button>
                    <h1>Base de Données</h1>
                    <p class="text-dim">Gestion de la persistance et maintenance système</p>
                </div>
                <div class="header-actions">
                    <button class="btn-primary" id="btn-db-backup">🛡️ Sauvegarde Manuelle</button>
                </div>
            </div>` : '';

        targetContainer.innerHTML = `
            ${mainHeader}
            <div class="db-grid fade-in" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-top: 20px;">
                <div class="glass-aero card-stat" id="db-health-card">
                    <p class="pulsing">Chargement des indicateurs...</p>
                </div>
                <div class="glass-aero card-stat" id="db-volume-card">
                    <p class="pulsing">Calcul des volumes...</p>
                </div>
            </div>
            <div class="glass-aero fade-in" style="margin-top: 20px; padding: 20px;">
                <h3>Actions de Maintenance</h3>
                <div style="display: flex; gap: 10px; margin-top: 15px;">
                    <button class="btn-secondary" onclick="DatabaseTab.handleAction('vacuum')">🧹 Optimiser le stockage (Vacuum)</button>
                    <button class="btn-secondary" onclick="DatabaseTab.handleAction('export_csv')">⬇️ Exporter en CSV</button>
                    <button class="btn-secondary" onclick="DatabaseTab.handleAction('import_csv_ui')">⬆️ Importer CSV</button>
                    <button class="btn-secondary" onclick="DatabaseTab.handleAction('generate_test_accounts')">🧪 Générer Comptes Test</button>
                </div>
            </div>
            <div class="glass-aero fade-in" style="margin-top: 20px; padding: 20px;">
                <h3>Console SQL (Lecture seule)</h3>
                <div class="sql-console-container" style="margin-top: 15px;">
                    <textarea id="sql-query-input" class="glass-aero" placeholder="SELECT * FROM partenaires LIMIT 10;" style="width: 100%; height: 80px; font-family: 'Courier New', Courier, monospace;"></textarea>
                    <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
                        <button class="btn-primary" onclick="DatabaseTab.runQuery()">Exécuter la requête</button>
                        <p id="sql-status-message" class="text-dim" style="margin: 0;"></p>
                    </div>
                    <div id="sql-history-container" style="margin-top: 10px;">
                        <!-- L'historique des requêtes sera injecté ici -->
                    </div>
                </div>
                <div id="sql-results-container" style="margin-top: 20px; max-height: 400px; overflow: auto;">
                    <!-- Les résultats de la requête seront affichés ici -->
                </div>
            </div>
        `;

        this.loadStats(targetContainer);
        this.bindEvents(targetContainer);
        this.renderHistory();
    },

    async loadStats() {
        const response = await ApiService.call('database', 'get_db_status', {});
        if (!response || !response.success) {
            UiService.showToast("Erreur lors de la récupération des infos DB", "error");
            return;
        }

        // Update Health Card
        document.getElementById('db-health-card').innerHTML = `
            <h4 style="color: var(--primary);">Santé du Système</h4>
            <div style="margin-top: 15px;">
                <div class="stat-row"><span>Moteur :</span> <strong>${response.engine}</strong></div>
                <div class="stat-row"><span>Taille :</span> <strong>${response.size_mb} MB</strong></div>
                <div class="stat-row"><span>État :</span> <span class="status-badge status-new">Connecté</span></div>
            </div>
        `;

        // Update Volume Card
        const s = response.stats;
        document.getElementById('db-volume-card').innerHTML = `
            <h4 style="color: var(--primary);">Volume de Données</h4>
            <div style="margin-top: 15px;">
                <div class="stat-row"><span>Partenaires :</span> <strong>${s.partners}</strong></div>
                <div class="stat-row"><span>Prospects :</span> <strong>${s.prospects}</strong></div>
                <div class="stat-row"><span>Tours créés :</span> <strong>${s.tours}</strong></div>
            </div>
        `;
    },

    async handleAction(action) {
        let title = "";
        let msg = "";
        let apiMethod = 'run_maintenance';

        if (action === 'vacuum') {
            title = "Confirmation de maintenance";
            msg = "L'optimisation peut ralentir l'application pendant quelques secondes. Continuer ?";
            apiMethod = 'run_maintenance';
        } else if (action === 'export_csv') {
            title = "Exportation des données";
            msg = "Voulez-vous exporter l'ensemble des tables au format CSV dans le dossier /exports ?";
            apiMethod = 'export_data';
        } else if (action === 'import_csv_ui') {
            title = "Importation CSV";
            msg = "Voulez-vous importer un fichier CSV pour mettre à jour les partenaires ? Les données existantes peuvent être affectées.";
            apiMethod = 'import_csv_ui'; 
        } else if (action === 'generate_test_accounts') {
            title = "Génération de comptes de test";
            msg = "Voulez-vous injecter les comptes administrateurs de test dans la base de données ?";
            apiMethod = 'generate_test_accounts';
        }

        TemplateService.showConfirm(
            title,
            msg,
            async () => {
                const res = await ApiService.call('database', apiMethod, { action });
                if (res && res.success) {
                    UiService.showToast(res.message, "success");
                    if (action === 'vacuum') this.loadStats();
                } else {
                    UiService.showToast(res.error || "Erreur maintenance", "error");
                }
            }
        );
    },

    bindEvents() {
        const backupBtn = document.getElementById('btn-db-backup');
        if (backupBtn) {
            backupBtn.onclick = async () => {
                UiService.showToast("Démarrage de la sauvegarde...", "info");
                const res = await ApiService.call('database', 'create_backup', {});
                if (res && res.success) {
                    UiService.showToast("Sauvegarde réussie dans le dossier /backups", "success");
                } else {
                    UiService.showToast("Échec de la sauvegarde", "error");
                }
            };
        }
    },

    async runQuery() {
        const query = document.getElementById('sql-query-input').value;
        const resultsContainer = document.getElementById('sql-results-container');
        const statusMessage = document.getElementById('sql-status-message');

        if (!query.trim().toLowerCase().startsWith('select')) {
            UiService.showToast("Seules les requêtes SELECT sont autorisées.", "error");
            return;
        }

        statusMessage.textContent = "Exécution...";
        resultsContainer.innerHTML = '<p class="pulsing">Chargement des résultats...</p>';

        this.updateHistory(query);

        const res = await ApiService.call('database', 'execute_sql', { query });

        if (res && res.success) {
            statusMessage.textContent = `${res.data.length} ligne(s) retournée(s).`;
            this.renderResultsTable(res.data);
        } else {
            statusMessage.textContent = "Erreur.";
            resultsContainer.innerHTML = `<div class="error-box">${res.error || "Une erreur est survenue."}</div>`;
        }
    },

    renderResultsTable(data) {
        const resultsContainer = document.getElementById('sql-results-container');
        if (!data || data.length === 0) {
            resultsContainer.innerHTML = '<p class="text-dim" style="text-align: center;">Aucun résultat.</p>';
            return;
        }

        const headers = Object.keys(data[0]);
        const table = document.createElement('table');
        table.className = 'results-table'; // Pour un style futur

        const thead = table.createTHead();
        const headerRow = thead.insertRow();
        headers.forEach(headerText => {
            const th = document.createElement('th');
            th.textContent = headerText;
            headerRow.appendChild(th);
        });

        const tbody = table.createTBody();
        data.forEach(rowData => {
            const row = tbody.insertRow();
            headers.forEach(header => {
                const cell = row.insertCell();
                let value = rowData[header];
                if (typeof value === 'string' && value.length > 100) {
                    value = value.substring(0, 100) + '...';
                }
                cell.textContent = value;
            });
        });

        resultsContainer.innerHTML = '';
        resultsContainer.appendChild(table);

        // Ajout d'un style minimal pour la table de résultats
        if (!document.getElementById('sql-table-style')) {
            const style = document.createElement('style');
            style.id = 'sql-table-style';
            style.innerHTML = `
                .results-table { width: 100%; border-collapse: collapse; font-size: 0.9em; } .results-table th, .results-table td { border: 1px solid var(--glass-border); padding: 6px 10px; text-align: left; } .results-table th { background-color: var(--bg-medium); position: sticky; top: 0; }
            `;
            document.head.appendChild(style);
        }
    },

    updateHistory(query) {
        if (!query.trim()) return;

        let history = JSON.parse(localStorage.getItem(this.SQL_HISTORY_KEY)) || [];
        
        // Supprimer la requête si elle existe déjà pour la remonter en haut de la liste
        history = history.filter(item => item !== query);

        // Ajouter la nouvelle requête au début
        history.unshift(query);

        // Limiter l'historique à 5 éléments
        history = history.slice(0, 5);

        localStorage.setItem(this.SQL_HISTORY_KEY, JSON.stringify(history));
        this.renderHistory();
    },

    renderHistory() {
        const historyContainer = document.getElementById('sql-history-container');
        if (!historyContainer) return;

        const history = JSON.parse(localStorage.getItem(this.SQL_HISTORY_KEY)) || [];

        if (history.length === 0) {
            historyContainer.innerHTML = '';
            return;
        }

        const historyHtml = history.map(query => 
            `<button class="btn-tag" title="${query}" onclick="DatabaseTab.useHistoryItem(this.innerText)">${query}</button>`
        ).join('');

        historyContainer.innerHTML = `
            <span class="text-dim" style="font-size: 0.8em; margin-right: 5px;">Historique:</span>
            ${historyHtml}
        `;
    },

    useHistoryItem(query) {
        document.getElementById('sql-query-input').value = query;
    }
};

window.DatabaseTab = DatabaseTab;
