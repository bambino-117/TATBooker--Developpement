/**
 * dashboardTab.js
 * Gère l'affichage et les interactions du tableau de bord principal.
 */
const DashboardTab = {
    async render(container = null) {
        const targetContainer = container || document.getElementById('app-viewport');
        if (!targetContainer) return;

        targetContainer.innerHTML = `
            <div class="content-header fade-in">
                <div class="header-main">
                    <h1>Tableau de Bord</h1>
                    <p class="text-dim">Vue d'ensemble de l'activité</p>
                </div>
            </div>
            <div id="dashboard-content" class="fade-in" style="padding: 20px;">
                <p class="pulsing">Chargement des statistiques...</p>
            </div>
            <div id="session-widget-container" class="glass-aero" style="position: fixed; bottom: 20px; left: 20px; padding: 15px; z-index: 100;">
                <!-- Le widget de session sera injecté ici -->
            </div>
        `;

        this.loadStats();
        SessionWidget.render('session-widget-container'); // Appel du widget
    },

    async loadStats() {
        const dashboardContent = document.getElementById('dashboard-content');
        const response = await ApiService.call('dashboard', 'get_stats');

        if (response && response.total_revenue !== undefined) {
            dashboardContent.innerHTML = `
                <div class="dashboard-grid">
                    <div class="stat-card revenue">
                        <div class="stat-icon icon-revenue"></div>
                        <div class="stat-info">
                            <span class="stat-label">Chiffre d'affaires</span>
                            <h3>${response.total_revenue.toFixed(2)} €</h3>
                        </div>
                    </div>
                    <div class="stat-card partners">
                        <div class="stat-icon icon-partners"></div>
                        <div class="stat-info">
                            <span class="stat-label">Partenaires Actifs</span>
                            <h3>${response.partner_count}</h3>
                        </div>
                    </div>
                    <div class="stat-card tours">
                        <div class="stat-icon icon-tours"></div>
                        <div class="stat-info">
                            <span class="stat-label">Tours Validés</span>
                            <h3>${response.tour_count}</h3>
                        </div>
                    </div>
                </div>
            `;
        } else {
            dashboardContent.innerHTML = '<div class="error-box">Impossible de charger les statistiques. La base de données de travail n\'est peut-être pas encore chargée.</div>';
        }
    }
};

window.DashboardTab = DashboardTab;