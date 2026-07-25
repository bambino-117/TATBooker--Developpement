/**
 * webapp/js/managers/autoBackupManager.js
 * Gère la sauvegarde automatique périodique de l'état de la session.
 */

const AutoBackupManager = {
    intervalId: null,
    
    async start() {
        console.log("[AutoBackupManager] Démarrage du service de sauvegarde automatique.");
        
        const isEnabled = await ApiService.getSetting('session_auto_backup_enabled', 'Session', null, 'True');
        if (isEnabled !== 'True') {
            console.log("[AutoBackupManager] Sauvegarde automatique désactivée. Annulation.");
            this.stop();
            return;
        }

        const intervalMinutes = await ApiService.getSetting('session_auto_backup_interval', 'Session', null, '5');
        const intervalMs = parseInt(intervalMinutes, 10) * 60 * 1000;

        if (this.intervalId) {
            clearInterval(this.intervalId);
        }

        this.intervalId = setInterval(() => {
            this.performBackup();
        }, intervalMs);

        console.log(`[AutoBackupManager] Sauvegarde automatique configurée toutes les ${intervalMinutes} minutes.`);
    },

    stop() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
            console.log("[AutoBackupManager] Sauvegarde automatique arrêtée.");
        }
    },

    async performBackup() {
        if (!StateStore.state.currentUser) {
            console.debug("[AutoBackupManager] Pas d'utilisateur connecté, sauvegarde ignorée.");
            return;
        }

        console.debug("[AutoBackupManager] Exécution d'une sauvegarde automatique...");
        const state = SessionManager.collectCurrentState();
        
        try {
            await ApiService.call('session', 'auto_save_state', state);
            console.debug("[AutoBackupManager] Sauvegarde automatique terminée avec succès.");
        } catch (error) {
            console.error("[AutoBackupManager] Erreur lors de la sauvegarde automatique:", error);
        }
    }
};

window.AutoBackupManager = AutoBackupManager;