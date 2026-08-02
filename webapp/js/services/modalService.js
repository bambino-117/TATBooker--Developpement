/**
 * ModalService - Centralisation de la gestion des fenêtres modales.
 * Isolé depuis app.js conformément à l'étape A.84 de la roadmap.
 */
const ModalService = {

    /**
     * Affiche une modale générique.
     * @param {object} config - Configuration de la modale.
     * @param {string} config.id - ID unique pour la modale.
     * @param {string} config.title - Titre de la modale.
     * @param {string} config.content - Contenu HTML de la modale.
     * @param {boolean} [config.isLarge=false] - Si la modale doit être plus large.
     * @param {function} [config.onDisplay] - Callback exécuté après l'affichage.
     */
    show({ id, title, content, isLarge = false, onDisplay = null }) {
        const modalClass = isLarge ? 'modal-content glass modal-lg' : 'modal-content glass';
        const modalHtml = `
            <div id="${id}" class="modal-overlay active fade-in">
                <div class="${modalClass} slide-up">
                    ${title ? `
                    <div class="modal-header">
                        <h2 class="modal-title">${title}</h2>
                        <button class="btn-close" data-action="close">&times;</button>
                    </div>` : ''}
                    <div class="modal-body">${content}</div>
                </div>
            </div>
        `;
        this._inject(modalHtml, id, onDisplay);
    },

    /**
     * Affiche une prévisualisation PDF (Itinéraires, Factures).
     * @param {string} base64Data Flux PDF encodé en base64.
     * @param {string} filePath Chemin optionnel du fichier pour ouverture externe.
     */
    showPdfPreview(base64Data, filePath = null) {
        const modalHtml = `
            <div id="modal-pdf-preview" class="modal-overlay active fade-in">
                <div class="modal-content glass modal-xl slide-up">
                    <div class="modal-header">
                        <h2><i class="fas fa-file-pdf"></i> Aperçu du document</h2>
                        <button class="btn-close" data-action="close">&times;</button>
                    </div>
                    <div class="modal-body" style="padding:0;">
                        <iframe src="data:application/pdf;base64,${base64Data}" width="100%" height="700px" frameborder="0"></iframe>
                    </div>
                    <div class="modal-footer">
                        <button class="btn-secondary" data-action="close">Fermer</button>
                        ${filePath ? `
                        <button class="btn-primary" data-action="open-external" data-path="${filePath}">
                            <i class="fas fa-external-link-alt"></i> Ouvrir dans le lecteur PDF
                        </button>` : ''}
                    </div>
                </div>
            </div>
        `;
        this._inject(modalHtml, 'modal-pdf-preview');
    },

    /**
     * Force l'actualisation des disponibilités via l'API backend.
     * @param {number} partnerId 
     */
    async refreshPartnerAvailability(partnerId) {
        const syncIcon = document.querySelector('#modal-partner-detail .icon-sync');
        if (syncIcon) syncIcon.classList.add('pulsing');

        UiService.updateNetworkActivity(1);
        try {
            const start = new Date().toISOString();
            const end = new Date();
            end.setDate(end.getDate() + 60); // Fenêtre par défaut de 60 jours
            
            const res = await ApiService.getPartnerAvailabilities(partnerId, start, end.toISOString());
            
            if (res && res.available !== undefined) {
                const msg = res.available ? "Partenaire disponible (60j)" : `Indisponible: ${res.conflicts.length} conflit(s)`;
                UiService.showToast(`[API] ${res.partner_name}: ${msg}`, res.available ? 'success' : 'warning');
            }
        } catch (e) {
            UiService.showToast("Erreur de synchronisation API", "error");
        } finally {
            if (syncIcon) syncIcon.classList.remove('pulsing');
            UiService.updateNetworkActivity(-1);
        }
    },

    close(id) {
        console.log(`[ModalService] Fermeture de la modale: ${id}`);
        const el = document.getElementById(id);
        if (el) el.remove();
    },

    _inject(html, id, onDisplayCallback) {
        const existing = document.getElementById(id);
        if (existing) existing.remove();

        const container = document.createElement('div');
        container.innerHTML = html.trim();
        const modalEl = container.querySelector('.modal-overlay') || container.firstElementChild;
        if (modalEl) {
            document.body.appendChild(modalEl);
            this._bindEvents(modalEl, id);
            if (onDisplayCallback) onDisplayCallback(modalEl);
        }
    },

    _bindEvents(container, id) {
        container.querySelectorAll('[data-action]').forEach(el => {
            el.addEventListener('click', async () => {
                const action = el.dataset.action;
                const partnerId = parseInt(el.dataset.id, 10);

                if (action === 'close') this.close(id);
                if (action === 'refresh-availability') this.refreshPartnerAvailability(partnerId);
                if (action === 'view-contract' || action === 'open-external') {
                    ApiService.call('open_file_external', el.dataset.path.replace(/\\/g, '/'));
                }
                if (action === 'copy') {
                    const valueToCopy = el.dataset.value;
                    if (valueToCopy) {
                        navigator.clipboard.writeText(valueToCopy).then(() => {
                            UiService.showToast("Copié dans le presse-papiers !", "success");
                        }).catch(err => {
                            UiService.showToast("Erreur de copie", "error");
                        });
                    }
                }
                if (action === 'favorite') {
                    // On ne ferme pas la modale, on rafraîchit juste l'étoile
                    await PartnerManager.toggleFavoritePartner(partnerId, el);
                }
                if (action === 'edit') {
                    this.close(id);
                    const partnerData = window.StateStore?.state?.allPartners.find(p => p.id === partnerId);
                    if (window.FormTab) FormTab.render(partnerId, partnerData);
                }
            });
        });

        // Fermeture au clic sur l'overlay (fond sombre)
        container.addEventListener('click', (event) => {
            if (event.target === container) this.close(id);
        });
    }
};

window.ModalService = ModalService;