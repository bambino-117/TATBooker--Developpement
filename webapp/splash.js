/**
 * SPLASHSCREEN COMPONENT - CRITICAL STRUCTURE
 * AI_LOCK: Ne pas modifier la structure du DOM (ProgressBar, Logs, inputs).
 * Ce composant doit rester persistant car il gère le responsive au démarrage.
 */
const Splash = {
    progressTarget: 100,
    currentProgress: 0,
    progressStep: 0.6,
    backendReady: false,
    progressTimer: null,

    log(msg) {
        console.log(`[Splash] ${msg}`);
        const logs = document.querySelector('.Logs');
        if (!logs) return;
        logs.textContent = msg;
    },

    bindLogin() {
        const button = document.getElementById('login-btn');
        const userInput = document.getElementById('login-user');
        const passInput = document.getElementById('login-pass');
        const errorEl = document.getElementById('login-error');
        const keyboardTrigger = document.getElementById('keyboard-trigger');

        if (!button || !userInput || !passInput || !errorEl) {
            console.warn('[Splash] Bouton ou champs de login introuvables sur le splash.');
            return;
        }

        // Mise à jour du placeholder pour refléter la nouvelle fonctionnalité
        if (userInput) {
            userInput.placeholder = "Login ou ID Employé";
        }

        // Bouton clavier virtuel natif 
        if (keyboardTrigger) {
            keyboardTrigger.onclick = () => {
                passInput.focus();
                this.openNativeKeyboard();
            };
        }

        const clearError = () => {
            errorEl.textContent = '';
            errorEl.style.display = 'none';
        };

        const showError = (message) => {
            errorEl.textContent = message;
            errorEl.style.display = 'block';
        };

        const handleLogin = async () => {
            const identifier = userInput.value.trim();
            const password = passInput.value;

            clearError();

            if (!identifier || !password) {
                showError('Veuillez saisir votre identifiant (login ou ID Employé) et votre mot de passe.');
                return;
            }

            const api = window.pywebview?.api;
            console.log('[Splash] api disponible:', !!api, '| méthodes:', api ? Object.keys(api) : 'N/A');

            if (!api) {
                console.error('[Splash] Bridge pywebview indisponible pour la connexion.');
                showError('Connexion indisponible. Veuillez relancer l\'application.');
                return;
            }

            try {
                this.log('Connexion en cours...');
                let response;
                // Essai via méthode directe login(), sinon via execute()
                try {
                    response = await api.login(identifier, password);
                } catch (e) {
                    console.warn('[Splash] api.login() échoué, tentative via execute():', e);
                    response = await api.execute('auth', 'login', { username: identifier, password });
                }
                console.log('[Splash] Réponse login:', response);

                // Le login est réussi si response contient un user_id valide.
                const isSuccess = response && response.user_id;

                if (isSuccess) {
                    this.log('Connexion réussie. Ouverture de la fenêtre principale...');
                    
                    // Gestion de la persistance du nom d'utilisateur (V2.94)
                    if (window.AuthManager && typeof window.AuthManager.isRememberMeActive === 'function') {
                        if (window.AuthManager.isRememberMeActive()) {
                            localStorage.setItem('tat_last_user', identifier);
                        } else {
                            localStorage.removeItem('tat_last_user');
                        }
                    }
                } else {
                    showError('Nom d’utilisateur ou mot de passe incorrect.');
                    this.log('Connexion refusée.');
                }
            } catch (error) {
                console.error('[Splash] Erreur lors de la connexion:', error);
                showError('Une erreur est survenue lors de la connexion. Veuillez réessayer.');
            }
        };

        button.onclick = () => {
            console.log('[Splash] Clic sur le bouton Login détecté.');
            handleLogin();
        };

        passInput.onkeypress = (event) => {
            if (event.key === 'Enter') {
                handleLogin();
            }
        };
    },

    openNativeKeyboard() {
        // Appel au backend Python pour ouvrir le clavier natif selon l'OS
        if (window.pywebview?.api?.open_native_keyboard) {
            window.pywebview.api.open_native_keyboard().catch(err => {
                console.warn('[Splash] Impossible d\'ouvrir le clavier natif:', err);
            });
        } else {
            console.warn('[Splash] Méthode open_native_keyboard non disponible.');
        }
    },

    init() {
        window.Splash = Splash;
        this.progressBar = document.getElementById('splash-progress');
        this.log('Initialisation du splash...');

        // Restauration de l'état "Remember Me" et de l'expiration (V2.94)
        if (window.AuthManager && typeof window.AuthManager.init === 'function') {
            window.AuthManager.init();
        }

        this.bindLogin();

        if (window.AuthManager?.bindEvents) {
            window.AuthManager.bindEvents();
        }

        if (window.pywebview?.api?.get_loaded_modules) {
            window.pywebview.api.get_loaded_modules().then(mods => {
                mods.forEach(m => this.log('Chargement : ' + m));
            }).catch(err => {
                this.log('Erreur lors de la récupération des modules : ' + err);
            });
        }

        this.startProgressAnimation();
        this.updateVersion();
        this.checkBackendReady();
    },

    updateVersion() {
        const versionEl = document.getElementById('splash-version');
        if (!versionEl) return;
        if (window.pywebview?.api?.getSetting) {
            window.pywebview.api.getSetting('version', 'Company').then((version) => {
                versionEl.textContent = version ? `v${version}` : 'v2.99';
            }).catch(() => { versionEl.textContent = 'v2.99'; });
        } else {
            versionEl.textContent = 'v2.99';
        }
    },

    startProgressAnimation() {
        const step = () => {
            const limit = this.backendReady ? this.progressTarget : 96;
            if (this.currentProgress < limit) {
                this.currentProgress = Math.min(this.currentProgress + this.progressStep, limit);
                this.progressBar.style.width = `${this.currentProgress}%`;
            }

            if (this.currentProgress < this.progressTarget) {
                requestAnimationFrame(step);
            }
        };

        requestAnimationFrame(step);
    },

    async checkBackendReady() {
        if (!window.pywebview?.api) {
            this.onBackendReady();
            return;
        }

        try {
            const ready = await window.pywebview.api.is_backend_ready();
            if (ready) {
                this.onBackendReady();
            } else {
                setTimeout(() => this.checkBackendReady(), 300);
            }
        } catch (error) {
            console.warn('[Splash] Impossible de vérifier l’état backend:', error);
            setTimeout(() => this.checkBackendReady(), 600);
        }
    },

    onBackendReady() {
        this.backendReady = true;
        if (this.progressBar) {
            this.progressBar.style.width = '100%';
        }
    }
};

window.addEventListener('pywebviewready', () => {
    Splash.init();
});

window.addEventListener('DOMContentLoaded', () => {
    if (!window.pywebview) {
        Splash.init();
    }
});
