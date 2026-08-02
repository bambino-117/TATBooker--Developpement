/**
 * StaffTab.js
 * Gère l'affichage et l'administration des membres du personnel (Table 'users').
 */
const StaffTab = {
    /**
     * Méthode principale de rendu de l'onglet.
     * @param {object} [options] - Options de rendu, peut contenir { userId: number }.
     */
    async render(options = {}) {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        // Si un ID utilisateur est passé, on affiche directement sa fiche détaillée.
        if (options.userId) {
            this.showStaffDetail(options.userId);
            return;
        }

        // 1. Initialisation avec le template de base
        try {
            viewport.innerHTML = TemplateService.staffTabContent();
            const tableWrapper = viewport.querySelector('.staff-table-wrapper');
            if (tableWrapper) {
                tableWrapper.innerHTML = '<div class="center-content"><p class="pulsing">Chargement de la liste du personnel...</p></div>';
            }

            // 2. Récupération des utilisateurs depuis le backend via le handler auth
            const staff = await ApiService.call('auth', 'get_staff_list', {});
            this.displayStaff(tableWrapper, staff);

        } catch (error) {
            console.error("[StaffTab] Erreur lors du chargement du personnel:", error);
            viewport.innerHTML = `
                <div class="center-content fade-in">
                    <p style="color: var(--status-error);">Erreur de chargement du personnel.</p>
                    <button class="btn-primary" id="btn-staff-retry" style="margin-top: 15px;">Réessayer</button>
                </div>`;
            const retryBtn = viewport.querySelector('#btn-staff-retry');
            if (retryBtn) retryBtn.onclick = () => this.render();
        }
    },

    /**
     * Affiche le tableau des membres.
     */
    displayStaff(container, staff) {
        if (!container) return; // Sécurité
        if (!staff || staff.length === 0) {
            container.innerHTML = '<div class="center-content"><p class="text-dim">Aucun membre trouvé dans la base.</p></div>';
            return;
        }
        container.innerHTML = `
            <table class="data-table fade-in">
                <thead>
                    <tr>
                        <th>ID Employé</th>
                        <th>Nom d'utilisateur</th>
                        <th>Rôle</th>
                        <th>Email</th>
                        <th>Dernière connexion</th>
                        <th>Niveau de Journalisation</th>
                        <th style="text-align: right;">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    ${staff.map(member => this._generateRow(member)).join('')}
                </tbody>
            </table>
        `;
        this.bindEvents(document.getElementById('app-viewport'));
    },

    /**
     * Génère une ligne du tableau.
     */
    _generateRow(u) {
        const badgeClass = this._getBadgeClass(u.role);
        const roleTooltip = this._getRoleTooltip(u.role);
        const lastLoginDisplay = u.last_login ? this._formatDate(u.last_login) : 'Jamais';
        const currentUserId = StateStore.state.currentUser?.id;
        const currentUserRole = StateStore.state.currentUser?.role;

        // Vérifie si des données sensibles sont présentes pour afficher un badge
        const hasSensitiveData = u.country_code || u.currency || u.hire_date || u.date_of_birth;
        const sensitiveDataBadge = (currentUserRole === 'Admin' || currentUserRole === 'Company') && hasSensitiveData 
            ? TemplateService.badge('Données sensibles', 'status-contacted', 'Ce profil contient des informations RH (pays, devise, dates).') 
            : '';

        return `
            <tr>
                <td>
                    ${u.employee_id ? `
                        ${u.employee_id}
                        <button class="btn-icon-inline" data-action="copy-id" data-value="${u.employee_id}" title="Copier l'ID">
                            <i class="far fa-copy"></i>
                        </button>
                    ` : '<span class="text-dim">-</span>'}
                </td>
                <td><strong>${u.username}</strong> ${sensitiveDataBadge}</td>
                <td>${TemplateService.badge(u.role, badgeClass, roleTooltip)}</td>
                <td>${u.email || '<span class="text-dim">Non renseigné</span>'}</td>
                <td>${lastLoginDisplay}</td>
                <td>
                    <div class="d-flex align-items-center">
                        <select class="form-select form-select-sm log-level-select" 
                                data-action="set-log-level"
                                data-id="${u.id}" 
                                title="Choisir le niveau de détail des logs pour cet employé.">
                            <option value="Reduced" ${u.log_level === 'Reduced' || !u.log_level ? 'selected' : ''}>
                                Réduit
                            </option>
                            <option value="Full" ${u.log_level === 'Full' ? 'selected' : ''}>
                                Complet
                            </option>
                        </select>
                        <span class="ms-2 save-status-icon" data-status-for="${u.id}" style="display: none; min-width: 16px;"></span>
                    </div>
                </td>
                <td style="text-align: right;">
                    <div class="row-actions-vertical">
                        <button class="btn-text-action" data-action="detail" data-id="${u.id}">Détail</button>
                        ${(currentUserRole === 'Admin' || currentUserRole === 'Company') ? `<button class="btn-text-action" data-action="perms" data-id="${u.id}">Permissions</button>` : ''}
                        <button class="btn-text-action" data-action="edit" data-id="${u.id}">Modifier</button>
                        ${(u.role !== 'Admin' && u.id !== currentUserId) ? `<button class="btn-text-action" data-action="delete" data-id="${u.id}" style="color: var(--status-error);">Supprimer</button>` : ''}
                    </div>
                </td>
            </tr>
        `;
    },

    _getBadgeClass(role) {
        if (role === 'Admin') return 'status-pending'; // Rouge/Orange
        if (role === 'Company') return 'status-new';    // Bleu
        if (role === 'Editor') return 'status-contacted'; // Ambre
        return '';
    },

    _getRoleTooltip(role) {
        switch (role) {
            case 'Admin':
                return 'Accès total à toutes les fonctionnalités, y compris la configuration système et la gestion des autres administrateurs.';
            case 'Company':
                return 'Gère les paramètres de l\'entreprise, la facturation, le personnel et les contrats partenaires.';
            case 'Editor':
                return 'Peut modifier les contenus, les partenaires et les tours, mais n\'a pas accès aux paramètres financiers ou de l\'entreprise.';
            case 'Employee':
                return 'Accès limité aux fonctionnalités métier de base, comme la création de tours. Ne peut pas modifier les données sensibles.';
            default:
                return '';
        }
    },

    bindEvents(container) {
        if (!container) return;

        // 1. Bouton Création (Header)
        const createBtn = document.getElementById('btn-staff-create');
        if (createBtn) createBtn.onclick = () => this.showCreateUserModal();

        // 2. Actions sur les lignes du tableau
        const tableWrapper = container.querySelector('.staff-table-wrapper');
        if (tableWrapper) {
            tableWrapper.addEventListener('click', (e) => {
                const action = e.target.closest('[data-action]');
                if (!action) return;

                const id = parseInt(action.dataset.id, 10);
                switch (action.dataset.action) {
                    case 'detail': this.showStaffDetail(id); break;
                    case 'edit': this.editMember(id); break;
                    case 'delete': this.deleteMember(id); break;
                    case 'perms': this.editPermissions(id); break;
                    case 'copy-id': 
                        navigator.clipboard.writeText(action.dataset.value).then(() => UiService.showToast("ID copié !", "success"));
                        break;
                }
            });
        }

        // 3. Actions sur les menus déroulants de log
        const logLevelSelects = document.querySelectorAll('.log-level-select');
        logLevelSelects.forEach(select => {
            select.removeEventListener('change', this.handleLogLevelChange); // Eviter les doublons
            select.addEventListener('change', (e) => this.handleLogLevelChange(e));
        });
    },

    /**
     * Affiche la vue détaillée d'un membre du staff.
     * @param {number} id - L'ID de l'utilisateur.
     */
    showStaffDetail(id) {
        const user = (this.currentStaff || []).find(u => u.id === id);
        if (user) {
            StaffDetail.render(user);
        }
    },

    /**
     * Affiche les feuilles de travail (logs d'audit) pour un utilisateur spécifique.
     * @param {number} userId 
     */
    async showUserWorksheets(userId) {
        const user = (this.currentStaff || []).find(u => u.id === userId);
        const username = user ? user.username : `ID ${userId}`;
        console.log(`[StaffTab] Récupération des worksheets pour ${username}...`);
        UiService.showToast(`Chargement de l'historique pour ${username}...`, "info");

        try {
            const logs = await ApiService.call('auth', 'get_user_worksheets', { user_id: userId });
            
            let bodyHtml;
            const hasLogs = logs && logs.length > 0;

            if (hasLogs) {
                bodyHtml = `
                    <div class="table-container custom-scroll" style="max-height: 60vh; overflow-y: auto;">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Heure</th>
                                    <th>Action</th>
                                    <th>Détails</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${logs.map(log => `
                                    <tr>
                                        <td>${log.date}</td>
                                        <td>${log.time}</td>
                                        <td>${log.action}</td>
                                        <td>${log.details || ''}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `;
            } else {
                bodyHtml = `<div class="center-content" style="min-height: 150px;"><p class="text-dim">Aucune activité enregistrée pour cet utilisateur.</p></div>`;
            }

            const footerHtml = `
                <div class="modal-actions" style="margin-top: 20px; text-align: right; position: relative;">
                    <div class="export-dropdown-container">
                        <button id="btn-export-logs" class="btn-primary" ${!hasLogs ? 'disabled' : ''}>
                            <i class="fas fa-download" style="margin-right: 8px;"></i>Exporter
                        </button>
                        <div id="export-options-menu" style="bottom: 100%; right: 0;">
                            <a href="#" data-format="csv">En CSV</a>
                            <a href="#" data-format="json">En JSON</a>
                            <a href="#" data-format="md">En Markdown (MD)</a>
                        </div>
                    </div>
                </div>
            `;

            TemplateService.showCustomModal(`Worksheet: ${username}`, bodyHtml + footerHtml);

            // Gestion du menu d'exportation
            this.bindExportMenu(logs, username);
        } catch (error) {
            console.error(`[StaffTab] Erreur lors de la récupération des worksheets pour ${username}:`, error);
            UiService.showToast("Erreur lors du chargement de l'historique.", "error");
        }
    },

    /**
     * Gère l'affichage et les actions du menu d'exportation des logs.
     * @param {Array} logs - Les données de log à exporter.
     * @param {string} username - Le nom de l'utilisateur pour le nom du fichier.
     */
    bindExportMenu(logs, username) {
        const exportBtn = document.getElementById('btn-export-logs');
        const menu = document.getElementById('export-options-menu');
        if (!exportBtn || !menu) return;

        const toggleMenu = (show) => menu.style.display = show ? 'block' : 'none';
        exportBtn.onclick = (e) => { e.stopPropagation(); toggleMenu(menu.style.display !== 'block'); };
        document.addEventListener('click', () => toggleMenu(false));
        menu.onclick = (e) => {
            const format = e.target.dataset.format;
            if (format) {
                const now = new Date();
                const dateStr = `${now.getFullYear()}-${(now.getMonth() + 1).toString().padStart(2, '0')}-${now.getDate().toString().padStart(2, '0')}`;
                const baseFilename = `WorkSheet-${username}-${dateStr}`;
                ExportService.exportData(format, logs, baseFilename);
                toggleMenu(false); // Fermer le menu après le clic
            }
        };
    },
    /**
     * Gère la mise à jour du niveau de journalisation pour un employé.
     * @param {Event} event - L'événement 'change' du select.
     */
    async handleLogLevelChange(event) {
        const selectElement = event.target;
        const employeeId = selectElement.dataset.id;
        const newLogLevel = selectElement.value;
        const statusIcon = document.querySelector(`.save-status-icon[data-status-for="${employeeId}"]`);

        if (!statusIcon) return;

        // Afficher un indicateur de chargement
        statusIcon.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        statusIcon.style.display = 'inline-block';

        try {
            await ApiService.call('settings', 'save_setting', {
                categorie: 'Employee',
                cle: 'log_level',
                valeur: newLogLevel,
                user_id: parseInt(employeeId, 10)
            });

            statusIcon.innerHTML = '<i class="fas fa-check-circle text-success"></i>';
            setTimeout(() => { statusIcon.style.display = 'none'; }, 2000);

        } catch (error) {
            console.error("Erreur lors de la sauvegarde du paramètre de log:", error);
            statusIcon.innerHTML = '<i class="fas fa-times-circle text-danger"></i>';
        }
    },

    /**
     * Affiche une modale pour créer un nouvel utilisateur.
     */
    showCreateUserModal() {
        console.log("[StaffTab] Affichage de la fenêtre flottante de création d'utilisateur.");
        const bodyHtml = TemplateService.staffForm();
        
        // Créer le contenu HTML complet avec les boutons
        const panelContent = `
            ${bodyHtml}
            <div class="modal-actions" style="margin-top: 20px; text-align: right;">
                <button class="btn-secondary" data-action="close">Annuler</button>
                <button class="btn-primary" data-action="confirm">Créer</button>
            </div>
        `;
        
        // Utiliser UiService.showDraggablePanel pour une fenêtre flottante
        UiService.showDraggablePanel('Nouvel Utilisateur', panelContent, (panelEl) => {
            // Lier l'événement du toggle mot de passe
            const toggle = panelEl.querySelector('#toggle-new-password');
            const passInput = panelEl.querySelector('#form-staff-password');
            if (toggle && passInput) {
                toggle.addEventListener('click', () => {
                    const isPassword = passInput.type === 'password';
                    passInput.type = isPassword ? 'text' : 'password';
                });
            }
            
            // Lier le bouton de fermeture
            const closeBtn = panelEl.querySelector('[data-action="close"]');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => panelEl.remove());
            }
            
            // Lier le bouton de confirmation
            const confirmBtn = panelEl.querySelector('[data-action="confirm"]');
            if (confirmBtn) {
                confirmBtn.addEventListener('click', async () => {
                    console.log("[StaffTab] Tentative de création d'utilisateur...");
                    const username = panelEl.querySelector('#form-staff-username').value.trim();
                    const fullname = panelEl.querySelector('#form-staff-fullname').value.trim();
                    const password = panelEl.querySelector('#form-staff-password').value;
                    const email = panelEl.querySelector('#form-staff-email').value.trim();
                    const role = panelEl.querySelector('#form-staff-role').value;
                    const phone = panelEl.querySelector('#form-staff-phone').value.trim();
                    const hire_date = panelEl.querySelector('#form-staff-hire-date').value;

                    if (!username || !password) {
                        console.warn("[StaffTab] Nom d'utilisateur ou mot de passe manquant.");
                        UiService.showToast("Le nom d'utilisateur et le mot de passe sont obligatoires.", "warning");
                        return;
                    }

                    // Validation de la complexité du mot de passe (Objectif 35)
                    if (password.length < 8) {
                        console.warn("[StaffTab] Mot de passe trop court.");
                        UiService.showToast("Le mot de passe doit contenir au moins 8 caractères.", "warning");
                        return;
                    }
                    if (!/\d/.test(password)) {
                        console.warn("[StaffTab] Mot de passe sans chiffre.");
                        UiService.showToast("Le mot de passe doit contenir au moins un chiffre.", "warning");
                        return;
                    }

                    const success = await ApiService.call('auth', 'add_user', { username, password, role, email, fullname, phone, hire_date });
                    if (success) {
                        console.log(`[StaffTab] Utilisateur ${username} créé avec succès.`);
                        UiService.showToast(`Utilisateur ${username} créé avec succès.`, "success");
                        // Rafraîchissement intelligent selon l'onglet actif
                        if (StateStore.state.activeTab === 'staff') StaffTab.render();
                        else if (StateStore.state.activeTab === 'settings') SettingsTab.render();
                        panelEl.remove();
                    } else {
                        UiService.showToast("Erreur lors de la création (l'utilisateur existe peut-être déjà).", "error");
                        console.error(`[StaffTab] Échec de la création de l'utilisateur ${username}.`);
                    }
                });
            }
        });
    },

    /**
     * Affiche la modale d'édition des permissions granulaires.
     */
    editPermissions(id) {
        const user = (this.currentStaff || []).find(u => u.id === id);
        if (!user) return;

        // Parse les permissions actuelles de l'utilisateur
        let currentPerms = {};
        try {
            currentPerms = user.permissions_json ? JSON.parse(user.permissions_json) : {};
        } catch (e) { console.error("Erreur parse permissions_json", e); }

        const availablePerms = [
            { key: 'access_journal', label: 'Accès Journal d\'Audit' },
            { key: 'export_catalog', label: 'Export Catalogue' },
            { key: 'view_tat_prices', label: 'Voir Prix Nets (TAT)' },
            { key: 'manage_team', label: 'Gérer l\'Équipe (Staff)' },
            { key: 'modify_partner', label: 'Modifier Partenaires' },
            { key: 'delete_partner', label: 'Supprimer Partenaires' },
            { key: 'ACCESS_PROSPECTS', label: 'Accès Prospects' },
            { key: 'run_system_tests', label: 'Lancer Tests Système' }
        ];

        const bodyHtml = `
            <p style="margin-bottom: 15px; font-size: 0.9rem; color: var(--text-dim);">
                Les permissions cochées s'ajoutent aux droits natifs du rôle <strong>${user.role}</strong>.
            </p>
            <div class="permissions-grid" style="display: grid; grid-template-columns: 1fr; gap: 10px; max-height: 300px; overflow-y: auto; padding: 5px;">
                ${availablePerms.map(p => `
                    <label class="glass-aero permission-item" style="display: flex; align-items: center; padding: 10px; border-radius: 8px; cursor: pointer;">
                        <input type="checkbox" id="perm-cb-${p.key}" class="perm-checkbox" data-key="${p.key}" 
                               ${(currentPerms[p.key] === true || (currentPerms[p.key] && currentPerms[p.key].value === true)) ? 'checked' : ''}
                               style="margin-right: 15px; width: 18px; height: 18px;">
                        <span style="flex-grow: 1;">${p.label}</span>
                        <div style="margin-left: auto; display: flex; align-items: center;">
                            <label style="font-size: 0.85rem; margin-right: 5px; color: var(--text-dim);">Temporaire (24h)</label>
                            <input type="checkbox" class="temp-perm-checkbox" data-key="${p.key}"
                                   ${(currentPerms[p.key] && currentPerms[p.key].expires_at) ? 'checked' : ''}
                                   ${!(currentPerms[p.key] === true || (currentPerms[p.key] && currentPerms[p.key].value === true)) ? 'disabled' : ''}
                                   style="width: 16px; height: 16px;">
                        </div>
                    </label>
                `).join('')}
            </div>
        `;

        // Ajoute les écouteurs d'événements pour activer/désactiver les checkboxes temporaires
        setTimeout(() => { // S'assure que les éléments sont rendus
            document.querySelectorAll('.perm-checkbox').forEach(mainCb => {
                mainCb.addEventListener('change', (event) => {
                    const key = event.target.dataset.key;
                    const tempCb = document.querySelector(`.temp-perm-checkbox[data-key="${key}"]`);
                    if (tempCb) { tempCb.disabled = !event.target.checked; if (!event.target.checked) tempCb.checked = false; }
                });
            });
        }, 0);

        const panelContent = bodyHtml + `
            <div class="modal-actions">
                <button class="btn-secondary" data-action="close">Annuler</button>
                <button class="btn-primary" data-action="save">Enregistrer les droits</button>
            </div>
        `;

        UiService.showDraggablePanel(`Permissions : ${user.username}`, panelContent, (panelEl) => {
            // Callback onDisplay pour lier les événements au panneau flottant
            panelEl.querySelector('[data-action="close"]').addEventListener('click', () => panelEl.remove());

            panelEl.querySelector('[data-action="save"]').addEventListener('click', async () => {
                const checkboxes = panelEl.querySelectorAll('.perm-checkbox');
                const newPerms = {};
                
                checkboxes.forEach(cb => {
                    if (cb.checked) {
                        const key = cb.dataset.key;
                        const tempCb = panelEl.querySelector(`.temp-perm-checkbox[data-key="${key}"]`);
                        if (tempCb && tempCb.checked) {
                            const expiration = new Date();
                            expiration.setHours(expiration.getHours() + 24);
                            newPerms[key] = { value: true, expires_at: expiration.toISOString() };
                        } else {
                            newPerms[key] = true;
                        }
                    }
                });

                const success = await ApiService.call('auth', 'update_user_permissions', { user_id: id, permissions: newPerms });
                if (success) {
                    UiService.showToast("Permissions mises à jour avec succès.", "success");
                    user.permissions_json = JSON.stringify(newPerms); // Mise à jour locale
                    StaffTab.render(); // Rafraîchit la vue
                    panelEl.remove();
                } else {
                    UiService.showToast("Erreur lors de la mise à jour des droits.", "error");
                }
            });
        });
    },

    /**
     * Affiche une modale pour modifier un utilisateur existant.
     */
    editMember(id) {
        const user = (this.currentStaff || []).find(u => u.id === id);
        if (!user) return;

        const bodyHtml = TemplateService.staffForm(user);

        TemplateService.showFormModal(`Modifier ${user.username}`, bodyHtml, async (modalEl) => {
            const email = document.getElementById('form-staff-email').value.trim();
            const fullname = document.getElementById('form-staff-fullname').value.trim();
            const phone = document.getElementById('form-staff-phone').value.trim();
            const role = document.getElementById('form-staff-role').value;
            const position = document.getElementById('form-staff-position').value.trim();
            const country_code = document.getElementById('employee-country').value;
            const hire_date = document.getElementById('form-staff-hire-date').value;
            const date_of_birth = document.getElementById('form-staff-dob')?.value; // Utiliser ?.value car le champ peut ne pas exister
            const national_number = document.getElementById('form-staff-ssn')?.value;
            const currency = document.getElementById('employee-currency').value;
            const hourly_wage = document.getElementById('form-staff-hourly-wage').value;
            const sales_commission_pct = document.getElementById('form-staff-commission-pct').value;

            const success = await ApiService.call('auth', 'update_user', { 
                user_id: id, role, email, fullname, phone, position, hire_date, date_of_birth, national_number,
                country_code, currency, hourly_wage, sales_commission_pct // Ajout des nouvelles données
            });
            if (success) {
                UiService.showToast(`Utilisateur ${user.username} mis à jour.`, "success");
                // Rafraîchissement complet pour mettre à jour la liste et la vue détail si ouverte
                const updatedUser = await ApiService.call('auth', 'get_user_details', { user_id: id });
                if (document.querySelector('.staff-detail-view')) StaffDetail.render(updatedUser);
                this.render(); // this fait référence à StaffTab
                return true;
            }

            UiService.showToast("Erreur lors de la mise à jour.", "error");
            return false;
        });

        // Après l'affichage de la modale, lier les événements spécifiques
        setTimeout(() => {
            const resetBtn = document.querySelector('[data-action="reset-password"]');
            if (resetBtn) resetBtn.addEventListener('click', () => this.resetPassword(id));

            // Logique pour le champ pays/devise
            const countrySelect = document.getElementById('employee-country');
            if (countrySelect) {
                // Mettre à jour les devises une première fois au chargement
                this.updateCurrencyOptions(countrySelect.value, user.currency);
                this.updateWageCurrencySymbol(countrySelect.value);
                // Mettre à jour les infos légales une première fois au chargement
                this.updateLegalInfo(countrySelect.value);

                // Ajouter l'écouteur pour les changements futurs
                countrySelect.addEventListener('change', (e) => {
                    this.updateCurrencyOptions(e.target.value, null);
                    this.updateWageCurrencySymbol(e.target.value);
                    this.updateLegalInfo(e.target.value);
                });
            }

            // Lier l'événement au bouton d'aide sur la rémunération
            const wageHelpBtn = document.getElementById('wage-help-btn');
            if (wageHelpBtn) {
                wageHelpBtn.addEventListener('click', async () => {
                    const sector = await ApiService.call('settings', 'get_setting', { categorie: 'Company', cle: 'business_sector_active' });
                    const countryName = StaffDetail.countryCurrencyMap[countrySelect.value]?.name || 'world';
                    const query = encodeURIComponent(`${sector || 'tourism'} minimum wage per hour in ${countryName}`);
                    const searchUrl = `https://www.google.com/search?q=${query}`;
                    
                    // Ouvre la recherche dans un nouvel onglet
                    window.open(searchUrl, '_blank');
                });
            }

            // Lier l'événement au bouton de déverrouillage du salaire
            const wageUnlockBtn = document.getElementById('wage-unlock-btn');
            if (wageUnlockBtn) {
                wageUnlockBtn.addEventListener('click', async () => {
                    const success = await ApiService.call('auth', 'unlock_wage', { user_id: id });
                    if (success) {
                        UiService.showToast("Champ de rémunération déverrouillé.", "success");
                        document.getElementById('form-staff-hourly-wage').disabled = false;
                        wageUnlockBtn.remove();
                    } else {
                        UiService.showToast("Action non autorisée.", "error");
                    }
                });
            }
        }, 100);
    },

    /**
     * Met à jour les options de devise en fonction du pays sélectionné.
     */
    updateCurrencyOptions(selectedCountry, currentCurrency) {
        const currencySelect = document.getElementById('employee-currency');
        if (!currencySelect) return;
        // Note: La map est maintenant dans StaffDetail, on pourrait la centraliser.
        const currencies = StaffDetail.countryCurrencyMap[selectedCountry]?.currencies || [];
        currencySelect.innerHTML = currencies.map(c => `<option value="${c}" ${c === currentCurrency ? 'selected' : ''}>${c}</option>`).join('');
        currencySelect.disabled = currencies.length === 0;
    },

    /**
     * Met à jour le symbole de la devise à côté du champ de rémunération.
     */
    updateWageCurrencySymbol(selectedCountry) {
        const symbolSpan = document.getElementById('wage-currency-symbol');
        if (!symbolSpan) return;
        const defaultCurrency = StaffDetail.countryCurrencyMap[selectedCountry]?.currencies[0] || '€';
        symbolSpan.textContent = defaultCurrency;
    },

    async updateLegalInfo(countryCode) {
        const container = document.getElementById('legal-info-container');
        if (!container) return;
        container.innerHTML = '';
        if (!countryCode) return;

        const response = await ApiService.call('auth', 'get_legal_info', { country_code: countryCode });
        if (response.success && response.source_url) {
            container.innerHTML = `<a href="${response.source_url}" target="_blank" class="btn btn-outline-info btn-sm mt-2" style="width:100%;">
                <i class="fas fa-balance-scale-right"></i> Consulter la source légale (${response.source_name})</a>`;
        }
    },
    
    /**
     * Procédure de réinitialisation de mot de passe.
     */
    async resetPassword(id) {
        const user = (this.currentStaff || []).find(u => u.id === id);
        if (!user) return;

        TemplateService.showConfirm(
            "Réinitialiser le mot de passe",
            `Voulez-vous générer un nouveau mot de passe temporaire pour <strong>${user.username}</strong> ? L'utilisateur devra obligatoirement le changer à sa prochaine connexion.`,
            async () => {
                try {
                    const tempPwd = await ApiService.call('auth', 'reset_user_password', { user_id: id });
                    if (tempPwd) {
                        // On ferme la modale d'édition actuelle pour afficher le résultat
                        const overlay = document.getElementById('modal-overlay');
                        if (overlay) overlay.remove();

                        TemplateService.showAlert(
                            "Mot de passe réinitialisé",
                            `Le nouveau mot de passe temporaire pour <strong>${user.username}</strong> est : <br><br>
                             <div style="font-family: monospace; font-size: 1.3rem; letter-spacing: 2px; text-align: center; padding: 15px; background: rgba(0,0,0,0.2); border-radius: 8px; border: 1px dashed var(--primary);">
                                ${tempPwd}
                             </div><br>Veuillez le transmettre à l'utilisateur.`
                        );
                    } else {
                        UiService.showToast("Échec de la réinitialisation (compte protégé).", "error");
                    }
                } catch (error) {
                    console.error("[StaffTab] Erreur reset password:", error);
                    UiService.showToast("Erreur technique lors de la réinitialisation.", "error");
                }
            },
            "Générer"
        );
    },

    async deleteMember(id) {
        TemplateService.showConfirm(
            "Supprimer un membre",
            "Êtes-vous sûr de vouloir supprimer cet utilisateur ? Cette action est irréversible.",
            async () => {
                try {
                    const success = await ApiService.call('auth', 'delete_user', { user_id: id });
                    if (success) {
                        UiService.showToast("Utilisateur supprimé avec succès.", "success");
                        StaffTab.render(); // Rafraîchit la vue
                    } else {
                        UiService.showToast("Impossible de supprimer cet utilisateur (droits insuffisants ou compte protégé).", "error");
                    }
                } catch (error) {
                    console.error("[StaffTab] Erreur suppression:", error);
                    UiService.showToast("Erreur technique lors de la suppression.", "error");
                }
            },
            "Supprimer"
        );
    },

    /**
     * Formate une date ISO 8601 en format lisible.
     */
    _formatDate(isoDateString) {
        if (!isoDateString) return '';
        const date = new Date(isoDateString);
        return date.toLocaleDateString('fr-FR', {
            year: 'numeric', month: 'short', day: 'numeric',
            hour: '2-digit', minute: '2-digit'
        });
    }
};

window.StaffTab = StaffTab;