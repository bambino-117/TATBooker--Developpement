/**
 * webapp/js/services/TemplateService.js
 * Fournit des fonctions pour générer des fragments HTML réutilisables.
 */
console.log("[Service] TemplateService.js: Chargement du service de templates...");

const TemplateService = {

    /**
     * Génère le contenu HTML pour la modale de détail d'un partenaire.
     * @param {object} partner - L'objet partenaire.
     * @param {string} userRole - Le rôle de l'utilisateur actuel.
     * @returns {string} Le HTML du contenu de la modale.
     */
    partnerDetail(partner, userRole) {
        const isCompany = userRole === 'Company';

        // Condition pour afficher le bouton "Éditer"
        const editButtonHtml = isCompany ? `
            <button id="partner-edit-btn" class="btn-primary" data-partner-id="${partner.id}">
                <i class="fas fa-edit"></i> Éditer
            </button>
        ` : '';

        // Gestion de l'image du partenaire avec un placeholder
        const imageUrl = partner.image_url || 'assets/images/placeholder-image.png';

        return `
            <div class="partner-detail-modal">
                <div class="modal-header">
                    <h2>${partner.nom}</h2>
                    <div class="header-actions">
                        <span class="favorite-star ${partner.isFavorite ? 'favorited' : ''}" data-action="favorite" data-id="${partner.id}" title="Favori" style="margin-right: 15px; font-size: 1.5rem;">★</span>
                        ${editButtonHtml}
                    </div>
                </div>
                <div class="modal-body">
                    <div class="partner-main-content">
                        <div class="partner-image-container">
                            <img src="${imageUrl}" alt="Image de ${partner.nom}" class="partner-image">
                        </div>
                        <div class="partner-info-container">
                            <div class="partner-section">
                                <h4><i class="fas fa-id-card"></i> Identité</h4>
                                <p><strong>Type:</strong> ${partner.type}</p>
                                <p><strong>Localité:</strong> ${partner.localite}</p>
                                <p><strong>Hashtags:</strong> ${partner.hashtags || 'N/A'}</p>
                            </div>

                            <div class="partner-section">
                                <h4><i class="fas fa-address-book"></i> Contact</h4>
                                <p><strong>Personne de contact:</strong> ${partner.contact_personne || 'N/A'}</p>
                                <p><strong>Email:</strong> <a href="mailto:${partner.contact_email}">${partner.contact_email}</a></p>
                                <p><strong>Téléphone:</strong> <a href="tel:${partner.contact_tel}">${partner.contact_tel}</a></p>
                            </div>

                            <div class="partner-section">
                                <h4><i class="fas fa-euro-sign"></i> Tarifs & Devises</h4>
                                <p><strong>Prix Bas:</strong> ${partner.prix_bas} ${partner.devise}</p>
                                <p><strong>Prix Haut:</strong> ${partner.prix_haut} ${partner.devise}</p>
                            </div>

                            ${(partner.iban || partner.swift) ? `
                            <div class="partner-section">
                                <h4><i class="fas fa-university"></i> Informations Bancaires</h4>
                                <p><strong>IBAN:</strong> ${partner.iban || 'N/A'}
                                    ${partner.iban ? `<button class="btn-icon-inline" data-action="copy" data-value="${partner.iban}" title="Copier l'IBAN"><i class="far fa-copy"></i></button>` : ''}
                                </p>
                                <p><strong>SWIFT/BIC:</strong> ${partner.swift || 'N/A'}
                                    ${partner.swift ? `<button class="btn-icon-inline" data-action="copy" data-value="${partner.swift}" title="Copier le SWIFT/BIC"><i class="far fa-copy"></i></button>` : ''}
                                </p>
                            </div>
                            ` : ''}
                        </div>
                    </div>
                    <div class="partner-section" style="margin-top: 20px;">
                        <h4><i class="fas fa-info-circle"></i> Informations Complémentaires</h4>
                        <p><strong>Notes:</strong><br>${partner.notes ? partner.notes.replace(/\n/g, '<br>') : 'Aucune note.'}</p>
                        <p><strong>Dernière mise à jour:</strong> ${new Date(partner.updated_at).toLocaleDateString()}</p>
                    </div>
                </div>
            </div>
            <style>
                .partner-detail-modal .modal-body { padding-top: 20px; }
                .partner-main-content { display: grid; grid-template-columns: 200px 1fr; gap: 25px; }
                .partner-image-container { width: 200px; height: 200px; border-radius: 8px; overflow: hidden; background-color: var(--bg-medium); }
                .partner-image { width: 100%; height: 100%; object-fit: cover; }
                .partner-info-container { display: flex; flex-direction: column; gap: 15px; }

                .partner-detail-modal .modal-header { display: flex; justify-content: space-between; align-items: center; }
                .partner-detail-modal h2 { margin: 0; }
                .partner-section { padding-bottom: 10px; border-bottom: 1px solid var(--glass-border); }
                .partner-info-container .partner-section:last-child { border-bottom: none; }
                .partner-section h4 { margin-bottom: 10px; color: var(--primary-color); }
                .partner-section h4 i { margin-right: 8px; }
                .partner-section p { margin: 5px 0; }
                .btn-icon-inline { background: none; border: none; cursor: pointer; color: var(--text-dim); margin-left: 8px; font-size: 0.9em; transition: color 0.2s; }
                .btn-icon-inline:hover { color: var(--primary-color); }
            </style>
        `;
    },

    /**
     * Génère le HTML pour une ligne du tableau des partenaires.
     * @param {object} partner - L'objet partenaire.
     * @param {string} uboAlertHtml - Le HTML pour le badge d'alerte UBO.
     * @param {boolean} isDiscreetMode - Si le mode discret est activé.
     * @returns {string} Le HTML de la ligne <tr>.
     */
    partnerRow(partner, uboAlertHtml, isDiscreetMode) {
        const favoriteStar = `<span class="favorite-star ${partner.isFavorite ? 'favorited' : ''}" data-action="favorite" data-id="${partner.id}" title="Favori">★</span>`;
        const priceHtml = isDiscreetMode ? '<span>***</span>' : `${partner.prix_bas || 0} - ${partner.prix_haut || 0} ${partner.devise || 'EUR'}`;
        const negotiateButton = `<button class="btn-secondary btn-sm" data-action="negotiate" data-id="${partner.id}" data-price="${partner.prix_bas}" style="margin-left: 10px;">Négocier</button>`;

        return `
            <tr data-partner-id="${partner.id}">
                <td style="text-align: center; vertical-align: middle;">
                    <button class="btn-icon" data-action="detail" data-id="${partner.id}" title="Voir le détail">
                        <i class="fas fa-search-plus"></i>
                    </button>
                </td>
                <td>${partner.nom} ${uboAlertHtml}</td>
                <td>${partner.localite}</td>
                <td>${partner.type}</td>
                <td style="text-align: right; white-space: nowrap;">
                    ${favoriteStar}
                    <span style="display: inline-block; width: 120px; text-align: right; margin: 0 10px;">${priceHtml}</span>
                    ${negotiateButton}
                </td>
            </tr>`;
    },

    /**
     * Génère le HTML pour le formulaire d'ajout de prospect.
     * @param {object} prospectData - Données existantes du prospect (pour édition future).
     * @param {Array<string>} partnerTypes - Liste des types de partenaires disponibles.
     * @returns {string} Le HTML du formulaire.
     */
    prospectForm(prospectData = {}, partnerTypes = []) {
        const createClearableHTML = (id, label, placeholder, value = '') => {
            return `<label for="${id}">${label}</label><div class="clearable-input-container">
                <input type="text" id="${id}" class="clearable-input" placeholder="${placeholder}" value="${value || ''}">
                <button type="button" class="clear-button" data-target-id="${id}">×</button></div>`;
        };

        return `
            <div class="prospect-form-container">
                <div class="form-section">
                    <h4 class="form-section-title">Identité du Prospect</h4>
                    <div class="form-grid">
                        <div class="form-group span-2">${createClearableHTML('form-prospect-nom', "Nom du prospect", "Ex: Future Lodge", prospectData.nom)}</div>
                        <div class="form-group">
                            <label>Type</label>
                            <select id="form-prospect-type" class="glass-aero">
                                ${partnerTypes.map(t => `<option value="${t}" ${prospectData.type === t ? 'selected' : ''}>${t}</option>`).join('')}
                                <option value="Client" ${prospectData.type === 'Client' ? 'selected' : ''}>Client</option>
                            </select>
                        </div>
                        <div class="form-group">${createClearableHTML('form-prospect-localite', "Localité", "Ex: Cape Town", prospectData.localite)}</div>
                    </div>
                </div>

                <div class="form-section">
                    <h4 class="form-section-title">Contact</h4>
                    <div class="form-grid">
                        <div class="form-group">${createClearableHTML('form-prospect-contact-nom', "Personne de contact", "Prénom Nom", prospectData.contact_nom)}</div>
                        <div class="form-group">${createClearableHTML('form-prospect-email', "Email", "contact@futurelodge.com", prospectData.email)}</div>
                        <div class="form-group span-2">${createClearableHTML('form-prospect-telephone', "Téléphone", "+27 21 123 4567", prospectData.telephone)}</div>
                    </div>
                </div>

                <div class="form-section">
                    <h4 class="form-section-title">Suivi</h4>
                    <div class="form-grid">
                        <div class="form-group">
                            <label for="form-prospect-dernier-contact">Dernier contact</label>
                            <input type="date" id="form-prospect-dernier-contact" value="${prospectData.dernier_contact || ''}">
                        </div>
                        <div class="form-group span-2">
                            <label for="form-prospect-notes">Notes</label>
                            <textarea id="form-prospect-notes" rows="3" placeholder="Détails sur le prospect, prochaines étapes...">${prospectData.notes || ''}</textarea>
                        </div>
                    </div>
                </div>
            </div>
        `;
    },

    /**
     * Génère le HTML pour le formulaire d'ajout/édition d'un membre du staff. 
     * @param {object} userData - Données existantes de l'utilisateur.
     * @returns {string} Le HTML du formulaire.
     */
    staffForm(userData = {}) {
        const isEditing = userData && userData.id;
        const currentUserRole = StateStore.state.currentUser?.role;
        const isSelfEdit = isEditing && userData.id === StateStore.state.currentUser?.id;
        const canEditSensitiveData = currentUserRole === 'Company' || currentUserRole === 'Admin';

        const createClearableHTML = (id, label, placeholder, value = '', type = 'text', disabled = false) => {
            const disabledAttr = disabled ? 'disabled style="opacity:0.7;"' : '';
            return `<label for="${id}">${label}</label><div class="clearable-input-container">
                <input type="${type}" id="${id}" class="clearable-input" placeholder="${placeholder}" value="${value || ''}" ${disabledAttr}>
                ${!disabled ? `<button type="button" class="clear-button" data-target-id="${id}">×</button>` : ''}</div>`;
        };

        return `
            <form id="staff-form" class="staff-form-container" onsubmit="return false;">
                <style>.form-grid { grid-template-columns: 1fr 1fr !important; }</style>
                <div class="form-section">
                    <h4 class="form-section-title">Identifiants</h4>
                    <div class="form-grid">
                        <div class="form-group">${createClearableHTML('form-staff-username', "Nom d'utilisateur", "Identifiant unique", userData.username, 'text', isEditing)}</div>
                        <div class="form-group">${createClearableHTML('form-staff-fullname', "Nom complet", "Prénom Nom", userData.fullname)}</div>
                        ${!isEditing ? `
                        <div class="form-group span-2">
                            <label for="form-staff-password">Mot de passe</label>
                            <div class="clearable-input-container" style="position:relative;">
                                <input type="password" id="form-staff-password" name="password" placeholder="•••••••• (min. 8 car., 1 chiffre)" value="">
                                <span id="toggle-new-password" style="position:absolute; right:10px; top:50%; transform:translateY(-50%); cursor:pointer; color:var(--text-dim);">👁</span>
                            </div>
                        </div>
                        ` : ''}
                    </div>
                </div>

                <div class="form-section">
                    <h4 class="form-section-title">Informations & Rôle</h4>
                    <div class="form-grid">
                        <div class="form-group">${createClearableHTML('form-staff-email', "Email", "contact@tatbooker.dev", userData.email, 'email')}</div>
                        <div class="form-group">${createClearableHTML('form-staff-phone', "Téléphone pro.", "+33 6 ...", userData.phone)}</div>
                        <div class="form-group">
                            <label>Rôle</label>
                            <select id="form-staff-role" class="glass-aero" ${isSelfEdit && currentUserRole !== 'Admin' ? 'disabled' : ''}>
                                <option value="Employee" ${userData.role === 'Employee' ? 'selected' : ''}>Employee</option>
                                <option value="Editor" ${userData.role === 'Editor' ? 'selected' : ''}>Editor</option>
                                <option value="Company" ${userData.role === 'Company' ? 'selected' : ''}>Company</option>
                                <option value="Admin" ${userData.role === 'Admin' ? 'selected' : ''}>Admin</option>
                            </select>
                            ${isSelfEdit && currentUserRole !== 'Admin' ? '<small class="text-dim">Vous ne pouvez pas modifier votre propre rôle.</small>' : ''}
                        </div>
                        <div class="form-group">${createClearableHTML('form-staff-position', "Poste / Fonction", "Ex: Agent de réservation", userData.position)}</div>
                        ${canEditSensitiveData ? `
                            <div class="form-group">
                                <label for="form-staff-hire-date">Date d'embauche</label>
                                <input type="date" id="form-staff-hire-date" value="${userData.hire_date || ''}">
                            </div>
                            <div class="form-group">
                                <label for="form-staff-dob">Date de naissance</label>
                                <input type="date" id="form-staff-dob" value="${userData.date_of_birth || ''}">
                            </div>
                            <div class="form-group">
                                ${createClearableHTML('form-staff-ssn', "N° Sécurité Sociale", "Numéro national", userData.national_number, 'text')}
                            </div>
                            <div class="form-group">
                                <label for="employee-country">Pays</label>
                                <select id="employee-country" class="form-control">
                                    <option value="">-- Sélectionner un pays --</option>
                                    <option value="ZA" ${userData.country_code === 'ZA' ? 'selected' : ''}>Afrique du Sud</option>
                                    <option value="FR" ${userData.country_code === 'FR' ? 'selected' : ''}>France</option>
                                    <option value="US" ${userData.country_code === 'US' ? 'selected' : ''}>États-Unis</option>
                                </select>
                                <div id="legal-info-container" class="mt-1"></div>
                            </div>
                            <div class="form-group">
                                <label for="employee-currency">Devise du Salaire</label>
                                <select id="employee-currency" class="form-control" ${!userData.country_code ? 'disabled' : ''}>
                                    <!-- Options chargées dynamiquement -->
                                </select>
                            </div>
                        ` : ''}
                        <div class="form-group span-2">${createClearableHTML('form-staff-notes', "Notes internes", "Informations internes sur l'utilisateur", userData.notes)}</div>
                    </div>
                </div>

                ${canEditSensitiveData ? `
                <div class="form-section">
                    <h4 class="form-section-title">Rémunération</h4>
                    <div class="form-grid">
                        <div class="form-group">
                            <label for="form-staff-commission-pct">Commission de vente (%)</label>
                            <div class="input-group">
                                <input type="number" id="form-staff-commission-pct" class="form-control" 
                                       placeholder="Ex: 5" value="${userData.sales_commission_pct || ''}" 
                                       step="0.1">
                            </div>
                        </div>
                        <div class="form-group span-2">
                            <label for="form-staff-hourly-wage">Taux Horaire Brut</label>
                            <div class="input-group">
                                ${userData.is_wage_locked ? `
                                    <button id="wage-unlock-btn" class="btn btn-outline-warning" type="button" title="Déverrouiller pour modifier">
                                        <i class="fas fa-lock"></i>
                                    </button>
                                ` : ''}
                                <input type="number" id="form-staff-hourly-wage" class="form-control" 
                                       placeholder="Ex: 12.50" value="${userData.hourly_wage || ''}" 
                                       ${userData.is_wage_locked ? 'disabled' : ''}
                                       step="0.01">
                                <span id="wage-currency-symbol" class="input-group-text">--</span>
                                <button id="wage-help-btn" class="btn btn-outline-info" type="button" title="Aide sur le salaire minimum légal">
                                    <i class="fas fa-question-circle"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
                ` : ''}
                ${isEditing ? `
                <div style="margin-top: 20px; padding-top: 15px; border-top: 1px solid var(--glass-border);">
                    <button type="button" class="btn-secondary" style="width: 100%; background: rgba(251, 191, 36, 0.1); color: var(--status-warning);" data-action="reset-password" data-id="${userData.id}">
                        ⟲ Réinitialiser le mot de passe
                    </button>
                </div>` : ''}
            </form>`;
    },

    /**
     * Génère le contenu HTML de base pour l'onglet Staff.
     * @returns {string} Le HTML de la structure de l'onglet.
     */
    staffTabContent() {
        return `
            <div class="staff-view fade-in">
                <div class="view-header" style="margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center;">
                    <h2 style="margin:0;">Gestion du Personnel</h2>
                    <button class="btn-primary" id="btn-staff-create" style="padding: 8px 16px; border-radius: 6px;">
                        + Créer un utilisateur
                    </button>
                </div>
                <div class="table-container staff-table-wrapper">
                    <!-- Le tableau du personnel sera injecté ici -->
                </div>
            </div>
        `;
    },

    /**
     * Génère un badge de statut.
     * @param {string} text - Le texte du badge.
     * @param {string} [className=''] - Classe CSS additionnelle pour la couleur.
     * @param {string} [title=''] - Texte de l'infobulle (tooltip).
     * @returns {string} Le HTML du badge.
     */
    badge(text, className = '', title = '') {
        const titleAttr = title ? `title="${title}"` : '';
        return `
            <span class="status-badge ${className}" ${titleAttr}>
                ${text}
            </span>`;
    },

    /**
     * Affiche une modale de formulaire générique.
     * @param {string} title - Titre de la modale.
     * @param {string} bodyHtml - Contenu HTML du formulaire.
     * @param {function} onConfirm - Callback à exécuter lors de la confirmation.
     * @param {string} confirmText - Texte du bouton de confirmation.
     * @param {string} cancelText - Texte du bouton d'annulation.
     * @param {function} onDisplay - Callback exécuté après l'affichage de la modale.
     */
    showFormModal(title, bodyHtml, onConfirm, confirmText = "Enregistrer", cancelText = "Annuler", onDisplay = null) {
        const modalId = 'form-modal-' + Date.now();
        const modalHtml = `
            <div id="${modalId}" class="modal-overlay active fade-in">
                <div class="modal-content glass slide-up" style="max-width: 500px;">
                    <div class="modal-header">
                        <h2 class="modal-title">${title}</h2>
                        <button class="btn-close" data-action="close">&times;</button>
                    </div>
                    <div class="modal-body">${bodyHtml}</div>
                    <div class="modal-footer">
                        <button class="btn-secondary" data-action="close">${cancelText}</button>
                        <button class="btn-primary" data-action="confirm">${confirmText}</button>
                    </div>
                </div>
            </div>
        `;
        
        const container = document.createElement('div');
        container.innerHTML = modalHtml;
        const modalEl = container.querySelector('.modal-overlay.active.fade-in') || container.firstElementChild;
        if (!modalEl) {
            console.error('[TemplateService] Impossible de créer la modale de formulaire : élément modal introuvable.');
            return;
        }
        document.body.appendChild(modalEl);

        const closeBtn = modalEl.querySelector('[data-action="close"]');
        const confirmBtn = modalEl.querySelector('[data-action="confirm"]');

        if (closeBtn) { closeBtn.addEventListener('click', () => modalEl.remove()); }
        if (confirmBtn) {
            confirmBtn.addEventListener('click', async () => {
                const result = await onConfirm();
                if (result !== false) {
                    modalEl.remove();
                }
            });
        }

        if (onDisplay) {
            onDisplay(modalEl);
        }
    },

    // ... autres fonctions de template (comme searchEntry, etc.)

    searchEntry(id, placeholder, value = '') {
        return `
            <div class="search-input-wrapper">
                <i class="fas fa-search"></i>
                <input type="text" id="${id}" placeholder="${placeholder}" value="${value}">
            </div>
        `;
    }
};

window.TemplateService = TemplateService;