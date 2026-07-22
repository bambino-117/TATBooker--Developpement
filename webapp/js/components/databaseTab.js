/**
 * databaseTab.js
 * Interface de gestion de la base de données pour le profil Company.
 */
const DatabaseTab = {
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        viewport.innerHTML = `
            <div class="content-header fade-in">
                <div class="header-main">
                    <h1>Base de Données</h1>
                    <p class="text-dim">Gestion de la persistance et maintenance système</p>
                </div>
                <div class="header-actions">
                    <button class="btn-primary" id="btn-db-backup">🛡️ Sauvegarde Manuelle</button>
                </div>
            </div>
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
        `;

        this.loadStats();
        this.bindEvents();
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
    }
};

window.DatabaseTab = DatabaseTab;
