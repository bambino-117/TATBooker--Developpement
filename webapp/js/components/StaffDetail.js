/**
 * webapp/js/components/StaffDetail.js
 * Composant pour afficher la fiche détaillée d'un membre du personnel.
 */

const StaffDetail = {
    /**
     * Mappage des pays et de leurs devises acceptées.
     * Idéalement, cela pourrait venir d'un service de configuration.
     */
    countryCurrencyMap: {
        'ZA': { name: 'Afrique du Sud', currencies: ['ZAR', 'USD', 'EUR'] },
        'FR': { name: 'France', currencies: ['EUR'] },
        'US': { name: 'États-Unis', currencies: ['USD'] }
    },

    /**
     * Affiche la vue détaillée pour un utilisateur spécifique.
     * @param {object} user - L'objet utilisateur à afficher.
     */
    render(user) {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        const imageUrl = user.photo_url || './assets/images/default-avatar.png';
        const countryName = user.country_code ? (this.countryCurrencyMap[user.country_code]?.name || user.country_code) : 'N/A';
        const currency = user.currency || 'N/A';
        const currentUserRole = StateStore.state.currentUser?.role;
        const canViewSensitiveData = currentUserRole === 'Company' || currentUserRole === 'Admin';

        // Logique pour le badge "Données sensibles"
        const hasSensitiveData = user.country_code || user.currency || user.hire_date || user.date_of_birth;
        
        let badgeTitle = "Cliquer pour afficher/masquer les données RH";
        if (user.last_sensitive_data_viewer) {
            const viewer = user.last_sensitive_data_viewer;
            const viewDate = new Date(viewer.timestamp).toLocaleString('fr-FR');
            badgeTitle += `\nDernière consultation par ${viewer.username} le ${viewDate}`;
        }

        // On génère le badge manuellement pour y ajouter un data-action et un style
        const sensitiveDataBadge = canViewSensitiveData && hasSensitiveData
            ? `<span class="status-badge status-contacted interactive-badge" data-action="toggle-sensitive-data" title="${badgeTitle}">
                 Données sensibles <i class="fas fa-eye-slash" style="margin-left: 5px;"></i></span>`
            : '';

        viewport.innerHTML = `
            <div class="staff-detail-view fade-in">
                <div class="view-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <button id="back-to-staff-list" class="btn-secondary"><i class="fas fa-arrow-left" style="margin-right: 8px;"></i>Retour à la liste</button>
                    <h2 style="margin:0;">Fiche de ${user.fullname || user.username} ${sensitiveDataBadge}</h2>
                    <button id="edit-staff-btn" class="btn-primary"><i class="fas fa-edit" style="margin-right: 8px;"></i>Modifier</button>
                </div>

                <div class="staff-detail-content">
                    <div class="staff-card glass-aero">
                        <div class="staff-card-header">
                            <img src="${imageUrl}" alt="Photo de ${user.fullname}" class="staff-photo">
                            <div class="staff-identity">
                               <h3 style="display: flex; align-items: center; gap: 10px;">${user.fullname || 'N/A'} ${sensitiveDataBadge}</h3>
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
                                    (canViewSensitiveData ? 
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
                            ${canViewSensitiveData && hasSensitiveData ? `
                                <div id="sensitive-data-section" style="display: none;">
                                    <hr style="border-color: var(--glass-border); margin: 10px 0;">
                                    <p><strong>Pays:</strong> ${countryName}</p>
                                    <p><strong>Devise du salaire:</strong> ${currency}</p>
                                    <p><strong>Date d'entrée:</strong> ${user.hire_date ? new Date(user.hire_date).toLocaleDateString() : 'N/A'}</p>
                                    <p><strong>Date de naissance:</strong> ${user.date_of_birth ? new Date(user.date_of_birth).toLocaleDateString() : 'N/A'}</p>
                                    <p><strong>N° Sécurité Sociale:</strong> ${user.national_number || 'N/A'}</p>
                                    <hr style="border-color: var(--glass-border); margin: 10px 0;">
                                </div>
                            ` : ''}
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

        // Note: Le bouton d'édition est géré par StaffTab.editMember qui utilise un TemplateService.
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

        // Événement pour le badge de données sensibles
        const toggleBadge = document.querySelector('[data-action="toggle-sensitive-data"]');
        if (toggleBadge) {
            toggleBadge.onclick = () => {
                const section = document.getElementById('sensitive-data-section');
                const icon = toggleBadge.querySelector('i');
                if (section) {
                    const isVisible = section.style.display !== 'none';
                    section.style.display = isVisible ? 'none' : 'block';
                    
                    // Mettre à jour l'icône
                    if (icon) {
                        icon.className = isVisible ? 'fas fa-eye-slash' : 'fas fa-eye';
                    }

                    // Si on vient de rendre la section visible, on log l'action d'audit
                    if (!isVisible) {
                        console.log(`[AUDIT] Consultation des données sensibles pour l'utilisateur ID: ${user.id}`);
                        ApiService.call('auth', 'log_sensitive_data_view', { target_user_id: user.id });
                    }
                }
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
    },

    /**
     * Génère le HTML pour le formulaire d'édition avec les champs pays/devise.
     * @param {object} user - L'objet utilisateur.
     * @returns {string} Le HTML du formulaire.
     */
    getEditFormHTML(user) {
        const countryOptions = Object.entries(this.countryCurrencyMap).map(([code, data]) => 
            `<option value="${code}" ${user.country_code === code ? 'selected' : ''}>${data.name}</option>`
        ).join('');

        return `
            <!-- ... autres champs du formulaire ... -->
            <div class="form-group">
                <label for="employee-country">Pays</label>
                <select id="employee-country" class="form-control">
                    <option value="">-- Sélectionner un pays --</option>
                    ${countryOptions}
                </select>
            </div>
            <div class="form-group">
                <label for="employee-currency">Devise du Salaire</label>
                <select id="employee-currency" class="form-control" ${!user.country_code ? 'disabled' : ''}>
                    <!-- Les options seront chargées dynamiquement -->
                </select>
            </div>
            <!-- ... autres champs ... -->
        `;
    },

    /**
     * Met à jour les options de devise en fonction du pays sélectionné.
     */
    updateCurrencyOptions(selectedCountry, currentCurrency) {
        const currencySelect = document.getElementById('employee-currency');
        const currencies = this.countryCurrencyMap[selectedCountry]?.currencies || [];
        currencySelect.innerHTML = currencies.map(c => `<option value="${c}" ${c === currentCurrency ? 'selected' : ''}>${c}</option>`).join('');
        currencySelect.disabled = currencies.length === 0;
    }
};

window.StaffDetail = StaffDetail;