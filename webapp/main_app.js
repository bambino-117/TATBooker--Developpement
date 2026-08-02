const MainApp = {
    async init() {
        console.log('[MainApp] Démarrage de l’application principale.');
        try {
            // Sécurité : Attendre que le bridge API soit prêt avant de vérifier l'utilisateur
            if (window.ApiService && typeof window.ApiService.init === 'function') {
                await window.ApiService.init();
            }

            await ThemeManager.init();
            await SessionManager.init();
            if (window.SessionWidget && typeof window.SessionWidget.render === 'function') {
                window.SessionWidget.render('session-widget-container');
            } else {
                console.warn('[MainApp] SessionWidget non chargé ou non initialisé.');
            }

            // Utilisation de l'ApiService plutôt que pywebview direct pour plus de robustesse 
            if (window.ApiService) {
                const user = await ApiService.getCurrentUser();
                console.log('[MainApp] Utilisateur courant récupéré:', user);
                if (user) {
                    this.showApp(user);
                }
            } else {
                console.log('[MainApp] Mode navigateur détecté, affichage de l’application invitée');
                this.showApp({ username: 'Invité', role: 'Employee', permissions: [] });
            }
        } catch (error) {
            console.error('[MainApp] Erreur d’initialisation :', error);
        }
    },

    /**
     * Lie les clics sur les onglets au Router
     */
    bindEvents() {
        console.log('[MainApp] Liaison des événements de navigation.');
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', () => {
                const tabId = item.getAttribute('data-tab');
                if (window.Router) {
                    window.Router.navigateTo(tabId);
                }
            });
        });
    },

    showApp(user = {}) {
        console.log('[MainApp] showApp() appelé avec:', user);

        // Feedback technique : confirmation du chargement des données (Obj 55)
        if (window.UiService) {
            UiService.setStatus("DB: rôle utilisateur vérifié et chargé.", "success");
        }

        const normalizedUser = {
            id: user.id ?? null,
            username: user.username || 'Utilisateur',
            role: user.role || 'Employee',
            permissions: Array.isArray(user.permissions) ? user.permissions : []
        };

        if (window.StateStore) {
            window.StateStore.state.currentUser = normalizedUser;
            window.StateStore.state.activeTab = 'dashboard';
            console.log('[MainApp] StateStore mis à jour avec l’utilisateur courant:', normalizedUser);
        }

        this.applyPermissions(); // Appel corrigé : la fonction est sur MainApp, pas UiService

        const appContainer = document.querySelector('.app-container');
        if (appContainer) {
            appContainer.classList.remove('init-hidden');
            console.log('[MainApp] Conteneur principal révélé (.init-hidden retiré)');
        }

        const userDisplay = document.getElementById('user-display');
        if (userDisplay) {
            userDisplay.textContent = normalizedUser.username;
        }

        if (window.pywebview?.api?.show_main_window) {
            try {
                const result = window.pywebview.api.show_main_window();
                console.log('[MainApp] show_main_window() retourné:', result);
            } catch (error) {
                console.error('[MainApp] Erreur lors de l’appel show_main_window():', error);
            }
        }

        this.bindEvents();
        console.log('[MainApp] Routage vers le Dashboard...');

        if (window.Router && typeof window.Router.navigateTo === 'function') {
            window.Router.navigateTo('dashboard');
        }
    },

    /**
     * Affiche ou masque les éléments de l'interface en fonction des permissions de l'utilisateur.
     */
    applyPermissions() {
        const user = StateStore.state.currentUser;
        if (!user) return;

        // Gérer la visibilité de l'onglet "Base de Données"
        const dbNavItem = document.querySelector('.nav-item[data-tab="database"]');
        if (dbNavItem) {
            dbNavItem.style.display = user.permissions.includes('access_database_tab') ? 'flex' : 'none';
        }
    }
};

window.MainApp = MainApp;

window.onLoginSuccess = (user) => {
    console.log('[MainApp] onLoginSuccess() appelé par Python avec les données de session:', user);

    // AFFICHER LE BANDEAU SI NÉCESSAIRE
    if (user.is_safe_mode) {
        UiService.showSafeModeBanner();
    }

    const previousState = user.previous_state;

    if (previousState) {
        console.log(`[App] Restauration de la session précédente.`, previousState);

        // Stocker les états de filtre restaurés pour que les onglets puissent les utiliser
        if (previousState.partnerFilter) {
            StateStore.state.restoredPartnerFilter = previousState.partnerFilter;
        }
        
        // Affiche l'application principale
        MainApp.showApp(user); // showApp s'occupe maintenant d'appeler applyPermissions
        
        // Puis navigue vers l'onglet sauvegardé et démarre le minuteur
        setTimeout(() => { // Léger délai pour s'assurer que l'UI est prête
            if (previousState.activeTab) {
                UiService.showToast(`Reprise de la session sur l'onglet ${previousState.activeTab}.`, "info");
                Router.navigateTo(previousState.activeTab);
            }
            DashboardTab.startSessionTimer();
            if (window.SessionManager) {
                SessionManager.startSessionTimer();
            }
        }, 100);

    } else {
        // Comportement par défaut : nouvelle session, affichage normal
        MainApp.showApp(user);
    }
};
