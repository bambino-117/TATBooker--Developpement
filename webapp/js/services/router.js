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
                    if (window.DashboardTab && typeof window.DashboardTab.render === 'function') {
                        await DashboardTab.render(options);
                    }
                    break;
                case 'partners':
                    if (window.PartnersTab && typeof window.PartnersTab.render === 'function') {
                        await PartnersTab.render(options);
                    }
                    break;
                case 'prospects':
                    if (window.ProspectsTab && typeof window.ProspectsTab.render === 'function') {
                        await ProspectsTab.render(options);
                    }
                    break;
                case 'staff':
                    if (window.StaffTab && typeof window.StaffTab.render === 'function') {
                        await StaffTab.render(options);
                    }
                    break;
                case 'database':
                    if (window.DatabaseTab && typeof window.DatabaseTab.render === 'function') {
                        await DatabaseTab.render();
                    }
                    break;
                case 'tour':
                    if (window.TourTab && typeof window.TourTab.render === 'function') {
                        await TourTab.render(options);
                    }
                    break;
                case 'calendar':
                    if (window.CalendarTab && typeof window.CalendarTab.render === 'function') {
                        await CalendarTab.render(options);
                    } else {
                        console.warn('[Router] CalendarTab non disponible.');
                    }
                    break;
                case 'map':
                    if (window.MapTab && typeof window.MapTab.render === 'function') {
                        await MapTab.render(options);
                    }
                    break;
                case 'maintenance':
                    if (window.MaintenanceTab && typeof window.MaintenanceTab.render === 'function') {
                        await MaintenanceTab.render(options);
                    }
                    break;
                case 'settings':
                    if (window.SettingsTab && typeof window.SettingsTab.render === 'function') {
                        await SettingsTab.render(options);
                        if (window.SettingsFoldingManager) await window.SettingsFoldingManager.init();
                    } else {
                        console.warn('[Router] SettingsTab non disponible.');
                    }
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