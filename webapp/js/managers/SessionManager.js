/**
 * webapp/js/managers/SessionManager.js
 * Gère la session utilisateur, y compris le mécanisme de "heartbeat" pour maintenir la connexion active.
 */
console.log("[Service] SessionManager.js: Chargement du service de gestion de session...");

const SessionManager = {
    heartbeatIntervalId: null,
    // Durée par défaut du heartbeat : 30 secondes.
    // Cette valeur peut être rendue configurable via les paramètres de l'application.
    heartbeatDuration: 30 * 1000,

    // Paramètres de gestion de l'inactivité
    lastActivity: Date.now(),
    IDLE_THRESHOLD: 5 * 60 * 1000, // 5 minutes avant de réduire la fréquence
    HEARTBEAT_IDLE_DURATION: 5 * 60 * 1000, // Ping toutes les 5 minutes si inactif

    /**
     * Initialise le SessionManager.
     */
    async init() {
        console.log("[SessionManager] Initialisation...");
        this.setupActivityListeners();

        try {
            // Récupérer la durée du heartbeat depuis les paramètres de l'application (en secondes)
            const configuredSeconds = await ApiService.getSetting('session_heartbeat_interval');
            if (configuredSeconds && !isNaN(parseInt(configuredSeconds, 10))) {
                this.heartbeatDuration = parseInt(configuredSeconds, 10) * 1000; // Convertir en millisecondes
                console.log(`[SessionManager] Durée du heartbeat configurée à ${this.heartbeatDuration / 1000} secondes.`);
            }
        } catch (e) {
            console.warn("[SessionManager] Impossible de charger l'intervalle de heartbeat, utilisation de la valeur par défaut (30s).");
        }
    },

    /**
     * Enregistre les événements utilisateur pour suivre l'activité.
     */
    setupActivityListeners() {
        const resetActivity = () => { this.lastActivity = Date.now(); };
        ['mousedown', 'keydown', 'scroll', 'touchstart', 'mousemove'].forEach(type => {
            window.addEventListener(type, resetActivity, { passive: true });
        });
    },

    /**
     * Démarre le mécanisme de heartbeat.
     * Envoie périodiquement une requête au serveur pour maintenir la session active
     * ou vérifier la connectivité.
     * @param {number} [duration] - Durée optionnelle en millisecondes pour l'intervalle du heartbeat.
     */
    startHeartbeat(duration) {
        if (this.heartbeatIntervalId) {
            console.warn("[SessionManager] Le heartbeat est déjà en cours. Arrêt de l'ancien avant de démarrer un nouveau.");
            this.stopHeartbeat();
        }

        if (duration && !isNaN(parseInt(duration, 10))) {
            this.heartbeatDuration = parseInt(duration, 10);
        }

        console.log(`[SessionManager] Démarrage du heartbeat avec un intervalle de : ${this.heartbeatDuration / 1000} secondes.`);

        const executeHeartbeat = async () => {
            const timeSinceLastActivity = Date.now() - this.lastActivity;
            const isIdle = timeSinceLastActivity > this.IDLE_THRESHOLD;
            
            // Détermination du délai pour le prochain cycle
            const nextDelay = isIdle ? this.HEARTBEAT_IDLE_DURATION : this.heartbeatDuration;

            // Déclenchement de l'animation de chargement sur l'UI
            if (window.SettingsTab && typeof window.SettingsTab.setHeartbeatLoading === 'function') {
                window.SettingsTab.setHeartbeatLoading(true);
            }

            try {
                const response = await ApiService.call('ping');
                if (response && response.status === 'success') {
                    if (window.ApiService && typeof ApiService.processOfflineQueue === 'function') {
                        ApiService.processOfflineQueue();
                    }
                    if (window.SettingsTab && typeof window.SettingsTab.updateHeartbeatStatus === 'function') {
                        window.SettingsTab.updateHeartbeatStatus(true);
                    }
                } else {
                    console.warn("[SessionManager] Le heartbeat a reçu une réponse non-succès :", response);
                    if (window.SettingsTab && typeof window.SettingsTab.updateHeartbeatStatus === 'function') {
                        window.SettingsTab.updateHeartbeatStatus(false);
                    }
                }
            } catch (error) {
                console.error("[SessionManager] Échec du heartbeat :", error);
                if (window.SettingsTab && typeof window.SettingsTab.updateHeartbeatStatus === 'function') {
                    window.SettingsTab.updateHeartbeatStatus(false);
                }
            }

            // Re-planification avec le délai dynamique (effet "backoff" si inactif)
            this.heartbeatIntervalId = setTimeout(executeHeartbeat, nextDelay);
        };

        // Premier déclenchement immédiat (pour forcer la mise à jour et vérifier la connexion)
        executeHeartbeat();
    },

    /**
     * Arrête le mécanisme de heartbeat.
     */
    stopHeartbeat() {
        if (this.heartbeatIntervalId) {
            clearTimeout(this.heartbeatIntervalId);
            this.heartbeatIntervalId = null;
            console.log("[SessionManager] Heartbeat arrêté.");
        }
    },

    /**
     * Reçoit les mises à jour de statut de connexion depuis le bridge Python.
     * @param {boolean} isOnline 
     */
    updateConnectionStatus(isOnline) {
        console.log(`[SessionManager] Statut de connexion reçu du backend: ${isOnline ? 'Online' : 'Offline'}`);
        if (window.SettingsTab && typeof window.SettingsTab.updateHeartbeatStatus === 'function') {
            window.SettingsTab.updateHeartbeatStatus(isOnline);
        }
    },
};

// Rend SessionManager accessible globalement si nécessaire, ou l'exporter si des modules sont utilisés.
window.SessionManager = SessionManager;