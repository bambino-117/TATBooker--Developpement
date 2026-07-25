/**
 * webapp/js/services/router.js
 * Gère la navigation entre les onglets et le routage interne.
 */
console.log("[Service] router.js: Initialisation du moteur de navigation...");

const Router = {
    /**
     * Navigue vers un onglet spécifique et déclenche le rendu associé.
     * @param {string} tabId - L'identifiant technique de l'onglet (ex: 'dashboard').
     * @param {object} [options={}] - Un objet d'options à passer au composant de l'onglet.
     */
    async navigateTo(tabId, options = {}) {
        console.log(`[Router] Navigation demandée vers: ${tabId}`);
        
        // Mise à jour de l'état global
        StateStore.state.activeTab = tabId;
        
        // Mise à jour visuelle de la barre de navigation
        document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
        document.querySelector(`.nav-item[data-tab="${tabId}"]`)?.classList.add('active');
        
        const tabElement = document.querySelector(`.nav-item[data-tab="${tabId}"]`);
        if (tabElement) {
            console.log(`[Router] Navigation vers: ${tabElement.textContent} (${tabId})`);
        }
        
        // Nettoyage du viewport avant injection du nouveau contenu
        const viewport = document.getElementById('app-viewport');
        if (viewport) {
            viewport.innerHTML = '';
        }

        // Routage vers les fonctions de rendu (temporairement délégué à App)
        // Note: À l'étape A.83, ces appels seront remplacés par des composants autonomes.
        try {
            console.log(`[Router] Exécution du rendu pour : ${tabId}`);
            switch(tabId) {
                case 'dashboard':
                    await DashboardTab.render(options);
                    break;
                case 'partners':
                    await PartnersTab.render(options);
                    break;
                case 'prospects':
                    await ProspectsTab.render(options);
                    break;
                case 'staff':
                    await StaffTab.render(options);
                    break;
                case 'database':
                    await DatabaseTab.render();
                    break;
                case 'tour':
                    await TourTab.render(options);
                    break;
                case 'map':
                    await MapTab.render(options);
                    break;
                case 'maintenance':
                    await MaintenanceTab.render(options);
                    break;
                case 'settings':
                    await SettingsTab.render(options);
                    // Initialisation du gestionnaire de repliement (folding) des sections
                    if (window.SettingsFoldingManager) await window.SettingsFoldingManager.init(); // Utilisation de window.SettingsFoldingManager
                    break;
                default:
                    console.error(`[Router] Onglet inconnu: ${tabId}`);
            }
        } catch (error) {
            console.error('[Router] Erreur lors du rendu de l\'onglet.', { tabId, error });
            UiService.showToast("Erreur d'affichage de la page", "error");
        }
    }
};

// Exposition globale
window.Router = Router;

console.log("[Service] Router prêt.");