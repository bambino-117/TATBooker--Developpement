/**
 * ProspectManager - Gestion de la logique métier des prospects
 */
const ProspectManager = {
    
    /**
     * Récupère la liste des prospects et met à jour le store.
     */
    async fetchProspects() {
        console.log("[ProspectManager] Récupération des prospects...");
        try {
            UiService.updateNetworkActivity(1);
            const prospects = await ApiService.getProspects();
            UiService.updateNetworkActivity(-1);

            const safeProspects = Array.isArray(prospects) ? prospects : [];
            if (window.StateStore) {
                StateStore.state.allProspects = safeProspects;
            }
            console.log(`[ProspectManager] ${safeProspects.length} prospects récupérés.`);
            return safeProspects;
        } catch (e) {
            UiService.updateNetworkActivity(-1);
            console.error("[ProspectManager] Erreur lors de la récupération des prospects:", e);
            UiService.showToast("Erreur lors de la récupération des prospects", "error");
            return [];
        }
    },

    /**
     * Met à jour le statut d'un prospect (Lead, Contacté, etc.).
     */
    async updateStatus(prospectId, newStatus) {
        try {
            console.log(`[ProspectManager] Mise à jour du statut du prospect ID ${prospectId} vers: ${newStatus}`);
            // Retourne [success, message] depuis le bridge Python
            const result = await ApiService.updateProspectStatus(prospectId, newStatus);
            if (result && result[0]) {
                UiService.showToast(result[1] || `Statut mis à jour : ${newStatus}`, "info");
                console.log(`[ProspectManager] Statut mis à jour avec succès pour ID ${prospectId}.`);
                return true;
            } else {
                const errorMsg = (result && result[1]) ? result[1] : "Échec de la mise à jour du statut.";
                UiService.showToast(errorMsg, "error");
                console.warn(`[ProspectManager] Échec de la mise à jour du statut pour ID ${prospectId}: ${errorMsg}`);
            }
        } catch (e) {
            console.error('[ProspectManager] Erreur technique lors de la mise à jour du statut.', { prospectId, error: e });
            UiService.showToast("Erreur lors de la mise à jour du statut", "error");
        }
        return false;
    },

    /**
     * Convertit un prospect en partenaire officiel avec confirmation.
     */
    async convertProspect(prospectId) {
        const prospect = StateStore.state.allProspects?.find(p => p.id === prospectId);
        const name = prospect ? prospect.nom : "ce prospect";

        console.log(`[ProspectManager] Demande de conversion du prospect ID ${prospectId} (${name}) en partenaire.`);
        TemplateService.showConfirm(
            "Conversion en Partenaire",
            `Voulez-vous transformer <strong>${name}</strong> en partenaire ?<br>Il sera retiré du pipeline CRM et ajouté au catalogue officiel.`,
            async () => {
                try {
                    UiService.updateNetworkActivity(1);
                    const result = await ApiService.call('convertProspect', prospectId);
                    UiService.updateNetworkActivity(-1);

                    // Traitement du retour [success, message] depuis le bridge Python (result[0] est le booléen de succès)
                    if (result && result[0]) {
                        UiService.showToast(result[1] || `Prospect "${name}" converti avec succès !`, "success");

                        // Log de l'action pour le suivi de session
                        SessionManager.logAction('prospect_convert', { id: prospectId, name: name });
                        
                        await this.fetchProspects();
                        if (window.ProspectsTab && typeof window.ProspectsTab.updateView === 'function') {
                            window.ProspectsTab.updateView();
                        }
                        return true;
                    } else { // result[0] est false ou result est null/undefined
                        const errorMsg = (result && result[1]) ? result[1] : "Échec de la conversion. Vérifiez les logs.";
                        UiService.showToast(errorMsg, "error");
                        console.warn(`[ProspectManager] Échec de la conversion du prospect ID ${prospectId}: ${errorMsg}`);
                    }
                } catch (e) {
                    UiService.updateNetworkActivity(-1);
                    UiService.showToast("Erreur technique lors de la conversion.", "error");
                }
            },
            "Convertir"
        );
    },
    
    /**
     * Initialise le processus d'ajout d'un nouveau prospect (ex: ouvre un formulaire).
     */
    async addProspect() {
        console.log("[ProspectManager] Démarrage du processus d'ajout d'un nouveau prospect.");
        
        UiService.updateNetworkActivity(1);
        const partnerTypes = await ApiService.getPartnerTypes();
        UiService.updateNetworkActivity(-1);

        const formHtml = TemplateService.prospectForm({}, partnerTypes);

        ModalService.show({
            id: 'prospect-form-modal',
            title: "Ajouter un nouveau prospect",
            body: formHtml,
            onConfirm: () => this.saveNewProspect(),
        });
        console.log("[ProspectManager] Formulaire d'ajout de prospect affiché.");
    },

    /**
     * Sauvegarde un nouveau prospect à partir des données du formulaire.
     */
    async saveNewProspect() {
        console.log("[ProspectManager] Tentative de sauvegarde d'un nouveau prospect.");
        const nom = document.getElementById('form-prospect-nom').value.trim();
        const localite = document.getElementById('form-prospect-localite').value.trim();
        const type = document.getElementById('form-prospect-type').value;
        const contact_nom = document.getElementById('form-prospect-contact-nom').value.trim();
        const email = document.getElementById('form-prospect-email').value.trim();
        const telephone = document.getElementById('form-prospect-telephone').value.trim();
        const notes = document.getElementById('form-prospect-notes').value.trim();
        const dernier_contact = document.getElementById('form-prospect-dernier-contact').value;

        if (!nom || !localite || !type) {
            UiService.showToast("Le nom, la localité et le type sont obligatoires.", "error");
            console.warn("[ProspectManager] Validation échouée: champs obligatoires manquants.");
            return;
        }

        const prospectData = {
            nom,
            localite,
            p_type: type, // Corresponds to p_type in Python's add_prospect
            contact: contact_nom,
            email,
            tel: telephone,
            notes,
            dernier_contact: dernier_contact || null // Use null if empty
        };

        try {
            UiService.updateNetworkActivity(1);
            const result = await ApiService.addProspect(prospectData);
            UiService.updateNetworkActivity(-1);

            if (result && result[0]) { // result[0] is success boolean, result[1] is message
                UiService.showToast(result[1] || `Prospect "${nom}" ajouté avec succès !`, "success");

                // Log de l'action pour le suivi de session
                SessionManager.logAction('prospect_add', { name: nom });
                console.log(`[ProspectManager] Prospect "${nom}" ajouté avec succès.`);
                
                await this.fetchProspects(); // Refresh the list
                if (window.ProspectsTab && typeof window.ProspectsTab.updateView === 'function') {
                    window.ProspectsTab.updateView(); // Re-render the tab
                } else if (window.ProspectsTab && typeof window.ProspectsTab.render === 'function') {
                    ModalService.close('prospect-form-modal');
                    window.ProspectsTab.render(); // Fallback to full render
                }
            } else {
                const errorMsg = (result && result[1]) ? result[1] : "Échec de l'ajout du prospect. Vérifiez les logs.";
                UiService.showToast(errorMsg, "error");
                console.warn(`[ProspectManager] Échec de l'ajout du prospect "${nom}": ${errorMsg}`);
            }
        } catch (e) {
            UiService.updateNetworkActivity(-1);
            UiService.showToast("Erreur technique lors de l'ajout du prospect.", "error");
            console.error("[ProspectManager] Erreur technique lors de l'ajout du prospect:", e);
        }
    }
};

window.ProspectManager = ProspectManager;