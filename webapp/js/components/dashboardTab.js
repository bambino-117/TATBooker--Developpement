/**
 * dashboardTab.js
 * Gère l'affichage et les interactions du tableau de bord principal.
 */
const DashboardTab = {
    peerUpdateInterval: null, // Pour le rafraîchissement des pairs en ligne

    async render() {
        const targetContainer = document.getElementById('app-viewport');

        // Nettoyer l'intervalle précédent pour éviter les rafraîchissements multiples
        if (this.peerUpdateInterval) clearInterval(this.peerUpdateInterval);

        targetContainer.innerHTML = `
            <div class="content-header fade-in">
                <div class="header-main">
                    <h1>Tableau de Bord</h1>
                    <p class="text-dim">Vue d'ensemble de l'activité</p>
                </div>
            </div>
            <div id="dashboard-content" class="dashboard-grid fade-in" style="padding: 20px;">
                <p class="pulsing">Chargement des statistiques...</p>
            </div>
        `;

        await this.loadDashboardData();
    },

    async loadDashboardData() {
        const dashboardContent = document.getElementById('dashboard-content');
        try {
            const stats = await ApiService.call('dashboard', 'get_stats');

            if (stats && stats.total_revenue !== undefined) {
                dashboardContent.innerHTML = `
                    <!-- Cartes de statistiques (KPIs) -->
                    <div class="stat-card glass-aero revenue">
                        <div class="stat-icon"><i class="fas fa-euro-sign"></i></div>
                        <div class="stat-info">
                            <span class="stat-label">Chiffre d'Affaires (Confirmé)</span>
                            <h3>${stats.total_revenue.toFixed(2)} €</h3>
                        </div>
                    </div>
                    <div class="stat-card glass-aero partners">
                        <div class="stat-icon"><i class="fas fa-handshake"></i></div>
                        <div class="stat-info">
                            <span class="stat-label">Partenaires Actifs</span>
                            <h3>${stats.partner_count}</h3>
                        </div>
                    </div>
                    <div class="stat-card glass-aero tours">
                        <div class="stat-icon"><i class="fas fa-route"></i></div>
                        <div class="stat-info">
                            <span class="stat-label">Tours Validés</span>
                            <h3>${stats.tour_count}</h3>
                        </div>
                    </div>

                    <!-- Widget Utilisateurs en Ligne (P2P) -->
                    <div class="stat-card glass-aero">
                        <div class="stat-icon" style="color: var(--status-info);"><i class="fas fa-wifi"></i></div>
                        <div class="stat-info">
                            <span class="stat-label">Utilisateurs en Ligne</span>
                            <div id="online-peers-list" style="margin-top: 10px;">
                                <p class="text-dim">Service P2P inactif.</p>
                            </div>
                            <div id="p2p-group-actions" style="margin-top: 10px; display: none;">
                                <button class="btn-primary" id="btn-create-group-chat" style="font-size: 0.8rem; padding: 5px 10px;">
                                    <i class="fas fa-users"></i> Créer un Groupe</button>
                            </div>
                        </div>
                    </div>

                    <!-- Graphique -->
                    <div class="dashboard-card full-width glass-aero">
                        <h3>Chiffre d'Affaires Mensuel (Tours Confirmés)</h3>
                        <div class="chart-container" style="position: relative; height:300px; width:100%;">
                            <canvas id="revenue-chart"></canvas>
                        </div>
                    </div>
                `;

                if (stats.monthly_revenue) {
                    this.renderRevenueChart(stats.monthly_revenue);
                }

                // Charger les pairs en ligne et démarrer le rafraîchissement
                this.loadOnlinePeers();
                this.peerUpdateInterval = setInterval(() => this.loadOnlinePeers(), 15000); // Toutes les 15 secondes

                // Lier les événements pour les éléments dynamiques du dashboard
                this.bindDashboardEvents(dashboardContent);

            } else {
                dashboardContent.innerHTML = '<div class="error-box full-width">Impossible de charger les statistiques. La base de données de travail n\'est peut-être pas encore chargée.</div>';
            }
        } catch (error) {
            console.error("Erreur lors du chargement des données du dashboard:", error);
            dashboardContent.innerHTML = '<div class="error-box full-width">Une erreur est survenue lors du chargement du tableau de bord.</div>';
        }
    },

    bindDashboardEvents(container) {
        container.addEventListener('click', (e) => {
            const peerItem = e.target.closest('.peer-item.interactive');
            if (!peerItem || !peerItem.dataset.peerInfo) return; // Ne réagit que sur les éléments interactifs

            try {
                const peerInfo = JSON.parse(peerItem.dataset.peerInfo);
                console.log(`[Dashboard] Demande de chat avec:`, peerInfo);
                window.P2PManager.openChatWith(peerInfo);
            } catch (error) {
                console.error("Erreur lors de l'ouverture du chat:", error);
                UiService.showToast("Impossible d'initier la conversation.", "error");
            }
        });

        container.addEventListener('contextmenu', (e) => {
            const peerItem = e.target.closest('.peer-item.interactive');
            if (peerItem && peerItem.dataset.peerInfo) {
                e.preventDefault();
                window.P2PManager.showShareContextMenu(e, { type: 'user', id: JSON.parse(peerItem.dataset.peerInfo).user_id });
            }
        });

        container.addEventListener('change', (e) => {
            if (e.target.classList.contains('peer-select-checkbox')) {
                const selectedCount = container.querySelectorAll('.peer-select-checkbox:checked').length;
                const groupActions = container.querySelector('#p2p-group-actions');
                groupActions.style.display = selectedCount >= 1 ? 'block' : 'none';
            }
        });

        const createGroupBtn = container.querySelector('#btn-create-group-chat');
        if (createGroupBtn) {
            createGroupBtn.addEventListener('click', () => {
                const selectedPeers = Array.from(container.querySelectorAll('.peer-select-checkbox:checked'))
                    .map(checkbox => JSON.parse(checkbox.closest('.peer-item').dataset.peerInfo));
                window.P2PManager.createGroupChat(selectedPeers);
            });
        }
    },

    async loadOnlinePeers() {
        const peersListContainer = document.getElementById('online-peers-list');
        if (!peersListContainer) return;

        try {
            const response = await ApiService.call('p2p', 'get_online_peers');

            if (response.success) {
                const peers = response.data;
                if (peers.length > 0) {
                    peersListContainer.innerHTML = `
                        <div class="peers-list" style="display: flex; flex-direction: column; gap: 5px;">
                            ${peers.map(peer => {
                                const currentUserRole = StateStore.state.currentUser?.role;
                                const isCurrentUserEmployee = currentUserRole === 'Employee';
                                const isCompany = StateStore.state.currentUser?.role === 'Company' || StateStore.state.currentUser?.role === 'Admin';
                                const isTargetUserEmployee = peer.role === 'Employee';
                                const isInteractionForbidden = isCurrentUserEmployee && isTargetUserEmployee;

                                return `
                                <div class="peer-item ${isInteractionForbidden ? '' : 'interactive'}"
                                     data-peer-info='${JSON.stringify(peer).replace(/'/g, '&apos;')}' 
                                     title="${isInteractionForbidden ? 'Communication non autorisée' : 'Clic: Chat | Clic Droit: Envoyer Fichier'}"
                                     style="cursor: ${isInteractionForbidden ? 'not-allowed' : 'pointer'}; padding: 4px 8px; border-radius: 4px; display: flex; align-items: center; gap: 10px; ${isInteractionForbidden ? 'opacity: 0.6;' : ''}">
                                    ${isCompany ? '<input type="checkbox" class="peer-select-checkbox" />' : ''}
                                    <div style="display: flex; align-items: center; gap: 8px;">
                                        <i class="fas fa-user-circle" style="color: var(--status-success);"></i>
                                        <span>${peer.employee_id || 'Utilisateur inconnu'}</span>
                                    </div>
                                </div>
                            `}).join('')}
                        </div>
                    `;
                } else {
                    peersListContainer.innerHTML = '<p class="text-dim">Aucun autre utilisateur en ligne.</p>';
                }
            } else {
                peersListContainer.innerHTML = `<p class="text-dim" title="${response.error || ''}">Service P2P inactif.</p>`;
            }
        } catch (error) {
            console.error("Erreur lors du chargement des pairs en ligne:", error);
            peersListContainer.innerHTML = '<p class="text-dim">Erreur de communication P2P.</p>';
        }
    },

    renderRevenueChart(data) {
        const ctx = document.getElementById('revenue-chart');
        if (!ctx || !data) return;

        const labels = data.map(d => new Date(d.month + '-02').toLocaleString('fr-FR', { month: 'long', year: 'numeric' }));
        const revenues = data.map(d => d.revenue);

        const isDarkMode = document.documentElement.classList.contains('theme-dark');
        const gridColor = isDarkMode ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)';
        const labelColor = isDarkMode ? '#E3E3E3' : '#333';

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Chiffre d\'Affaires (€)',
                    data: revenues,
                    backgroundColor: 'rgba(74, 144, 226, 0.6)',
                    borderColor: 'rgba(74, 144, 226, 1)',
                    borderWidth: 1,
                    borderRadius: 4,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, ticks: { color: labelColor }, grid: { color: gridColor } },
                    x: { ticks: { color: labelColor }, grid: { color: gridColor } }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: { callbacks: { label: (c) => `${c.dataset.label || ''}: ${new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(c.parsed.y)}` } }
                }
            }
        });
    }
};

window.DashboardTab = DashboardTab;