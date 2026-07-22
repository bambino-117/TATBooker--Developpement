/**
 * webapp/js/components/formTab.js
 * Composant autonome pour la gestion du formulaire de partenaire.
 */
console.log("[Component] formTab.js: Chargement du composant Formulaire...");

const FormTab = {
    async render(partnerId = null, partnerData = null) {
        console.log(`[FormTab] Initialisation du rendu (${partnerId ? 'Édition #' + partnerId : 'Nouveau'})`);
        this.currentPartnerData = partnerData;
        this.tempContractPath = partnerData ? partnerData.contract_scan_path : null;
        this.tempImageUrl = partnerData ? partnerData.image_url : null;
        
        const viewport = document.getElementById('app-viewport');
        console.log("[FormTab] Récupération des types de partenaires via API...");
        const types = await ApiService.getPartnerTypes();
        const userRole = StateStore.state.currentUser?.role;
        const canManageGed = ['Admin', 'Company'].includes(userRole);

        viewport.innerHTML = `
            <div class="form-view fade-in">
                <div class="view-header" style="margin-bottom: 25px; display: flex; align-items: center; gap: 15px;">
                    <button class="btn-secondary" data-action="back">←</button>
                    <h2 style="margin:0;">${partnerId ? 'Modifier le Partenaire' : 'Nouveau Partenaire'}</h2>
                </div>
                <div class="form-layout">
                    <div class="form-col-left">
                        <div class="image-upload-container glass-aero">
                            <img id="partner-image-preview" src="${this.tempImageUrl || 'assets/images/placeholder-image.png'}" alt="Aperçu">
                            <button class="btn-secondary btn-upload" data-action="upload-image">
                                <i class="fas fa-camera"></i> Changer l'image
                            </button>
                        </div>
                        <div class="form-group glass-aero" style="padding: 15px;">
                            ${this._createClearableHTML('form-p-image-url', "URL de l'image", "https://...", this.tempImageUrl)}
                        </div>
                    </div>
                    <div class="form-col-right">
                        <div class="form-section glass-aero">
                            <h4 class="form-section-title">Identité</h4>
                            <div class="form-grid">
                                <div class="form-group span-2">${this._createClearableHTML('form-p-nom', "Nom", "Ex: Rhino Lodge", partnerData?.nom)}</div>
                                <div class="form-group">
                                    <label>Type</label>
                                    <div style="display:flex; gap:10px;">
                                        <select id="form-p-type" class="glass-aero" style="flex:1; padding: 10px;">
                                            ${types.map(t => `<option value="${t}" ${partnerData?.type === t ? 'selected' : ''}>${t}</option>`).join('')}
                                        </select>
                                        <button class="btn-secondary" data-action="manage-types" title="Gérer les types">🛠︎</button>
                                    </div>
                                </div>
                                <div class="form-group">${this._createClearableHTML('form-p-localite', "Localité", "Ex: Kruger", partnerData?.localite)}</div>
                            </div>
                        </div>

                        <div class="form-section glass-aero">
                            <h4 class="form-section-title">Contact</h4>
                            <div class="form-grid">
                                <div class="form-group">${this._createClearableHTML('form-p-contact-personne', "Personne de contact", "Prénom Nom", partnerData?.contact_personne)}</div>
                                <div class="form-group">${this._createClearableHTML('form-p-contact-email', "Email", "contact@rhinolodge.com", partnerData?.contact_email)}</div>
                                <div class="form-group span-2">${this._createClearableHTML('form-p-contact-tel', "Téléphone", "+27 12 345 6789", partnerData?.contact_tel)}</div>
                            </div>
                        </div>

                        <div class="form-section glass-aero">
                            <h4 class="form-section-title">Administratif & Intégrations</h4>
                            <div class="form-grid">
                                <div class="form-group">${this._createClearableHTML('form-p-manager-name', "Nom du gérant", "Prénom Nom", partnerData?.manager_name)}</div>
                                <div class="form-group">${this._createClearableHTML('form-p-tva-number', "N° TVA", "ZA123456789", partnerData?.tva_number)}</div>
                                <div class="form-group">${this._createClearableHTML('form-p-iban', "IBAN", "XX00 0000 0000 0000 0000 000", partnerData?.iban)}</div>
                                <div class="form-group">${this._createClearableHTML('form-p-swift', "SWIFT/BIC", "BANKZAJJ", partnerData?.swift)}</div>
                                <div class="form-group span-2">
                                    <label for="form-p-calendar-api">API Calendrier</label>
                                    <select id="form-p-calendar-api" class="glass-aero">
                                        <option value="none" ${!partnerData?.calendar_api_service || partnerData?.calendar_api_service === 'none' ? 'selected' : ''}>Aucune</option>
                                        <option value="google" ${partnerData?.calendar_api_service === 'google' ? 'selected' : ''}>Google Calendar</option>
                                        <option value="outlook" ${partnerData?.calendar_api_service === 'outlook' ? 'selected' : ''}>Outlook Calendar</option>
                                        <option value="other" ${partnerData?.calendar_api_service === 'other' ? 'selected' : ''}>Autre (ICS)</option>
                                    </select>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="form-full-width-sections">
                    ${canManageGed ? `
                    <div class="ubo-section glass-aero" style="margin-top: 25px; padding: 20px; border-left: 4px solid var(--status-info);">
                        <h4 style="margin-top:0; color:var(--status-info);">👤 Conformité UBO (Bénéficiaire Effectif)</h4>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                            <div class="form-group">${this._createClearableHTML('form-p-ubo-nom', "Nom complet", "Identité physique", partnerData ? partnerData.ubo_nom : '')}</div>
                            <div class="date-input-row"><label>Date de naissance</label><input type="date" id="form-p-ubo-dob" value="${partnerData ? partnerData.ubo_dob : ''}"></div>
                            <div class="date-input-row" style="grid-column: span 2;">${this._createClearableHTML('form-p-ubo-adresse', "Adresse personnelle", "Domicile de l'UBO", partnerData ? partnerData.ubo_adresse : '')}</div>
                        </div>
                        <div style="margin-top: 15px; font-size: 0.85rem; color: var(--text-dim);">
                            <label style="display: flex; align-items: flex-start; gap: 10px; cursor: pointer;">
                                <input type="checkbox" id="form-p-ubo-consent" ${partnerData?.ubo_consent ? 'checked' : ''}>
                                <span>Je certifie avoir recueilli le consentement de la personne physique susnommée pour le traitement de ses données personnelles conformément au RGPD (Archivage 5 ans).</span>
                            </label>
                        </div>
                    </div>
                    ` : ''}

                    ${canManageGed ? `
                    <div id="ged-drop-zone" class="ged-section glass-aero" 
                         style="margin-top: 25px; padding: 20px; border-left: 4px solid var(--primary);">
                        <h4 style="margin-top:0; color:var(--primary);">📂 GED : Documents & Conformité</h4>
                        <div style="display: flex; align-items: center; gap: 15px;">
                            <label style="display: flex; align-items: center; gap: 10px; cursor: pointer;">
                                <input type="checkbox" id="form-p-has-contract" ${this.tempContractPath ? 'checked' : ''} data-action="toggle-contract">
                                <span>Contrat signé & archivé</span>
                            </label>
                            <div id="ged-upload-zone" style="display: ${this.tempContractPath ? 'flex' : 'none'}; align-items: center; gap: 10px;">
                                <button class="btn-secondary" data-action="upload-contract">📁 Importer Scan</button>
                                <span id="ged-status" style="font-size: 0.8rem; color: var(--text-dim);">${this.tempContractPath ? '✅ Document présent' : 'Aucun fichier'}</span>
                            </div>
                        </div>
                    </div>` : ''}

                    <div style="margin-top: 30px; text-align: right;">
                        <button class="btn-secondary" style="margin-right: 10px;" data-action="back">Annuler</button>
                        <button class="btn-primary" data-action="save">Enregistrer</button>
                    </div>
                </div>
            </div>
            <style>
                .form-layout { display: grid; grid-template-columns: 250px 1fr; gap: 25px; max-width: 1100px; margin: 0 auto; }
                .form-col-left { display: flex; flex-direction: column; gap: 20px; }
                .form-col-right { display: flex; flex-direction: column; gap: 20px; }
                .form-full-width-sections { max-width: 1100px; margin: 0 auto; }
                .image-upload-container { padding: 15px; text-align: center; }
                #partner-image-preview { width: 100%; height: 200px; object-fit: cover; border-radius: 8px; margin-bottom: 15px; background-color: var(--bg-medium); }
                .btn-upload { width: 100%; }
                .form-section { padding: 20px; }
                .form-section-title { margin-top: 0; margin-bottom: 15px; color: var(--primary); }
                .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }
                .form-group.span-2 { grid-column: span 2; }
                .form-group, .date-input-row { display: flex; flex-direction: column; gap: 5px; }
                .form-group label, .date-input-row label { font-size: 0.85rem; color: var(--text-dim); }
                .form-group input, .form-group select, .date-input-row input, .date-input-row select, #form-p-calendar-api { width: 100%; }
                /* Styles pour la validation en temps réel */
                .form-group input.is-valid { border-color: var(--status-success); }
                .form-group input.is-invalid { border-color: var(--status-error); }
            </style>
            `;
        // Bind clearable inputs after HTML is rendered
        this._bindInput('form-p-nom');
        this._bindInput('form-p-image-url');
        this._bindInput('form-p-localite');
        this._bindInput('form-p-contact-personne');
        this._bindInput('form-p-contact-email');
        this._bindInput('form-p-contact-tel');
        this._bindInput('form-p-manager-name');
        this._bindInput('form-p-tva-number');
        this._bindInput('form-p-iban');
        this._bindInput('form-p-swift');
        this._bindInput('form-p-ubo-nom');
        this._bindInput('form-p-ubo-adresse');
        this.bindEvents(viewport);
        console.log("[FormTab] Rendu terminé.");
    },

    bindEvents(container) {
        // 1. Délégation des clics
        container.addEventListener('click', (e) => {
            const actionEl = e.target.closest('[data-action]');
            if (!actionEl) return;

            const action = actionEl.dataset.action;
            if (action === 'back') Router.navigateTo('partners');
            if (action === 'manage-types') this.manageTypes();
            if (action === 'upload-contract') this.handleContractUpload();
            if (action === 'upload-image') this.handleImageUpload();
            if (action === 'save') this.save();
        });

        // 3. Mise à jour de l'aperçu de l'image depuis le champ URL
        const imageUrlInput = container.querySelector('#form-p-image-url');
        if (imageUrlInput) {
            imageUrlInput.addEventListener('input', (e) => {
                const newUrl = e.target.value;
                this.tempImageUrl = newUrl;
                document.getElementById('partner-image-preview').src = newUrl || 'assets/images/placeholder-image.png';
            });
        }

        // Validation en temps réel de l'IBAN
        const ibanInput = container.querySelector('#form-p-iban');
        if (ibanInput) {
            ibanInput.addEventListener('input', (e) => {
                const isValid = this._validateIBAN(e.target.value);
                e.target.classList.remove('is-valid', 'is-invalid');
                if (e.target.value.length > 0) {
                    if (isValid) {
                        e.target.classList.add('is-valid');
                    } else {
                        e.target.classList.add('is-invalid');
                    }
                }
            });
        }

        // 2. Événements de changement
        const toggleContract = container.querySelector('[data-action="toggle-contract"]');
        if (toggleContract) {
            toggleContract.addEventListener('change', () => this.toggleContractZone());
        }

        // 3. Gestion Drag & Drop GED
        const dropZone = container.querySelector('#ged-drop-zone');
        if (dropZone) {
            dropZone.addEventListener('dragover', (e) => this.handleDragOver(e));
            dropZone.addEventListener('dragleave', (e) => this.handleDragLeave(e));
            dropZone.addEventListener('drop', (e) => this.handleDrop(e));
        }
    },

    toggleContractZone() {
        const isChecked = document.getElementById('form-p-has-contract').checked;
        document.getElementById('ged-upload-zone').style.display = isChecked ? 'flex' : 'none';
    },

    handleDragOver(e) {
        e.preventDefault();
        e.stopPropagation();
        document.getElementById('ged-drop-zone')?.classList.add('drag-over');
    },

    handleDragLeave(e) {
        e.preventDefault();
        e.stopPropagation();
        document.getElementById('ged-drop-zone')?.classList.remove('drag-over');
    },

    async handleDrop(e) {
        console.log("[FormTab-GED] Fichier détecté via Drag & Drop.");
        this.handleDragLeave(e);
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            const validTypes = ['application/pdf', 'image/jpeg', 'image/png'];
            
            if (!validTypes.includes(file.type)) {
                console.warn(`[FormTab-GED] Type de fichier non supporté : ${file.type}`);
                UiService.showToast("Format non supporté (PDF, JPG, PNG uniquement)", "warning");
                return;
            }

            const reader = new FileReader();
            reader.onload = async (event) => {
                const base64Data = event.target.result.split(',')[1];
                try {
                    console.log(`[FormTab-GED] Upload du scan: ${file.name}`);
                    const result = await ApiService.uploadContractFile(this.currentPartnerData?.id, file.name, base64Data);
                    if (result && result.success) {
                        this.tempContractPath = result.path;
                        document.getElementById('ged-status').textContent = "✅ " + file.name;
                        document.getElementById('form-p-has-contract').checked = true;
                        FormTab.toggleContractZone();
                        UiService.showToast("Document importé avec succès", "success");
                    }
                } catch (err) {
                    console.error("[FormTab-GED] Erreur lors de l'upload:", err);
                    UiService.showToast("Erreur lors du dépôt du fichier", "error");
                }
            };
            reader.readAsDataURL(file);
        }
    },

    async handleContractUpload() {
        try {
            console.log("[FormTab-GED] Ouverture du sélecteur de fichier système...");
            const result = await ApiService.importContractFile(this.currentPartnerData?.id);
            if (result && result.success) {
                this.tempContractPath = result.path;
                document.getElementById('ged-status').textContent = "✅ " + result.filename;
                UiService.showToast("Document prêt pour archivage", "success");
            }
        } catch (e) {
            UiService.showToast("Erreur lors de la sélection du fichier", "error");
        }
    },

    async handleImageUpload() {
        try {
            console.log("[FormTab-Image] Ouverture du sélecteur de fichier image...");
            const result = await ApiService.importImageFile(this.currentPartnerData?.id);
            if (result && result.success) {
                this.tempImageUrl = result.path; // Le backend retourne un chemin web accessible
                document.getElementById('partner-image-preview').src = this.tempImageUrl;
                UiService.showToast("Image prête pour sauvegarde", "success");
            }
        } catch (e) {
            console.error("[FormTab-Image] Erreur lors de la sélection de l'image:", e);
            UiService.showToast("Erreur lors de la sélection de l'image", "error");
        }
    },

    _createClearableHTML(id, label, placeholder, value) {
        return `<label for="${id}">${label}</label><div class="clearable-input-container">
            <input type="text" id="${id}" class="clearable-input" placeholder="${placeholder}" value="${value}">
            <button type="button" class="clear-button" data-target-id="${id}">×</button></div>`;
    },
    _bindInput(id) {
        const input = document.getElementById(id); const btn = document.querySelector(`.clear-button[data-target-id="${id}"]`);
        if (!input || !btn) return;
        const toggle = () => input.value.length > 0 ? btn.classList.add('visible') : btn.classList.remove('visible');
        input.addEventListener('input', toggle); btn.addEventListener('click', () => { input.value = ''; toggle(); });
        toggle();
    },

    /**
     * Valide un IBAN en utilisant l'algorithme modulo 97.
     * @param {string} iban - L'IBAN à valider.
     * @returns {boolean} - True si l'IBAN est valide, sinon false.
     */
    _validateIBAN(iban) {
        // Nettoyer l'IBAN et le mettre en majuscules
        const ibanClean = iban.replace(/[\s\-]/g, '').toUpperCase();

        // Vérifier le format de base (2 lettres, 2 chiffres, puis alphanumérique)
        if (!/^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$/.test(ibanClean)) {
            return false;
        }

        // Déplacer les 4 premiers caractères à la fin
        const rearranged = ibanClean.substring(4) + ibanClean.substring(0, 4);

        // Remplacer les lettres par des chiffres (A=10, B=11, ...)
        const numeric = Array.from(rearranged).map(char => {
            const code = char.charCodeAt(0);
            return (code >= 65 && code <= 90) ? (code - 55).toString() : char;
        }).join('');

        // Effectuer le calcul modulo 97 avec BigInt pour les grands nombres
        try {
            return BigInt(numeric) % 97n === 1n;
        } catch (e) {
            return false; // En cas d'erreur de conversion (très peu probable)
        }
    },

    async manageTypes() {
        await PartnerManager.managePartnerTypes();
    },
    async save() {
        const nom = document.getElementById('form-p-nom').value.trim(); const type = document.getElementById('form-p-type').value;
        const localite = document.getElementById('form-p-localite').value.trim();
        if (!nom || !localite) { UiService.showToast("Champs obligatoires manquants", "warning"); return; }
        
        console.log("[FormTab-Save] Préparation des données pour sauvegarde...");
        const uboNom = document.getElementById('form-p-ubo-nom')?.value.trim();
        const uboConsent = document.getElementById('form-p-ubo-consent')?.checked;

        if (uboNom && !uboConsent) {
            console.warn("[FormTab-Save] Validation échouée : Consentement UBO manquant.");
            UiService.showToast("Le consentement RGPD est obligatoire pour les données UBO", "error");
            return;
        }

        const data = { 
            nom, type, localite, 
            image_url: document.getElementById('form-p-image-url').value.trim(),
            contact_personne: document.getElementById('form-p-contact-personne').value.trim(),
            contact_email: document.getElementById('form-p-contact-email').value.trim(),
            contact_tel: document.getElementById('form-p-contact-tel').value.trim(),
            manager_name: document.getElementById('form-p-manager-name').value.trim(),
            tva_number: document.getElementById('form-p-tva-number').value.trim(),
            iban: document.getElementById('form-p-iban').value.trim(),
            swift: document.getElementById('form-p-swift').value.trim(),
            calendar_api_service: document.getElementById('form-p-calendar-api').value,
            contract_scan_path: this.tempContractPath,
            ubo_nom: uboNom,
            ubo_dob: document.getElementById('form-p-ubo-dob')?.value,
            ubo_adresse: document.getElementById('form-p-ubo-adresse')?.value,
            ubo_consent: uboConsent
        };

        console.log("[FormTab-Save] Envoi des données à l'API :", data);

        try {
            const success = await PartnerManager.savePartner(data);
            if (success) {
                UiService.showToast("Partenaire enregistré avec succès !", "success");
                Router.navigateTo('partners');
            }
        } catch (e) { console.error("[FormTab-Save] Erreur:", e); }
    }
};

window.FormTab = FormTab;