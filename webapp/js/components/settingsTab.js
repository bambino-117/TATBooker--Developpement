/**
 * webapp/js/components/settingsTab.js
 * Composant autonome pour la gestion de la vue Paramètres.
 */
console.log("[Component] settingsTab.js: Chargement du composant Paramètres...");

const SettingsTab = {
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        console.log("[SettingsTab] Initialisation du rendu et récupération des configurations...");

        const agencyName = await ApiService.getSetting('agency_name');
        const agencyMargin = await ApiService.getSetting('agency_margin');
        const currencyMain = await ApiService.getSetting('currency_main');
        const currencySecondary = await ApiService.getSetting('currency_secondary');
        const exchangeRate = await ApiService.getSetting('currency_exchange_rate');
        const businessSectorList = JSON.parse(await ApiService.getSetting('business_sector_list') || '["Tourisme"]');
        const businessSectorActive = await ApiService.getSetting('business_sector_active');
        const pricingRoundTat = await ApiService.getSetting('pricing_round_tat');
        const pricingRoundPrecision = await ApiService.getSetting('pricing_round_precision');
        const persistActiveTheme = await ApiService.getSetting('persist_active_theme');
        const discreetMode = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
        const logToFile = await ApiService.getSetting('log_to_local_file', 'Employee', StateStore.state.currentUser?.id || 0, 'True'); // 'True' par défaut
        const uiLanguage = await ApiService.getSetting('ui_language', 'Employee', StateStore.state.currentUser?.id || 0);
        const heartbeatInterval = await ApiService.getSetting('session_heartbeat_interval') || '30';
        const sessionRestoreEnabled = await ApiService.getSetting('session_restore_enabled', 'Session');
        const autoBackupEnabled = await ApiService.getSetting('session_auto_backup_enabled', 'Session', null, 'True');
        const autoBackupInterval = await ApiService.getSetting('session_auto_backup_interval', 'Session', null, '5');
        const p2pReceivePath = await ApiService.getSetting('p2p_file_receive_path', 'P2P', null, 'data/received_files');

        // Récupération du nombre de membres du staff
        const staffList = await ApiService.call('auth', 'get_staff_list', {}) || [];
        const staffCount = Array.isArray(staffList) ? staffList.length : 0;

        // Calcul de la répartition par rôle (ex: "3 Admins, 2 Employees")
        const roleCounts = Array.isArray(staffList) ? staffList.reduce((acc, user) => {
            acc[user.role] = (acc[user.role] || 0) + 1;
            return acc;
        }, {}) : {};
        const roleBreakdown = Object.keys(roleCounts).length > 0 
            ? Object.entries(roleCounts)
                .map(([role, count]) => `${count} ${role}${count > 1 ? 's' : ''}`)
                .join(', ')
            : 'Aucun membre';

        // Vérification des droits pour les paramètres système
        const userRole = StateStore.state.currentUser?.role;
        const canManageSystem = ['Admin', 'Company', 'Editor'].includes(userRole);

        viewport.innerHTML = `
            <div class="settings-view fade-in">
                <style>
                    .section-reset-icon { cursor: pointer; opacity: 0.5; font-size: 0.85rem; transition: all 0.2s; }
                    .section-reset-icon:hover { opacity: 1; color: var(--status-warning); transform: rotate(-45deg); }
                    .section-header-actions { display: flex; gap: 15px; align-items: center; }
                </style>
                <div class="view-header" style="margin-bottom: 20px;">
                    <h2 style="margin:0;">Paramètres de l'Application</h2>
                </div>

                <div class="settings-section glass-aero" style="margin-bottom: 20px;" data-section-key="settings_section_general_folded">
                    <div class="section-header">
                        <h3>Général</h3>
                        <div class="section-header-actions">
                            <i class="fas fa-undo-alt section-reset-icon" title="Réinitialiser la section Général" data-action="reset-section" data-category="General"></i>
                            <i class="fas fa-chevron-down folding-icon"></i>
                        </div>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Thème de l'interface</span>
                            <button class="btn-secondary" data-action="toggle-theme">Basculer le thème</button>
                        </div>
                        <div class="settings-item">
                            <span>Persister le thème actif</span>
                            <input type="checkbox" data-setting="persist_active_theme" ${persistActiveTheme === 'True' ? 'checked' : ''}>
                        </div>
                        <div class="settings-item">
                            <span>Mode Discret (masque les prix sensibles)</span>
                            <input type="checkbox" data-setting="discreet_mode" ${discreetMode === 'True' ? 'checked' : ''}>
                        </div>
                        <div class="settings-item">
                            <span>Journaliser les actions dans un fichier local</span>
                            <input type="checkbox" data-setting="log_to_local_file" ${logToFile === 'True' ? 'checked' : ''}>
                        </div>
                        <div class="settings-item">
                            <span>Langue</span>
                            <select data-setting="ui_language" class="glass-aero" style="padding: 8px; border-radius: 6px;">
                                <option value="fr" ${uiLanguage === 'fr' ? 'selected' : ''}>Français</option>
                                <option value="en" ${uiLanguage === 'en' ? 'selected' : ''}>English</option>
                            </select>
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-bottom: 20px;" data-section-key="settings_section_company_folded">
                    <div class="section-header">
                        <h3>Paramètres de l'entreprise</h3>
                        <div class="section-header-actions">
                            <i class="fas fa-undo-alt section-reset-icon" title="Réinitialiser la section Entreprise" data-action="reset-section" data-category="Company"></i>
                            <i class="fas fa-chevron-down folding-icon"></i>
                        </div>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Nom de l'agence</span>
                            <input type="text" data-setting="agency_name" value="${agencyName ?? ''}">
                        </div>
                        <div class="settings-item">
                            <span>Marge de l'agence (%)</span>
                            <input type="number" data-setting="agency_margin" value="${agencyMargin ?? '0'}">
                        </div>
                        <div class="settings-item">
                            <span>Secteur d'activité</span>
                            <select data-setting="business_sector_active" class="glass-aero">
                                ${businessSectorList.map(sector => `
                                    <option value="${sector}" ${businessSectorActive === sector ? 'selected' : ''}>${sector}</option>
                                `).join('')}
                            </select>
                        </div>
                        <div class="settings-item">
                            <span>Devise principale</span>
                            <select data-setting="currency_main" class="glass-aero">
                                <option value="EUR" ${currencyMain === 'EUR' ? 'selected' : ''}>EUR</option>
                                <option value="USD" ${currencyMain === 'USD' ? 'selected' : ''}>USD</option>
                                <option value="ZAR" ${currencyMain === 'ZAR' ? 'selected' : ''}>ZAR</option>
                            </select>
                        </div>
                        <div class="settings-item">
                            <span>Devise secondaire</span>
                            <select data-setting="currency_secondary" class="glass-aero">
                                <option value="EUR" ${currencySecondary === 'EUR' ? 'selected' : ''}>EUR</option>
                                <option value="USD" ${currencySecondary === 'USD' ? 'selected' : ''}>USD</option>
                                <option value="ZAR" ${currencySecondary === 'ZAR' ? 'selected' : ''}>ZAR</option>
                            </select>
                        </div>
                        <div class="settings-item">
                            <span>Taux de change (1 Main = X Secondary)</span>
                            <input type="number" step="0.01" data-setting="currency_exchange_rate" value="${exchangeRate ?? '0'}">
                        </div>
                        <div class="settings-item">
                            <span>Arrondir les prix TAT</span>
                            <input type="checkbox" data-setting="pricing_round_tat" ${pricingRoundTat === 'True' ? 'checked' : ''}>
                        </div>
                        <div class="settings-item">
                            <span>Précision d'arrondi</span>
                            <input type="number" data-setting="pricing_round_precision" value="${pricingRoundPrecision ?? '0'}">
                        </div>
                        ${canManageSystem ? `
                        <div class="settings-item" style="border-top: 1px solid var(--glass-border); padding-top: 10px; margin-top: 10px;">
                            <span>Intervalle du Ping (Heartbeat - sec)</span>
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <input type="number" data-setting="session_heartbeat_interval" value="${heartbeatInterval}" min="10" max="600">
                                <i id="heartbeat-status-icon" class="fas fa-circle" style="color: var(--text-dim);" title="Statut du dernier ping"></i>
                            </div>
                        </div>
                        ` : ''}
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-bottom: 20px;" data-section-key="settings_section_session_folded">
                    <div class="section-header">
                        <h3>Session</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Restaurer la session au démarrage</span>
                            <div style="display: flex; flex-direction: column; align-items: flex-end;">
                                <input type="checkbox" data-setting="session_restore_enabled" data-category="Session" ${sessionRestoreEnabled === 'True' ? 'checked' : ''}>
                                <small class="text-dim" style="font-size: 0.7rem; margin-top: 5px;">
                                    Restaure l'onglet actif et les données des formulaires.
                                </small>
                            </div>
                        </div>
                        <div class="settings-item" style="border-top: 1px solid var(--glass-border); padding-top: 10px; margin-top: 10px;">
                            <span>Sauvegarde automatique de la session</span>
                             <div style="display: flex; flex-direction: column; align-items: flex-end;">
                                <input type="checkbox" data-setting="session_auto_backup_enabled" data-category="Session" ${autoBackupEnabled === 'True' ? 'checked' : ''}>
                                <small class="text-dim" style="font-size: 0.7rem; margin-top: 5px;">
                                    Enregistre l'état de l'UI périodiquement.
                                </small>
                            </div>
                        </div>
                        <div class="settings-item">
                            <span>Intervalle de sauvegarde (minutes)</span>
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <input type="number" data-setting="session_auto_backup_interval" data-category="Session" value="${autoBackupInterval}" min="1" max="60">
                            </div>
                        </div>
                        <div class="settings-item">
                            <span>Historique des sessions</span>
                            <button class="btn-secondary" data-action="view-session-logs">Consulter</button>
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-bottom: 20px;" data-section-key="settings_section_p2p_folded">
                    <div class="section-header">
                        <h3>Transferts de Fichiers (P2P)</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Dossier de réception</span>
                            <div style="display: flex; align-items: center; gap: 10px; width: 50%;">
                                <input type="text" id="p2p-receive-path-input" 
                                       data-setting="p2p_file_receive_path" 
                                       data-category="P2P" 
                                       value="${p2pReceivePath}" 
                                       readonly style="flex-grow: 1;">
                                <button class="btn-secondary" data-action="select-p2p-receive-path">Modifier</button>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-bottom: 20px;" data-section-key="settings_section_staff_folded">
                    <div class="section-header">
                        <h3>Staff</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Membres enregistrés</span>
                            <div style="text-align: right;">
                                <strong>${staffCount}</strong>
                                ${staffCount > 0 ? `<div class="text-dim" style="font-size: 0.7rem;">(${roleBreakdown})</div>` : ''}
                            </div>
                        </div>
                        <div class="settings-item">
                            <span>Création rapide</span>
                            <button class="btn-primary" data-action="create-user" style="padding: 8px 15px; font-size: 0.8rem;">+ Nouvel Utilisateur</button>
                        </div>
                        <div class="settings-item">
                            <span>Accéder à la gestion du personnel</span>
                            <button class="btn-secondary" data-action="nav-staff">Gérer le Staff</button>
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" data-section-key="settings_section_account_folded">
                    <div class="section-header">
                        <h3>Compte</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Nom d'utilisateur</span>
                            <strong>${StateStore.state.currentUser ? StateStore.state.currentUser.username : 'N/A'}</strong>
                        </div>
                        <div class="settings-item">
                            <span>Rôle</span>
                            <strong>${StateStore.state.currentUser ? StateStore.state.currentUser.role : 'N/A'}</strong>
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-top: 20px;" data-section-key="settings_section_help_folded">
                    <div class="section-header">
                        <h3>Aide & Support</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Guide Utilisateur</span>
                            <div style="display: flex; gap: 10px;">
                                <button class="btn-secondary" data-action="open-guide">Consulter</button>
                                <button class="btn-secondary" data-action="export-guide-pdf">Exporter en PDF</button>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-top: 20px;" data-section-key="settings_section_templates_folded">
                    <div class="section-header">
                        <h3>Gestion des Templates</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        <div class="settings-item">
                            <span>Templates Personnalisés</span>
                            <div style="display: flex; gap: 10px;">
                                <button class="btn-secondary" data-action="import-template" style="padding: 8px 15px; font-size: 0.8rem;">Importer Fichier</button>
                                <button class="btn-primary" data-action="create-template" style="padding: 8px 15px; font-size: 0.8rem;">+ Nouveau Template</button>
                            </div>
                        </div>
                        <div id="user-templates-list" style="margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--glass-border);">
                            <!-- La liste des templates sera injectée ici -->
                        </div>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-top: 20px;" data-section-key="settings_section_license_folded">
                    <div class="section-header">
                        <h3>Licence & Facturation</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div id="license-info-content" class="section-content">
                        <p class="pulsing">Chargement des informations de licence...</p>
                    </div>
                </div>

                <div class="settings-section glass-aero" style="margin-top: 20px; border-left: 4px solid var(--status-pending-color);" data-section-key="settings_section_maintenance_folded">
                    <div class="section-header">
                        <h3>Maintenance</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
                        ${(/* Règle de rôle temporairement désactivée pour les tests: (userRole === 'Admin' || userRole === 'Company') */ true) ? `
                        <div class="settings-item">
                            <span>Mises à jour de l'application</span>
                            <button class="btn-secondary" data-action="check-for-updates">Vérifier les mises à jour</button>
                        </div>
                        ` : ''}
                        <div class="settings-item">
                            <span>Purge RGPD (Droit à l'oubli UBO)</span>
                            <button class="btn-secondary" data-action="maintenance-purge">Lancer la purge (> 5 ans)</button>
                        </div>
                        <div class="settings-item">
                            <span>Restaurer les réglages par défaut</span>
                            <button class="btn-secondary" style="background: var(--status-pending-color); color: white;" data-action="factory-reset">Réinitialisation d'usine</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        this.bindEvents(viewport);
        this.loadUserTemplates();
        this.loadLicenseInfo();
        console.log("[SettingsTab] Rendu terminé.");
    },

    async loadLicenseInfo() {
        const container = document.getElementById('license-info-content');
        if (!container) return;

        try {
            const result = await ApiService.call('auth', 'get_license_info', {});
            if (!result || result.success === false) {
                container.innerHTML = '<p class="text-dim">Aucune information de licence disponible.</p>';
                return;
            }

            const licensee = result.licensee || 'N/A';
            const expiresAt = result.expires_at || 'N/A';
            const seats = result.seats || { total: 0, used: 0, remaining: 0 };
            container.innerHTML = `
                <div class="settings-item">
                    <span>Licence</span>
                    <strong>${licensee}</strong>
                </div>
                <div class="settings-item">
                    <span>Expiration</span>
                    <strong>${expiresAt}</strong>
                </div>
                <div class="settings-item">
                    <span>Utilisation des sièges</span>
                    <strong>${seats.used ?? 0} / ${seats.total ?? 0}</strong>
                </div>
            `;
        } catch (error) {
            console.error('[SettingsTab] Erreur lors du chargement de la licence:', error);
            container.innerHTML = '<p class="text-dim">Impossible de charger les informations de licence.</p>';
        }
    },

    bindEvents(container) {
        // 1. Écouteurs pour les changements de paramètres
        container.querySelectorAll('[data-setting]').forEach(el => {
            el.addEventListener('change', (e) => {
                const key = e.target.dataset.setting;
                // Les paramètres personnels sont sous la catégorie 'Employee' ou 'P2P'
                const personalSettings = ['discreet_mode', 'ui_language', 'log_to_local_file'];
                const category = personalSettings.includes(key) 
                    ? 'Employee' 
                    : (e.target.dataset.category || 'Company');
                const val = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
                
                // Appel direct à l'API pour sauvegarder le paramètre avec la bonne catégorie
                ApiService.saveSetting(key, val, category);
            });
        });

        // 2. Écouteurs pour les actions (Délégation simple sur le container)
        container.addEventListener('click', (e) => {
            const actionEl = e.target.closest('[data-action]');
            if (!actionEl) return;

            const action = actionEl.dataset.action;

            switch (action) {
                case 'toggle-theme': ThemeManager.toggleTheme(); break;
                case 'reset-section':
                    e.stopPropagation();
                    SettingsManager.resetCategory(actionEl.dataset.category);
                    break;
                case 'create-user': StaffTab.showCreateUserModal(); break;
                case 'nav-staff': Router.navigateTo('staff'); break;
                case 'view-session-logs': this.showSessionLogs(); break;
                case 'maintenance-purge': SettingsManager.runMaintenancePurge(); break;
                case 'factory-reset': SettingsManager.factoryReset(); break;
                case 'open-guide': this.openUserGuide(); break;
                case 'export-guide-pdf': this.exportUserGuideAsPdf(); break;
                case 'import-template': this.importTemplate(); break;
                case 'create-template': this.showTemplateEditor(); break;
                case 'select-p2p-receive-path': this.selectP2PReceivePath(); break;
                case 'check-for-updates': this.checkForUpdates(); break;
            }
        });

        const clearSessionsBtn = container.querySelector('#btn-clear-tour-sessions');
        if (clearSessionsBtn) {
            clearSessionsBtn.addEventListener('click', () => {
                TemplateService.showConfirm(
                    "Nettoyer les sessions ?",
                    "Toutes les sessions de création de tour non finalisées seront perdues. Cette action est irréversible. Continuer ?",
                    async () => {
                        await TourManager.clearAllTourSessions();
                    },
                    "Nettoyer",
                    "btn-danger"
                );
            });
        }
    },

    /**
     * Affiche l'historique des sessions de l'utilisateur dans une modale. MODALFUCKER
     */
    async showSessionLogs() {
        console.log("[SettingsTab] Récupération de l'historique des sessions...");
        const style = `
            <style>
                .details-toggle { cursor: pointer; transition: transform 0.2s; }
                .details-toggle.expanded { transform: rotate(90deg); }
                .session-details-row { display: none; }
                .session-details-row.visible { display: table-row; }
                .session-details-cell { padding: 10px 20px !important; background-color: var(--bg-medium-alpha); }
                .actions-table { width: 100%; border-collapse: collapse; }
                .actions-table th, .actions-table td { text-align: left; padding: 4px 8px; border-bottom: 1px solid var(--glass-border); }
                .actions-table th { font-weight: bold; font-size: 0.8rem; }
            </style>
        `;
        try {
            const isAdmin = StateStore.state.currentUser?.role === 'Admin';
            const logs = await ApiService.call('auth', 'get_user_worksheets', { user_id: null }); // null pour tous les utilisateurs

            let bodyHtml;
            const hasLogs = logs && logs.length > 0;

            if (hasLogs) {
                bodyHtml = style + `
                    <div class="table-container custom-scroll" style="max-height: 60vh; overflow-y: auto;">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    ${isAdmin ? '<th>Utilisateur</th>' : ''}
                                    <th>Date</th>
                                    <th>Début</th>
                                    <th>Fin</th>
                                    <th>Action</th>
                                    <th>Détails</th>
                                    ${isAdmin ? '<th>Actions</th>' : ''}
                                </tr>
                            </thead>
                            <tbody id="session-logs-tbody">
                                ${logs.map(log => `
                                    <tr data-log-id="${log.id}">
                                        ${isAdmin ? `<td>${log.username || 'N/A'}</td>` : ''}
                                        <td>${log.date}</td>
                                        <td>${log.time}</td>
                                        <td>${log.time}</td>
                                        <td>${log.action}</td>
                                        <td>${log.details || ''}</td>
                                    </tr>
                                    ${isAdmin ? `
                                        <td>
                                            <button class="btn-icon btn-delete-log" data-action="delete-session-log" data-log-id="${log.id}" title="Supprimer cette entrée">
                                                <i class="fas fa-trash-alt"></i>
                                            </button>
                                        </td>` : ''}
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `;
            } else {
                bodyHtml = `<div class="center-content" style="min-height: 150px;"><p class="text-dim">Aucun historique de session de travail trouvé.</p></div>`;
            }
            
            const footerHtml = `
                <div class="modal-actions" style="margin-top: 20px; text-align: right;">
                    <button id="btn-export-session-csv" class="btn-primary" ${!hasLogs ? 'disabled' : ''}>
                        <i class="fas fa-file-csv" style="margin-right: 8px;"></i>Exporter en CSV
                    </button>
                </div>
            `;
            
            // Utilisation du ModalService pour une modale générique MODALFUCKER
            ModalService.show({
                id: 'session-logs-modal',
                title: "Historique des sessions",
                content: bodyHtml,
                footer: footerHtml,
                onDisplay: (modalElement) => {
                    const exportBtn = modalElement.querySelector('#btn-export-session-csv');
                    if (exportBtn) {
                        exportBtn.addEventListener('click', () => this.exportSessionLogsToCSV());
                    }
                    // Bind delete events for Admin
                    if (isAdmin) {
                        modalElement.querySelectorAll('[data-action="delete-session-log"]').forEach(btn => {
                            btn.addEventListener('click', (e) => {
                                const logId = parseInt(e.currentTarget.dataset.logId, 10);
                                this.deleteSessionLog(logId);
                            });
                        });
                    }
                }
            });
        } catch (error) {
            console.error("[SettingsTab] Erreur lors de la récupération des logs de session:", error);
            UiService.showToast("Erreur lors du chargement de l'historique.", "error");
        }
    },

    formatSessionActions(actions) {
        if (!actions || actions.length === 0) {
            return '<p class="text-dim">Aucune action détaillée enregistrée pour cette session.</p>';
        }

        const actionTranslations = {
            'partner_view': 'Partenaire consulté',
            'partner_add': 'Partenaire ajouté',
            'prospect_add': 'Prospect ajouté',
            'prospect_convert': 'Prospect converti',
            'quote_export': 'Devis exporté'
        };

        return `
            <table class="actions-table">
                <thead><tr><th>Heure</th><th>Action</th><th>Détail</th></tr></thead>
                <tbody>
                    ${actions.map(action => `
                        <tr>
                            <td>${new Date(action.timestamp).toLocaleTimeString()}</td>
                            <td>${actionTranslations[action.type] || action.type}</td>
                            <td>${action.details.name || ''} ${action.details.id ? `(ID: ${action.details.id})` : ''}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    },

    /**
     * Appelle le backend pour générer un CSV des logs de session et déclenche le téléchargement.
     */
    async exportSessionLogsToCSV() {
        console.log("[SettingsTab] Demande d'export CSV des logs de session...");
        UiService.showToast("Génération de l'export en cours...", "info");

        try {
            const csvContent = await ApiService.call('session', 'export_logs_to_csv');
            if (csvContent) {
                const username = StateStore.state.currentUser?.username || 'user';
                const now = new Date();
                const dateStr = `${now.getDate().toString().padStart(2, '0')}-${(now.getMonth() + 1).toString().padStart(2, '0')}-${now.getFullYear()}`;
                const timeStr = `${now.getHours().toString().padStart(2, '0')}-${now.getMinutes().toString().padStart(2, '0')}`;
                const defaultFilename = `${username}-WorkSheet-${dateStr}-${timeStr}.csv`;
                ApiService.showSaveFileDialog(csvContent, defaultFilename, "Fichiers CSV (*.csv)|*.csv", "utf-8-sig");
            }
        } catch (error) {
            console.error("[SettingsTab] Erreur lors de l'export CSV des logs de session:", error);
            UiService.showToast("Erreur lors du chargement de l'historique.", "error");
        }
    },

    /**
     * Demande au backend d'ouvrir le guide utilisateur.
     */
    async openUserGuide() {
        try {
            const result = await ApiService.call('system', 'open_user_guide');
            if (result.success) {
                UiService.showToast("Ouverture du guide utilisateur...", "info");
            } else {
                UiService.showToast(`Erreur : ${result.message}`, "error");
            }
        } catch (error) {
            console.error("Erreur lors de l'ouverture du guide:", error);
            UiService.showToast("Impossible d'ouvrir le guide.", "error");
        }
    },

    /**
     * Demande au backend de générer un PDF du guide et propose de le sauvegarder.
     */
    async exportUserGuideAsPdf() {
        UiService.showToast("Génération du PDF en cours...", "info");
        try {
            const result = await ApiService.call('system', 'export_user_guide_pdf');
            if (result.success) {
                ApiService.showSaveFileDialog(result.content, "TATBooker-Guide-Utilisateur.pdf", "Fichiers PDF (*.pdf)|*.pdf");
            } else {
                UiService.showToast(`Erreur de génération : ${result.message}`, "error");
            }
        } catch (error) {
            console.error("Erreur lors de l'export PDF du guide:", error);
            UiService.showToast("Impossible de générer le PDF.", "error");
        }
    },

    /**
     * Supprime une entrée spécifique de l'historique des sessions.
     * @param {number} logId - L'ID de l'entrée de log à supprimer.
     */
    async deleteSessionLog(logId) {
        TemplateService.showConfirm(
            "Supprimer l'entrée de log",
            `Êtes-vous sûr de vouloir supprimer cette entrée d'historique (ID: ${logId}) ? Cette action est irréversible.`,
            async () => {
                try {
                    const result = await ApiService.call('auth', 'delete_session_log', { log_id: logId });
                    if (result.success) {
                        UiService.showToast("Entrée de log supprimée.", "success");
                        this.showSessionLogs(); // Refresh the modal
                    } else {
                        UiService.showToast(`Erreur : ${result.message}`, "error");
                    }
                } catch (error) {
                    console.error("[SettingsTab] Erreur lors de la suppression de l'entrée de log:", error);
                    UiService.showToast("Erreur technique lors de la suppression.", "error");
                }
            },
            "Supprimer"
        );
    },

    async loadUserTemplates() {
        const listContainer = document.getElementById('user-templates-list');
        if (!listContainer) return;

        try {
            const response = await ApiService.call('system', 'get_user_templates');
            const templates = Array.isArray(response) ? response : [];
            if (templates.length === 0) {
                listContainer.innerHTML = '<p class="text-dim" style="text-align: center;">Aucun template personnalisé importé.</p>';
                return;
            }

            listContainer.innerHTML = templates.map(t => `
                <div class="settings-item" data-template-name="${t.name}">
                    <span><i class="fas ${t.type === 'HTML' ? 'fa-file-code' : 'fa-palette'}" style="margin-right: 8px;"></i>${t.name}</span>
                    <div style="display: flex; gap: 10px;">
                        <button class="btn-icon" title="Éditer" data-action="edit-template" data-filename="${t.name}"><i class="fas fa-edit"></i></button>
                        <button class="btn-icon btn-delete" title="Supprimer" data-action="delete-template" data-filename="${t.name}"><i class="fas fa-trash-alt"></i></button>
                    </div>
                </div>
            `).join('');

            // Bind delete events
            listContainer.querySelectorAll('[data-action="delete-template"]').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const filename = e.currentTarget.dataset.filename;
                    this.deleteTemplate(filename);
                });
            });
            
            listContainer.querySelectorAll('[data-action="edit-template"]').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const filename = e.currentTarget.dataset.filename;
                    this.showTemplateEditor(filename);
                });
            });

        } catch (error) {
            console.error("Erreur lors du chargement des templates:", error);
            listContainer.innerHTML = '<p class="text-danger" style="text-align: center;">Erreur de chargement des templates.</p>';
        }
    },

    importTemplate() {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.html,.css';
        input.onchange = async (e) => {
            const file = e.target.files[0];
            if (!file) return;

            const reader = new FileReader();
            reader.onload = async (event) => {
                // Contenu en base64 pour un transfert simple
                const content_b64 = event.target.result.split(',')[1];
                UiService.showToast(`Import de ${file.name}...`, 'info');
                try {
                    const result = await ApiService.call('system', 'upload_template', { filename: file.name, content: content_b64 });
                    if (result.success) {
                        UiService.showToast("Template importé avec succès !", "success");
                        this.loadUserTemplates(); // Recharger la liste
                    } else {
                        UiService.showToast(`Erreur d'import : ${result.message}`, "error");
                    }
                } catch (error) {
                    UiService.showToast("Erreur technique lors de l'import.", "error");
                }
            };
            reader.readAsDataURL(file);
        };
        input.click();
    },

    async showTemplateEditor(filename = null) {
        const isEditing = filename !== null;
        let content = `{% extends 'system/quote_base.html' %}

{% block content %}
    <p>Ceci est le contenu personnalisé de votre devis.</p>
    <p>Vous pouvez utiliser des variables comme {{ quote.client_name }}.</p>
{% endblock %}`;

        if (isEditing) {
            try {
                const result = await ApiService.call('system', 'get_template_content', { filename });
                if (result.success) {
                    content = result.content;
                } else {
                    UiService.showToast(`Erreur de chargement: ${result.message}`, 'error');
                    return;
                }
            } catch (e) {
                UiService.showToast("Erreur réseau.", 'error');
                return;
            }
        }

        const bodyHtml = `
            <div class="form-group" style="margin-bottom: 15px;">
                <label for="template-filename">Nom du fichier (ex: mon_devis.html)</label>
                <input type="text" id="template-filename" class="glass-aero" value="${filename || ''}" ${isEditing ? 'disabled' : ''}>
            </div>
            <div class="form-group">
                <label for="template-content">Contenu du Template (Jinja2)</label>
                <textarea id="template-content" class="glass-aero" rows="15" style="font-family: monospace; font-size: 0.9rem;">${content}</textarea>
            </div>
            <p class="text-dim" style="font-size: 0.8rem; margin-top: 10px;">
                Utilisez la syntaxe <a href="https://jinja.palletsprojects.com/en/3.1.x/templates/" target="_blank" style="color: var(--primary);">Jinja2</a> pour les variables et les blocs.
            </p>
        `;

        TemplateService.showFormModal(
            isEditing ? "Éditer le Template" : "Nouveau Template",
            bodyHtml,
            async () => {
                const finalFilename = document.getElementById('template-filename').value;
                const finalContent = document.getElementById('template-content').value;
                if (!finalFilename.endsWith('.html') && !finalFilename.endsWith('.md')) {
                    UiService.showToast("Le nom de fichier doit se terminer par .html ou .md", "warning");
                    return false;
                }
                const result = await ApiService.call('system', 'save_template_content', { filename: finalFilename, content: finalContent });
                if (result.success) { this.loadUserTemplates(); return true; }
                return false;
            }
        );
    },

    deleteTemplate(filename) {
        TemplateService.showConfirm(
            "Supprimer le Template",
            `Êtes-vous sûr de vouloir supprimer le template <strong>${filename}</strong> ? Cette action est irréversible.`,
            async () => {
                const result = await ApiService.call('system', 'delete_template', { filename });
                if (result.success) {
                    UiService.showToast("Template supprimé.", "success");
                    this.loadUserTemplates();
                } else {
                    UiService.showToast(`Erreur : ${result.message}`, "error");
                }
            }
        );
    },

    async checkForUpdates() {
        UiService.showToast("Vérification des mises à jour en cours...", "info");
        try {
            const result = await ApiService.call('system', 'check_for_updates', {});
            if (result.success) {
                if (result.update_available) {
                    // Étape 2: Afficher une modale de confirmation
                    const notesHtml = result.notes && result.notes.length > 0
                        ? `<h4>Notes de version :</h4><ul class="update-notes">${result.notes.map(note => `<li>${note}</li>`).join('')}</ul>`
                        : '<p>Aucune note de version disponible.</p>';

                    const contentHtml = `
                        <style>
                            .update-notes { 
                                list-style-type: disc; 
                                padding-left: 20px; 
                                margin-top: 10px;
                                background-color: var(--bg-medium-alpha);
                                padding: 15px;
                                border-radius: 8px;
                            }
                            .update-notes li {
                                margin-bottom: 5px;
                            }
                        </style>
                        <p>Une nouvelle version de TATBooker est disponible !</p>
                        <p><strong>Version actuelle :</strong> v${result.current_version}<br>
                           <strong>Nouvelle version :</strong> v${result.latest_version}</p>
                        ${notesHtml}
                    `;

                    const footerHtml = `
                        <div class="modal-actions" style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px;">
                            <button id="btn-update-later" class="btn-secondary">Plus tard</button>
                            <button id="btn-update-now" class="btn-primary">Mettre à jour maintenant</button>
                        </div>
                    `;

                    ModalService.show({
                        id: 'update-confirm-modal',
                        title: 'Mise à jour disponible',
                        content: contentHtml + footerHtml,
                        onDisplay: (modalElement) => {
                            modalElement.querySelector('#btn-update-later').addEventListener('click', () => {
                                ModalService.close('update-confirm-modal');
                            });
                            modalElement.querySelector('#btn-update-now').addEventListener('click', () => {
                                UiService.showToast("Lancement de la mise à jour... L'application va se fermer.", "info", 10000);
                                ModalService.close('update-confirm-modal');
                                ApiService.call('system', 'start_update', { url: result.url });
                            });
                        }
                    });
                } else if (result.error) {
                    UiService.showToast(`Erreur : ${result.error}`, "error");
                } else {
                    UiService.showToast("Votre application est à jour.", "info");
                }
            } else {
                UiService.showToast("Échec de la vérification des mises à jour.", "error");
            }
        } catch (error) {
            console.error("Erreur lors de la vérification des mises à jour:", error);
            UiService.showToast("Erreur de communication avec le service de mise à jour.", "error");
        }
    },

    async selectP2PReceivePath() {
        try {
            // Cet appel suppose une nouvelle méthode backend pour ouvrir un dialogue de sélection de dossier.
            const result = await ApiService.call('system', 'select_directory', { title: "Sélectionner le dossier de réception des fichiers" });
            
            if (result.success && result.path) {
                const pathInput = document.getElementById('p2p-receive-path-input');
                pathInput.value = result.path;
                // Sauvegarder le nouveau chemin dans les paramètres de catégorie 'P2P'
                await ApiService.saveSetting('p2p_file_receive_path', result.path, 'P2P');
                UiService.showToast("Dossier de réception mis à jour.", "success");
            } else if (result.error) {
                UiService.showToast(result.error, "error");
            }
            // Si l'utilisateur annule, ne rien faire.
        } catch (error) {
            console.error("Erreur lors de la sélection du dossier:", error);
            UiService.showToast("Impossible d'ouvrir le dialogue de sélection.", "error");
        }
    },

    /**
     * Met à jour l'icône de statut du heartbeat.
     * @param {boolean} isSuccess - True si le dernier heartbeat a réussi, False sinon.
     */
    updateHeartbeatStatus(isSuccess) {
        const icon = document.getElementById('heartbeat-status-icon');
        if (icon) {
            icon.classList.remove('fa-circle', 'fa-check-circle', 'fa-times-circle', 'fa-sync-alt', 'fa-spin');
            if (isSuccess) {
                icon.classList.add('fa-check-circle');
                icon.style.color = 'var(--status-success)';
            } else {
                icon.classList.add('fa-times-circle');
                icon.style.color = 'var(--status-error)';
            }
        }
    },

    /**
     * Active ou désactive l'animation de chargement sur l'icône de heartbeat.
     * @param {boolean} isLoading 
     */
    setHeartbeatLoading(isLoading) {
        const icon = document.getElementById('heartbeat-status-icon');
        if (icon) {
            if (isLoading) {
                // On retire les états fixes pour mettre le spinner
                icon.classList.remove('fa-circle', 'fa-check-circle', 'fa-times-circle');
                icon.classList.add('fa-sync-alt', 'fa-spin');
                icon.style.color = 'var(--text-dim)';
            }
            // L'arrêt du loading est géré par updateHeartbeatStatus qui nettoie les classes.
        }
    },
};

window.SettingsTab = SettingsTab; 