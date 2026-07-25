/**
 * webapp/js/components/StaffDetail.js
 * Composant pour afficher la fiche détaillée d'un membre du personnel.
 */

const StaffDetail = {
    /**
     * Affiche la vue détaillée pour un utilisateur spécifique.
     * @param {object} user - L'objet utilisateur à afficher.
     */
    render(user) {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        const imageUrl = user.photo_url || './assets/images/default-avatar.png';
        const currentUserRole = StateStore.state.currentUser?.role;

        viewport.innerHTML = `
            <div class="staff-detail-view fade-in">
                <div class="view-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <button id="back-to-staff-list" class="btn-secondary"><i class="fas fa-arrow-left" style="margin-right: 8px;"></i>Retour à la liste</button>
                    <h2 style="margin:0;">Fiche de ${user.fullname || user.username}</h2>
                    <button id="edit-staff-btn" class="btn-primary"><i class="fas fa-edit" style="margin-right: 8px;"></i>Modifier</button>
                </div>

                <div class="staff-detail-content">
                    <div class="staff-card glass-aero">
                        <div class="staff-card-header">
                            <img src="${imageUrl}" alt="Photo de ${user.fullname}" class="staff-photo">
                            <div class="staff-identity">
                               <h3>${user.fullname || 'N/A'}</h3>
                               <p>${user.position || 'Poste non défini'}</p>
                               ${TemplateService.badge(user.role, StaffTab._getBadgeClass(user.role))}
                            </div>
                        </div>
                        <div class="staff-card-body">
                            <h4><i class="fas fa-info-circle"></i> Informations professionnelles</h4>
                            <p><strong>ID Employé:</strong> 
                                ${user.employee_id ? 
                                    `<strong>${user.employee_id}</strong>
                                     <button class="btn-icon-inline" id="copy-employee-id-btn" data-value="${user.employee_id}" title="Copier l'ID" style="margin-left: 8px;">
                                         <i class="far fa-copy"></i>
                                     </button>
                                    ` : 
                                    (currentUserRole === 'Company' ? 
                                        `<span class="text-dim">Non généré</span>
                                         <button class="btn-secondary btn-sm" id="generate-employee-id-btn" data-user-id="${user.id}" style="margin-left: 10px;">
                                             <i class="fas fa-cogs"></i> Générer
                                         </button>` 
                                        : '<span class="text-dim">Non généré</span>')
                                }
                                ${user.employee_id_created_at ? 
                                    `<br><small class="text-dim" style="margin-left: 10px;">Généré le: ${new Date(user.employee_id_created_at).toLocaleDateString()}</small>` : ''
                                }
                            </p>
                            <p><strong>Nom d'utilisateur:</strong> ${user.username}</p>
                            <p><strong>Email professionnel:</strong> <a href="mailto:${user.email}">${user.email || 'N/A'}</a></p>
                            <p><strong>Téléphone professionnel:</strong> ${user.phone || 'N/A'}</p>
                            <p><strong>Date d'entrée:</strong> ${user.hire_date ? new Date(user.hire_date).toLocaleDateString() : 'N/A'}</p>
                            <p><strong>Dernière connexion:</strong> ${user.last_login ? StaffTab._formatDate(user.last_login) : 'Jamais'}</p>
                        </div>
                    </div>

                    <div class="staff-details-grid">
                        <div class="detail-section glass-aero">
                            <h4><i class="fas fa-user-shield"></i> Accès & Sécurité</h4>
                            <p><strong>Permissions Spécifiques:</strong></p>
                            <div id="staff-permissions-list">Chargement...</div>
                        </div>
                        <div class="detail-section glass-aero">
                            <h4><i class="fas fa-address-card"></i> Données Administratives</h4>
                            <p class="text-dim">Section en cours de développement.</p>
                            <!-- Futurs champs: Nationalité, Type de contrat, etc. -->
                        </div>
                        <div class="detail-section glass-aero">
                            <h4><i class="fas fa-file-signature"></i> Documents</h4>
                            <p class="text-dim">Section en cours de développement.</p>
                            <!-- Futurs champs: Contrat, NDA, etc. -->
                        </div>
                    </div>
                </div>
            </div>
            <style>
                .staff-detail-content { display: grid; grid-template-columns: 320px 1fr; gap: 20px; }
                .staff-card { padding: 20px; }
                .staff-card-header { display: flex; align-items: center; gap: 20px; padding-bottom: 20px; border-bottom: 1px solid var(--glass-border); }
                .staff-photo { width: 80px; height: 80px; border-radius: 50%; object-fit: cover; border: 3px solid var(--primary-color); }
                .staff-identity h3 { margin: 0 0 5px 0; }
                .staff-identity p { margin: 0; color: var(--text-dim); }
                .staff-card-body { padding-top: 20px; }
                .staff-card-body h4 { margin-bottom: 15px; }
                .staff-card-body p { margin: 8px 0; }
                .staff-details-grid { display: grid; grid-auto-rows: min-content; gap: 20px; }
                .detail-section { padding: 20px; }
                .detail-section h4 { margin-top: 0; margin-bottom: 15px; }
            </style>
        `;

        this.bindEvents(user);
        this.loadPermissions(user);
    },

    bindEvents(user) {
        const backBtn = document.getElementById('back-to-staff-list');
        if (backBtn) backBtn.onclick = () => StaffTab.render();

        const editBtn = document.getElementById('edit-staff-btn');
        if (editBtn) editBtn.onclick = () => StaffTab.editMember(user.id);

        const generateIdBtn = document.getElementById('generate-employee-id-btn');
        if (generateIdBtn) generateIdBtn.onclick = () => this.generateEmployeeId(user);

        const copyIdBtn = document.getElementById('copy-employee-id-btn');
        if (copyIdBtn) {
            copyIdBtn.onclick = () => {
                const valueToCopy = copyIdBtn.dataset.value;
                navigator.clipboard.writeText(valueToCopy).then(() => {
                    UiService.showToast(`ID ${valueToCopy} copié.`, "success");
                }).catch(err => {
                    UiService.showToast("Erreur de copie.", "error");
                });
            };
        }
    },

    /**
     * Charge et affiche les permissions granulaires de l'utilisateur.
     * @param {object} user 
     */
    loadPermissions(user) {
        const container = document.getElementById('staff-permissions-list');
        if (!container) return;

        let perms = {};
        try {
            perms = user.permissions_json ? JSON.parse(user.permissions_json) : {};
        } catch (e) {
            container.innerHTML = '<p style="color: var(--status-error);">Erreur de format des permissions.</p>';
            return;
        }

        const permKeys = Object.keys(perms);
        if (permKeys.length === 0) {
            container.innerHTML = '<p class="text-dim">Aucune permission spécifique accordée.</p>';
            return;
        }

        container.innerHTML = `<ul>${permKeys.map(key => `<li>${key}</li>`).join('')}</ul>`;
    },

    /**
     * Gère la génération de l'ID employé.
     * @param {object} user 
     */
    generateEmployeeId(user) {
        TemplateService.showConfirm(
            "Générer un ID Employé",
            `Voulez-vous générer un identifiant unique pour <strong>${user.fullname || user.username}</strong> ? Cette action est irréversible.`,
            async () => {
                UiService.showToast("Génération de l'ID en cours...", "info");
                try {
                    const result = await ApiService.call('auth', 'generate_employee_id', { user_id: user.id });

                    if (result.success) {
                        UiService.showToast(`ID ${result.employee_id} généré avec succès.`, "success");
                        user.employee_id = result.employee_id; // Mettre à jour l'objet local
                        this.render(user); // Re-rendre la vue pour afficher le nouvel ID
                        StaffTab.render(); // Rafraîchir la liste principale en arrière-plan
                    } else {
                        UiService.showToast(result.message || "Échec de la génération de l'ID.", "error");
                    }
                } catch (error) {
                    console.error("Erreur lors de la génération de l'ID employé:", error);
                    UiService.showToast("Erreur technique.", "error");
                }
            }, "Générer"
        );
    }
};

window.StaffDetail = StaffDetail;