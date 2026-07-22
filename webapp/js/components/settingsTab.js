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
        const pricingRoundTat = await ApiService.getSetting('pricing_round_tat');
        const pricingRoundPrecision = await ApiService.getSetting('pricing_round_precision');
        const persistActiveTheme = await ApiService.getSetting('persist_active_theme');
        const discreetMode = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
        const uiLanguage = await ApiService.getSetting('ui_language', 'Employee', StateStore.state.currentUser?.id || 0);
        const heartbeatInterval = await ApiService.getSetting('session_heartbeat_interval') || '30';
        const sessionRestoreEnabled = await ApiService.getSetting('session_restore_enabled', 'Session');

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
                            <input type="text" data-setting="agency_name" value="${agencyName || ''}">
                        </div>
                        <div class="settings-item">
                            <span>Marge de l'agence (%)</span>
                            <input type="number" data-setting="agency_margin" value="${agencyMargin || '0'}">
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
                            <input type="number" step="0.01" data-setting="currency_exchange_rate" value="${exchangeRate || '0'}">
                        </div>
                        <div class="settings-item">
                            <span>Arrondir les prix TAT</span>
                            <input type="checkbox" data-setting="pricing_round_tat" ${pricingRoundTat === 'True' ? 'checked' : ''}>
                        </div>
                        <div class="settings-item">
                            <span>Précision d'arrondi</span>
                            <input type="number" data-setting="pricing_round_precision" value="${pricingRoundPrecision || '0'}">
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
                        <div class="settings-item">
                            <span>Historique des sessions</span>
                            <button class="btn-secondary" data-action="view-session-logs">Consulter</button>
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

                <div class="settings-section glass-aero" style="margin-top: 20px; border-left: 4px solid var(--status-pending-color);" data-section-key="settings_section_maintenance_folded">
                    <div class="section-header">
                        <h3>Maintenance</h3>
                        <i class="fas fa-chevron-down folding-icon"></i>
                    </div>
                    <div class="section-content">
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
        console.log("[SettingsTab] Rendu terminé.");
    },

    bindEvents(container) {
        // 1. Écouteurs pour les changements de paramètres
        container.querySelectorAll('[data-setting]').forEach(el => {
            el.addEventListener('change', (e) => {
                const key = e.target.dataset.setting;
                const category = e.target.dataset.category || 'Company'; // 'Company' par défaut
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
            }
        });
    },
    
    /**
     * Affiche l'historique des sessions de l'utilisateur dans une modale.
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
            const logs = await ApiService.call('session', 'get_user_session_logs');

            let bodyHtml;
            const hasLogs = logs && logs.length > 0;

            if (hasLogs) {
                bodyHtml = style + `
                    <div class="table-container custom-scroll" style="max-height: 50vh; overflow-y: auto;">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    ${isAdmin ? '<th>Utilisateur</th>' : ''}
                                    <th>Date</th>
                                    <th>Début</th>
                                    <th>Fin</th>
                                    <th>Durée</th>
                                </tr>
                            </thead>
                            <tbody id="session-logs-tbody">
                                ${logs.map((log, index) => `
                                    <tr data-log-id="${index}">
                                        <td>
                                            ${log.actions && log.actions.length > 0 ? 
                                                `<i class="fas fa-chevron-right details-toggle" data-action="toggle-details" data-target-id="details-${index}"></i>` : 
                                                `<span style="display: inline-block; width: 1em;"></span>`
                                            }
                                        </td>
                                        ${isAdmin ? `<td>${log.username || 'N/A'}</td>` : ''}
                                        <td>${log.date}</td>
                                        <td>${log.start_time}</td>
                                        <td>${log.end_time}</td>
                                        <td>${log.duration}</td>
                                    </tr>
                                    <tr id="details-${index}" class="session-details-row">
                                        <td colspan="${isAdmin ? 6 : 5}" class="session-details-cell">
                                            ${this.formatSessionActions(log.actions)}
                                        </td>
                                    </tr>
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
            
            // Utilisation d'une modale générique pour l'affichage
            TemplateService.showCustomModal("Historique des sessions", bodyHtml + footerHtml);

            // Ajout de l'écouteur pour le nouveau bouton
            const exportBtn = document.getElementById('btn-export-session-csv');
            if (exportBtn) {
                exportBtn.addEventListener('click', () => this.exportSessionLogsToCSV());
            }

            // Délégation d'événement pour les détails
            const tbody = document.getElementById('session-logs-tbody');
            if(tbody) {
                tbody.addEventListener('click', e => {
                    const toggle = e.target.closest('[data-action="toggle-details"]');
                    if (toggle) {
                        const targetId = toggle.dataset.targetId;
                        const detailsRow = document.getElementById(targetId);
                        if (detailsRow) {
                            toggle.classList.toggle('expanded');
                            detailsRow.classList.toggle('visible');
                        }
                    }
                });
            }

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