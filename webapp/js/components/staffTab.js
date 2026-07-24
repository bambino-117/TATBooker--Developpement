/**
 * StaffTab.js
 * Gère l'affichage et l'administration des membres du personnel (Table 'users').
 */
const StaffTab = {
    /**
     * Méthode principale de rendu de l'onglet.
     */
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        // 1. Initialisation avec le template de base
        try {
            viewport.innerHTML = TemplateService.staffTabContent();
            const tableWrapper = viewport.querySelector('.staff-table-wrapper');
            if (tableWrapper) {
                tableWrapper.innerHTML = '<div class="center-content"><p class="pulsing">Chargement de la liste du personnel...</p></div>';
            }

            // 2. Récupération des utilisateurs depuis le backend via le handler auth
            const staff = await ApiService.call('auth', 'get_staff_list', {});
            
            this.currentStaff = staff; // Mémorise la liste pour l'édition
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
        if (!container) return;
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
        const lastLoginDisplay = u.last_login ? this._formatDate(u.last_login) : 'Jamais';
        const currentUserId = StateStore.state.currentUser?.id;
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
                <td><strong>${u.username}</strong></td>
                <td>${TemplateService.badge(u.role, badgeClass)}</td>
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
                    <div class="row-actions">
                        <button class="btn-icon" data-action="detail" data-id="${u.id}" title="Fiche détaillée"><i class="fas fa-address-card"></i></button>
                        <button class="btn-icon" data-action="perms" data-id="${u.id}" title="Permissions">⚿</button>
                        <button class="btn-icon" data-action="edit" data-id="${u.id}" title="Modifier">✎</button>                        
                        ${(u.role !== 'Admin' && u.id !== currentUserId) ? `<button class="btn-icon btn-delete" data-action="delete" data-id="${u.id}" title="Supprimer">✖︎</button>` : ''}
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

    bindEvents(container) {
        if (!container) return;

        // 1. Bouton Création (Header)
        const createBtn = container.querySelector('#btn-staff-create');
        if (createBtn) createBtn.onclick = () => this.showCreateUserModal();

        // 2. Actions du tableau (Délégation)
        const tbody = container.querySelector('tbody');
        if (tbody) {
            tbody.onclick = (e) => {
                const btn = e.target.closest('[data-action]');
                if (!btn) return;
                
                const id = parseInt(btn.dataset.id);
                const action = btn.dataset.action;

                if (action === 'perms') this.editPermissions(id);
                if (action === 'detail') this.showStaffDetail(id);
                if (action === 'edit') this.editMember(id);
                if (action === 'delete') this.deleteMember(id);
                if (action === 'set-log-level') this.handleLogLevelChange(e); // Géré par un 'change' listener
                if (action === 'copy-id') {
                    const valueToCopy = btn.dataset.value;
                    navigator.clipboard.writeText(valueToCopy).then(() => {
                        UiService.showToast(`ID ${valueToCopy} copié.`, "success");
                    }).catch(err => {
                        UiService.showToast("Erreur de copie.", "error");
                    });
                }
            };
        }

        // 3. Actions sur les menus déroulants de log
        const logLevelSelects = container.querySelectorAll('.log-level-select');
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
        console.log("[StaffTab] Affichage de la modale de création d'utilisateur.");
        const bodyHtml = TemplateService.staffForm();

        TemplateService.showFormModal("Nouvel Utilisateur", bodyHtml, async () => {
            console.log("[StaffTab] Tentative de création d'utilisateur...");
            const username = document.getElementById('form-staff-username').value.trim();
            const fullname = document.getElementById('form-staff-fullname').value.trim();
            const password = document.getElementById('form-staff-password').value;
            const email = document.getElementById('form-staff-email').value.trim();
            const role = document.getElementById('form-staff-role').value;
            const phone = document.getElementById('form-staff-phone').value.trim();

            if (!username || !password) {
                console.warn("[StaffTab] Nom d'utilisateur ou mot de passe manquant.");
                UiService.showToast("Le nom d'utilisateur et le mot de passe sont obligatoires.", "warning");
                return false;
            }

            // Validation de la complexité du mot de passe (Objectif 35)
            if (password.length < 8) {
                console.warn("[StaffTab] Mot de passe trop court.");
                UiService.showToast("Le mot de passe doit contenir au moins 8 caractères.", "warning");
                return false;
            }
            if (!/\d/.test(password)) {
                console.warn("[StaffTab] Mot de passe sans chiffre.");
                UiService.showToast("Le mot de passe doit contenir au moins un chiffre.", "warning");
                return false;
            }

            const success = await ApiService.call('auth', 'add_user', { username, password, role, email, fullname, phone });
            if (success) {
                console.log(`[StaffTab] Utilisateur ${username} créé avec succès.`);
                UiService.showToast(`Utilisateur ${username} créé avec succès.`, "success");
                // Rafraîchissement intelligent selon l'onglet actif
                if (StateStore.state.activeTab === 'staff') StaffTab.render();
                else if (StateStore.state.activeTab === 'settings') SettingsTab.render();
                return true;
            }

            UiService.showToast("Erreur lors de la création (l'utilisateur existe peut-être déjà).", "error");
            console.error(`[StaffTab] Échec de la création de l'utilisateur ${username}.`);
            return false;
        }, "Créer", "Annuler", () => {
            // Callback pour lier l'événement du toggle mot de passe
            const toggle = document.getElementById('toggle-new-password');
            const passInput = document.getElementById('form-staff-password');
            if (toggle && passInput) {
                toggle.addEventListener('click', () => {
                    const isPassword = passInput.type === 'password';
                    passInput.type = isPassword ? 'text' : 'password';
                });
            }
        }, "Créer");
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

        TemplateService.showFormModal(`Permissions : ${user.username}`, bodyHtml, async () => {
            const checkboxes = document.querySelectorAll('.perm-checkbox');
            const newPerms = {};
            
            checkboxes.forEach(cb => {
                if (cb.checked) {
                    const key = cb.dataset.key;
                    const tempCb = document.querySelector(`.temp-perm-checkbox[data-key="${key}"]`);
                    if (tempCb && tempCb.checked) {
                        const expiration = new Date();
                        expiration.setHours(expiration.getHours() + 24); // 24 heures à partir de maintenant
                        newPerms[key] = { value: true, expires_at: expiration.toISOString() };
                    } else {
                        newPerms[key] = true;
                    }
                }
            });

            const success = await ApiService.call('auth', 'update_user_permissions', { user_id: id, permissions: newPerms });
            if (success) {
                UiService.showToast("Permissions mises à jour avec succès.", "success");
                // Mise à jour locale pour éviter un rechargement complet
                user.permissions_json = JSON.stringify(newPerms);
                StaffTab.render();
                return true;
            }

            UiService.showToast("Erreur lors de la mise à jour des droits.", "error");
            return false;
        }, "Enregistrer les droits");
    },

    /**
     * Affiche une modale pour modifier un utilisateur existant.
     */
    editMember(id) {
        const user = (this.currentStaff || []).find(u => u.id === id);
        if (!user) return;

        const bodyHtml = TemplateService.staffForm(user);

        TemplateService.showFormModal(`Modifier ${user.username}`, bodyHtml, async () => {
            const email = document.getElementById('form-staff-email').value.trim();
            const fullname = document.getElementById('form-staff-fullname').value.trim();
            const phone = document.getElementById('form-staff-phone').value.trim();
            const role = document.getElementById('form-staff-role').value;
            const position = document.getElementById('form-staff-position').value.trim();

            const success = await ApiService.call('auth', 'update_user', { user_id: id, role, email, fullname, phone, position });
            if (success) {
                UiService.showToast(`Utilisateur ${user.username} mis à jour.`, "success");
                StaffTab.render(); // Rafraîchit le tableau
                return true;
            }

            UiService.showToast("Erreur lors de la mise à jour.", "error");
            return false;
        }, "Enregistrer", "Annuler", () => {
            // Lier l'action du bouton de réinitialisation de mot de passe
            const resetBtn = document.querySelector('[data-action="reset-password"]');
            if (resetBtn) {
                resetBtn.addEventListener('click', () => this.resetPassword(id));
            }
        }, "Enregistrer");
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