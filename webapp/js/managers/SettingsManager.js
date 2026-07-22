/**
 * SettingsManager - Gère les paramètres système, les préférences utilisateur et la maintenance.
 */
const SettingsManager = {
    
    /**
     * Sauvegarde un paramètre en déterminant automatiquement sa catégorie. 
     */
    async saveSettingFromUI(key, value) {
        const actualValue = typeof value === 'boolean' ? (value ? 'True' : 'False') : String(value);
        let category = 'Company';
        let userId = 0;

        // Détermination de la portée du paramètre
        const userSpecificKeys = ['ui_language', 'theme', 'discreet_mode', 'session_heartbeat_interval'];
        if (userSpecificKeys.includes(key)) {
            category = 'Employee';
            userId = StateStore.state.currentUser?.id || 0;
        }

        try {
            UiService.updateNetworkActivity(1);
            const success = await ApiService.saveSetting(key, actualValue, category, userId);
            UiService.updateNetworkActivity(-1);
            
            if (success) {
                UiService.showToast(`Paramètre "${key}" sauvegardé.`, 'success');
                // Notifier le SessionManager si l'intervalle de heartbeat a été modifié
                if (key === 'session_heartbeat_interval' && window.SessionManager) {
                    window.SessionManager.startHeartbeat(parseInt(actualValue) * 1000);
                }
                return true;
            }
            return false;
        } catch (e) {
            console.error('[SettingsManager] Erreur sauvegarde.', { key, error: e });
            UiService.updateNetworkActivity(-1);
            UiService.showToast(`Erreur technique lors de la sauvegarde.`, "error");
            return false;
        }
    },

    /**
     * Exécute la purge des données UBO de plus de 5 ans (Conformité RGPD).
     */
    async runMaintenancePurge() {
        TemplateService.showConfirm(
            "Purger les données UBO", 
            "Voulez-vous purger les données UBO obsolètes (> 5 ans) ? Cette action est irréversible.",
            async () => {
                try {
                    UiService.updateNetworkActivity(1);
                    await ApiService.purgeUboData();
                    UiService.updateNetworkActivity(-1);
                    UiService.showToast("Purge effectuée avec succès.", "success");
                } catch (e) {
                    UiService.updateNetworkActivity(-1);
                    UiService.showToast("Erreur lors de la purge.", "error");
                }
            }
        );
    },

    /**
     * Restaure les paramètres d'usine de l'application.
     */
    async factoryReset() {
        TemplateService.showConfirm(
            "Restauration d'usine",
            "⚠︎ Êtes-vous sûr ? Toutes les personnalisations de l'agence et vos préférences seront perdues.",
            async () => {
                try {
                    UiService.updateNetworkActivity(1);
                    const success = await ApiService.resetSettings();
                    UiService.updateNetworkActivity(-1);
                    if (success) {
                        location.reload();
                    }
                } catch (e) {
                    UiService.updateNetworkActivity(-1);
                    UiService.showToast("Erreur lors de la réinitialisation.", "error");
                }
            },
            "Restaurer tout"
        );
    },

    /**
     * Réinitialise une section spécifique (Général ou Entreprise).
     * @param {string} category - 'General' ou 'Company'
     */
    async resetCategory(category) {
        const label = category === 'General' ? 'Général' : 'Entreprise';
        TemplateService.showConfirm(
            "Réinitialisation de section",
            `Voulez-vous réinitialiser tous les paramètres de la section <strong>${label}</strong> aux valeurs par défaut ?`,
            async () => {
                try {
                    const success = await ApiService.call('resetCategory', category);
                    if (success) await Router.navigateTo('settings');
                } catch (error) {
                    console.error('[SettingsManager] Erreur reset.', { category, error });
                    UiService.showToast("Erreur lors de la réinitialisation.", "error");
                }
            }
        );
    }
};

window.SettingsManager = SettingsManager;