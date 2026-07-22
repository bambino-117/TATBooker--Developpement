/**
 * TATBooker Webapp - Logic principale (Architecture Lean V2.90)
 * Orchestrateur de démarrage et de routage global.
 */
const App = {
    setStatus(message, level = 'info') {
        UiService.setStatus(message, level);
    },

    showToast(message, type = 'info') {
        UiService.showToast(message, type);
    },

    updateNetworkActivity(delta) {
        UiService.updateNetworkActivity(delta);
    },

    async updateUserStatus(status) {
        this.setStatus(`Disponibilité : ${status}`, 'info');
    },

    async saveSettingFromUI(k, v) { return SettingsManager.saveSettingFromUI(k, v); },
    async runMaintenancePurge() { return SettingsManager.runMaintenancePurge(); },
    async factoryReset() { return SettingsManager.factoryReset(); }
};

// Export to global scope for Router and inline handlers
window.App = App;

    /**
 * Gestionnaire du repliement (folding) des sections de l'onglet Paramètres.
 * Persiste l'état via le bridge Python dans la catégorie 'UI_State'.
 */
const SettingsFoldingManager = {
    /**
     * Initialise les sections en appliquant l'état sauvegardé et en attachant les événements.
     */
    init: async function() {
        const sections = document.querySelectorAll('.settings-section[data-section-key]');
        if (sections.length === 0) return;

        let uiSettings = {};
        try {
            uiSettings = await ApiService.getSettingsByCategory('UI_State') || {};
        } catch (err) {
            console.error('[SETTINGS] Erreur lors de la récupération des paramètres UI_State.', err);
        }
        
        sections.forEach(section => {
            const key = section.dataset.sectionKey;
            const header = section.querySelector('.section-header');
            const isFolded = uiSettings[key] === 'True';
            
            // 1. Appliquer l'état initial stocké en base
            if (isFolded) {
                section.classList.add('collapsed');
            }

            // 2. Attacher l'événement de bascule (toggle)
            if (header) {
                header.onclick = (e) => { 
                    e.preventDefault(); 
                    this.toggleSection(section, key); 
                };
            }
        });
        console.log("[SETTINGS] Folding manager initialisé.");
    },

    /**
     * Bascule l'état visuel d'une section et enregistre le changement.
     * @param {HTMLElement} sectionElement - Le conteneur de la section.
     * @param {string} settingKey - La clé de paramètre associée.
     */
    toggleSection: async function(sectionElement, settingKey) {
        // Animation et changement de classe CSS
        console.log(`[SETTINGS] Toggle section: ${settingKey}`);
        const isNowFolded = sectionElement.classList.toggle('collapsed');
        
        try {
            // Persistance vers le backend Python (main_webapp.py -> settings_service.py)
            // Signature : ApiService.saveSetting(key, value, category)
            await ApiService.saveSetting(settingKey, isNowFolded.toString(), 'UI_State');
            
            // Feedback optionnel dans la barre de statut
            if (window.App && window.App.setStatus) {
                window.App.setStatus(`Préférence ${isNowFolded ? 'repliée' : 'dépliée'} enregistrée.`, 'info');
            }
        } catch (err) {
            console.error('[SETTINGS] Erreur de sauvegarde pour', settingKey, err);
        }
    }
};

// Exposition globale pour le Router
window.SettingsFoldingManager = SettingsFoldingManager;