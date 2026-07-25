/**
 * webapp/js/components/dashboardTab.js
 * Composant autonome pour la gestion de la vue Dashboard.
 */
console.log("[Component] dashboardTab.js: Chargement du composant Dashboard...");

const DashboardTab = {
    sessionInterval: null,
    /**
     * Anime un compteur numérique de 0 jusqu'à la valeur cible.
     */
    animateValue(id, endValue, goal = 0, duration = 1200) {
        const element = document.getElementById(id);
        const progressFill = document.getElementById(`progress-${id}`);
        if (!element) return;
        
        
        console.log(`[Dashboard-Anim] Démarrage animation pour ${id} -> ${endValue}`);

        element.classList.remove('stat-value-glow');

        // Extraction intelligente du nombre et du suffixe (ex: "125,400 ZAR" -> 125400 et "ZAR")
        const numericPart = String(endValue).replace(/[^\d]/g, '');
        const suffix = String(endValue).replace(/[\d\s,]/g, '');
        const targetValue = parseInt(numericPart) || 0;

        
        if (progressFill && goal > 0) {
            progressFill.parentElement.title = `Objectif : ${goal.toLocaleString()} ${suffix.trim()}`;
        }

        const startTime = performance.now();

        const step = (now) => {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing: easeOutExpo (progression rapide puis ralentissement fluide)
            const ease = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
            const current = Math.floor(ease * targetValue);
            
            element.textContent = suffix ? `${current.toLocaleString()} ${suffix}` : current.toLocaleString();

            if (progressFill && goal > 0) {
                const ratio = Math.min((current / goal) * 100, 100);
                progressFill.style.width = `${ratio}%`;

                if (ratio < 30) {
                    const warningColor = getComputedStyle(document.documentElement).getPropertyValue('--status-warning').trim();
                    progressFill.style.background = warningColor;
                    progressFill.style.boxShadow = `0 0 10px ${warningColor}`;
                } else {
                    const primaryColor = getComputedStyle(document.documentElement).getPropertyValue('--primary').trim();
                    const successColor = getComputedStyle(document.documentElement).getPropertyValue('--status-success').trim();
                    progressFill.style.background = `linear-gradient(90deg, ${primaryColor}, ${successColor})`;
                    progressFill.style.boxShadow = `0 0 10px ${primaryColor}`;
                }
            }

            if (progress < 1) {
                requestAnimationFrame(step);
            } else {
                element.textContent = endValue;
                element.classList.add('stat-value-glow');
            }
        };

        requestAnimationFrame(step);
    },

    /**
     * Effectue le rendu de la structure du Dashboard et charge les statistiques.
     */
    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        console.log("[Dashboard] Initialisation du rendu...");

        // 1. Rendu de la structure (Shell) avec Skeleton placeholders
        viewport.innerHTML = `
            <div id="dashboard-view" class="fade-in" style="height:100%; position:relative;">
                <div id="dashboard-alerts-container"></div>
                <div class="dashboard-grid">
                <div class="stat-card glass-aero revenue">
                    <div class="stat-icon icon-revenue"></div>
                    <div class="stat-info">
                        <span class="stat-label">Chiffre d'Affaires HT</span>
                        <h3 id="stat-revenue">-- €</h3>
                        <div class="progress-container">
                            <div id="progress-stat-revenue" class="progress-fill"></div>
                        </div>
                    </div>
                </div>
                <div class="stat-card glass-aero partners">
                    <div class="stat-icon icon-partners"></div>
                    <div class="stat-info">
                        <span class="stat-label">Partenaires Actifs</span>
                        <h3 id="stat-partners">--</h3>
                        <div class="progress-container">
                            <div id="progress-stat-partners" class="progress-fill"></div>
                        </div>
                    </div>
                </div>
                <div class="stat-card glass-aero tours">
                    <div class="stat-icon icon-tours"></div>
                    <div class="stat-info">
                        <span class="stat-label">Tours en Cours</span>
                        <h3 id="stat-tours">--</h3>
                        <div class="progress-container">
                            <div id="progress-stat-tours" class="progress-fill"></div>
                        </div>
                    </div>
                </div>
                <div class="stat-card glass-aero new-partner">
                    <div class="stat-icon icon-new-user"></div>
                    <div class="stat-info">
                        <span class="stat-label">Dernier Partenaire Ajouté</span>
                        <h3 id="stat-last-partner" style="font-size: 1.4rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="Aucun">--</h3>
                        <div class="progress-container" style="opacity: 0.5;">
                            <div id="stat-last-partner-date" style="font-size: 0.8rem; color: var(--text-dim);"></div>
                        </div>
                    </div>
                </div>
                </div>
                <div class="session-widget glass-aero" style="position: absolute; bottom: 20px; left: 25px; padding: 10px 15px; display: flex; align-items: center; gap: 15px;">
                    <div style="font-size: 0.8rem; color: var(--text-dim);">
                        <span style="font-weight: 600;">Session</span>
                        <div id="session-timer" style="font-family: monospace; font-size: 1.1rem; color: var(--text-main); opacity: 0.5;">--:--:--</div>
                    </div>
                    <button id="btn-session-toggle" class="btn-secondary" data-state="off" title="Démarrer une session de travail" style="padding: 8px 12px; font-size: 0.8rem;">Démarrer la session</button>
                    <button id="btn-quit-app" class="btn-danger" title="Fermer l'application" style="padding: 8px 12px; font-size: 0.8rem; display: none;">QUITTER</button>
                </div>
            </div>
        `;

        // 2. Chargement asynchrone des données via ApiService
        try {
            console.log("[Dashboard] Récupération des statistiques API...");
            const stats = await ApiService.getDashboardStats();
            console.log("[Dashboard] Données reçues, lancement des animations.", stats);
            
            if (!stats) {
                console.warn("[Dashboard] Aucune donnée statistique reçue.");
                return;
            }

            // Rendu des alertes
            if (stats.alerts) {
                this.renderAlerts(stats.alerts);
            }

            // Rendu du dernier partenaire ajouté
            if (stats.last_added_partner) {
                const partnerNameEl = document.getElementById('stat-last-partner');
                const partnerDateEl = document.getElementById('stat-last-partner-date');
                if (partnerNameEl && partnerDateEl) {
                    partnerNameEl.textContent = stats.last_added_partner.nom;
                    partnerNameEl.title = stats.last_added_partner.nom;
                    // Formattage simple de la date
                    const date = new Date(stats.last_added_partner.created_at);
                    partnerDateEl.textContent = `Ajouté le ${date.toLocaleDateString()}`;
                }
            }

            // Objectifs mensuels (Peuvent être récupérés via ApiService.getSetting à l'avenir)
            const goals = {
                revenue: 200000,
                partners: 200,
                tours: 20
            };

            this.animateValue('stat-revenue', stats.revenue || "0 €", goals.revenue);
            this.animateValue('stat-partners', stats.partners_count || "0", goals.partners);
            this.animateValue('stat-tours', stats.active_tours || "0", goals.tours);
            console.log("[Dashboard] Rendu terminé.");
        } catch (error) {
            console.error("[DashboardTab] Erreur de chargement:", error);
            UiService.showToast("Erreur lors du chargement des statistiques", "error");
        }

        this.bindEvents();
    },

    renderAlerts(alerts) {
        const container = document.getElementById('dashboard-alerts-container');
        if (!container || !alerts || Object.keys(alerts).length === 0) {
            return;
        }

        let alertsHtml = '<div class="dashboard-alerts-grid">';

        // Alerte pour les employés sans ID
        if (alerts.users_without_id) {
            const alertData = alerts.users_without_id;
            alertsHtml += `
                <div class="dashboard-widget alert-widget glass-aero" 
                     data-action="go-to-staff" 
                     data-user-id="${alertData.user_id || ''}"
                     style="cursor: pointer; border-left: 4px solid var(--status-warning);">
                    <div class="widget-header">
                        <i class="fas fa-id-card-alt widget-icon" style="color: var(--status-warning);"></i>
                        <h3>Action Requise</h3>
                    </div>
                    <div class="widget-content" style="text-align: center;">
                        <p class="alert-count" style="font-size: 2rem; font-weight: bold; margin: 5px 0;">${alertData.count}</p>
                        <p class="alert-label" style="margin: 0;">Employé(s) sans ID</p>
                    </div>
                    <div class="widget-footer" style="text-align: center; margin-top: 10px;">
                        <span class="text-dim" style="font-size: 0.8rem;">Cliquez pour modifier</span>
                    </div>
                </div>
            `;
        }

        // Alerte pour les contrats arrivant à expiration
        if (alerts.expiring_contracts) {
            const alertData = alerts.expiring_contracts;
            alertsHtml += `
                <div class="dashboard-widget alert-widget glass-aero" 
                     data-action="go-to-partners" 
                     data-filter="expiring"
                     style="cursor: pointer; border-left: 4px solid var(--status-info);">
                    <div class="widget-header">
                        <i class="fas fa-file-signature widget-icon" style="color: var(--status-info);"></i>
                        <h3>Suivi Contrats</h3>
                    </div>
                    <div class="widget-content" style="text-align: center;">
                        <p class="alert-count" style="font-size: 2rem; font-weight: bold; margin: 5px 0;">${alertData.count}</p>
                        <p class="alert-label" style="margin: 0;">Contrat(s) à renouveler</p>
                    </div>
                    <div class="widget-footer" style="text-align: center; margin-top: 10px;">
                        <span class="text-dim" style="font-size: 0.8rem;">Cliquez pour voir la liste</span>
                    </div>
                </div>
            `;
        }


        alertsHtml += '</div>';
        container.innerHTML = alertsHtml;

        // Ajout des styles pour le conteneur d'alertes
        const style = document.createElement('style');
        style.textContent = `
            .dashboard-alerts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 20px; }
        `;
        container.appendChild(style);

        this.bindAlertEvents(container);
    },

    bindEvents() {
        const sessionBtn = document.getElementById('btn-session-toggle');
        const quitBtn = document.getElementById('btn-quit-app');

        if (sessionBtn) {
            sessionBtn.addEventListener('click', async () => {
                const state = sessionBtn.getAttribute('data-state');

                if (state === 'off') {
                    // Démarrer la session
                    console.log("[Dashboard] Début de session.");
                    if (window.SessionManager) SessionManager.startWorkSession();
                    sessionBtn.textContent = 'Terminer la session';
                    sessionBtn.setAttribute('data-state', 'on');
                    sessionBtn.title = "Sauvegarder l'état de la session et fermer";
                } else if (state === 'on') {
                    // Terminer la session
                    console.log("[Dashboard] Fin de session demandée.");
                    const currentState = {
                        activeTab: StateStore.state.activeTab,
                        actions: StateStore.state.sessionActions || []
                    };

                    // Sauvegarde de l'état des filtres
                    const partnerFilterInput = document.getElementById('partners-search-input');
                    if (partnerFilterInput) {
                        currentState.partnerFilter = partnerFilterInput.value;
                        console.log('[Dashboard] Sauvegarde du filtre partenaire:', currentState.partnerFilter);
                    }

                    const success = await ApiService.call('dashboard', 'endSession', { state: currentState });
                    if (success) {
                        UiService.showToast("Session de travail sauvegardée.", "success");
                        
                        // Réinitialisation du widget de session pour permettre une nouvelle session
                        clearInterval(this.sessionInterval);
                        this.sessionInterval = null;
                        document.getElementById('session-timer').textContent = '--:--:--';
                        sessionBtn.disabled = false; // Assurer que le bouton est réactivé
                        sessionBtn.textContent = 'Démarrer la session';
                        sessionBtn.setAttribute('data-state', 'off');
                        sessionBtn.title = "Démarrer une session de travail";
                        if (quitBtn) quitBtn.style.display = 'none';
                    } else {
                        UiService.showToast("Erreur lors de la sauvegarde de la session.", "error");
                    }
                }
            });
        }

        if (quitBtn) {
            quitBtn.addEventListener('click', () => {
                console.log("[Dashboard] Demande de fermeture de l'application.");
                ApiService.call('system', 'exit_app');
            });
        }

    },

    bindAlertEvents(container) {
        if (!container) return;

        container.addEventListener('click', (e) => {
            const actionEl = e.target.closest('[data-action]');
            if (!actionEl) return;

            const action = actionEl.dataset.action;
            if (action === 'go-to-staff') {
                const userId = actionEl.dataset.userId;
                if (userId) {
                    Router.navigateTo('staff', { userId: parseInt(userId, 10) });
                } else {
                    Router.navigateTo('staff');
                }
            } else if (action === 'go-to-partners') {
                const filter = actionEl.dataset.filter;
                // Navigue vers l'onglet partenaires en passant le filtre
                Router.navigateTo('partners', { filter: filter });
            }
        });
    },

    initSessionTrigger() {
        console.log("[Dashboard] Initialisation du déclencheur de session automatique.");
        const activityHandler = () => {
            console.log("[Dashboard] Première activité détectée, démarrage du minuteur.");
            this.startSessionTimer();
            // On retire les écouteurs pour ne pas redéclencher
            document.body.removeEventListener('click', activityHandler, { capture: true });
            document.body.removeEventListener('keydown', activityHandler, { capture: true });
        };

        // On écoute la première action sur l'ensemble du document
        document.body.addEventListener('click', activityHandler, { once: true, capture: true });
        document.body.addEventListener('keydown', activityHandler, { once: true, capture: true });
    }
};

window.DashboardTab = DashboardTab;
