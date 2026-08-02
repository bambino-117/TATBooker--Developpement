/**
 * webapp/js/components/mapTab.js
 * Composant autonome pour la gestion de la vue Carte (Discovery).
 */
console.log("[Component] mapTab.js: Chargement du composant Carte...");

const MapTab = {
    map: null, // Instance de la carte Leaflet
    markers: {}, // Dictionnaire des marqueurs par ID de partenaire

    async render() {
        const viewport = document.getElementById('app-viewport');
        if (!viewport) return;

        console.log("[MapTab] Initialisation du rendu...");

        const discreetModeSetting = await ApiService.getSetting('discreet_mode', 'Employee', StateStore.state.currentUser?.id || 0);
        const isDiscreetMode = discreetModeSetting === 'True';

        const partners = Array.isArray(StateStore.state.allPartners) && StateStore.state.allPartners.length > 0
            ? [...StateStore.state.allPartners]
            : await PartnerManager.fetchPartners();
        const safePartners = Array.isArray(partners) ? partners : [];

        StateStore.state.allPartners = safePartners;

        viewport.innerHTML = `
            <style>
                .discovery-item.selected {
                    background-color: var(--primary-alpha);
                    border-left: 4px solid var(--primary);
                }
            </style>
            <div class="map-view fade-in">
                <div class="map-container glass-aero">
                    <div id="leaflet-map" style="height: 100%;"></div>
                    <div class="map-overlay">
                        <p>🗺️ Mode Exploration : Cliquez sur un marqueur pour voir les détails.</p>
                        ${isDiscreetMode ? `
                            <p style="margin-top: 8px; color: var(--status-warning); border-top: 1px solid var(--glass-border); padding-top: 8px; font-size: 0.8rem;">
                                <i class="fas fa-user-secret"></i> <b>Mode Discret actif</b> : Identités et tarifs masqués.
                            </p>
                        ` : ''}
                    </div>
                </div>
                <aside class="discovery-panel glass-aero">
                    <div class="discovery-header">
                        <h3>Discovery</h3>
                        <span class="badge">${safePartners.length} lieux</span>
                    </div>
                    <div class="discovery-list" id="map-partners-list">
                        ${this._renderPartners(safePartners, isDiscreetMode)}
                    </div>
                </aside>
            </div>
        `;

        this._initializeMap(safePartners, isDiscreetMode, viewport);
        this.bindEvents(viewport);
        console.log("[MapTab] Rendu terminé.");
    },

    _renderPartners(partners, isDiscreetMode) {
        const safePartners = Array.isArray(partners) ? partners : [];
        console.log(`[MapTab] Rendu de la liste latérale (${safePartners.length} éléments)`);
        return safePartners.map(p => {
            const nameDisplay = isDiscreetMode ? '*** (Confidentiel)' : (p.nom || 'N/A');
            const priceDisplay = isDiscreetMode ? '***' : `${p.prix_public || 'N/A'} EUR`;
            return `
            <div class="discovery-item glass-aero interactive" data-action="show-detail" data-id="${p.id}">
                <div class="discovery-info">
                    <span class="stat-label">${p.localite}</span>
                    <strong>${nameDisplay}</strong>
                    <div style="font-size: 0.8rem; margin-bottom: 5px; color: var(--text-dim);">${priceDisplay}</div>
                    <span class="badge ${p.type === 'Hébergement' ? 'status-new' : 'status-contacted'}">${p.type}</span> 
                </div>
                <button class="btn-icon" data-action="add-to-tour" data-id="${p.id}" title="Ajouter au tour">⊕</button>
            </div>
        `;
        }).join('');
    },

    bindEvents(container) {
        container.addEventListener('click', (e) => {
            const actionEl = e.target.closest('[data-action]');
            if (!actionEl) return;

            const action = actionEl.dataset.action;
            const id = parseInt(actionEl.dataset.id);
            if (action === 'show-detail') {
                this.selectPartner(id);
                PartnerManager.showPartnerDetail(id); // Comportement original conservé
            }
            if (action === 'add-to-tour') TourManager.addPartnerToTour(id);
        });
    },

    _initializeMap(partners, isDiscreetMode, container) {
        const mapElement = document.getElementById('leaflet-map');
        if (!mapElement) return;

        const safePartners = Array.isArray(partners) ? partners : [];
        console.log("[MapTab-Leaflet] Initialisation du conteneur Leaflet...");

        // Vider les références précédentes pour éviter les doublons
        this.markers = {};
        if (this.map) {
            this.map.remove();
        }

        this.map = L.map('leaflet-map').setView(this._getCoords("Johannesburg"), 6);

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        }).addTo(this.map);

        safePartners.forEach(p => {
            if (p.localite) {
                const coords = this._getCoords(p.localite);
                if (coords) {
                    const marker = L.marker(coords).addTo(this.map);
                    const nameDisplay = isDiscreetMode ? '*** (Confidentiel)' : (p.nom || 'N/A');
                    const priceDisplay = isDiscreetMode ? '***' : `${p.prix_public || 'N/A'} EUR`;
                    const popupContent = `
                        <div style="min-width: 150px;">
                            <strong style="color:var(--primary); cursor:pointer;" data-action="show-detail" data-id="${p.id}">${nameDisplay}</strong><br>
                            <small>${p.type} à ${p.localite} • <b>${priceDisplay}</b></small><br>
                            <div style="display:flex; gap:5px; margin-top:8px;">
                                <button class="btn-primary" style="padding: 5px 10px; font-size: 0.75rem; flex:1;" data-action="add-to-tour" data-id="${p.id}">Tour</button>
                                <button class="btn-secondary" style="padding: 5px 10px; font-size: 0.75rem; flex:1;" data-action="show-detail" data-id="${p.id}">Détails</button>
                            </div>
                        </div>
                    `;
                    marker.bindPopup(popupContent);

                    // Stocker la référence du marqueur
                    this.markers[p.id] = marker;

                    // Délégation d'événements pour les popups
                    marker.on('popupopen', (e) => {
                        const popup = e.popup.getElement();
                        this.bindEvents(popup);
                    });
                }
            }
        });
        console.log("[MapTab-Leaflet] Marqueurs placés sur la carte.");
    },

    selectPartner(partnerId) {
        if (!this.map || !this.markers[partnerId]) {
            console.warn(`[MapTab] Impossible de sélectionner le partenaire ${partnerId}: carte ou marqueur non initialisé.`);
            return;
        }

        const allPartners = Array.isArray(StateStore.state.allPartners) ? StateStore.state.allPartners : [];
        const partner = allPartners.find(p => p.id === partnerId);
        if (!partner) return;

        const coords = this._getCoords(partner.localite);
        const marker = this.markers[partnerId];

        // Centrer la carte avec un effet de survol
        this.map.flyTo(coords, 13); // Zoom 13 pour une vue de ville

        // Ouvrir la popup du marqueur
        marker.openPopup();

        // Mettre en évidence l'élément dans la liste latérale
        document.querySelectorAll('.discovery-item.selected').forEach(el => el.classList.remove('selected'));
        const listItem = document.querySelector(`.discovery-item[data-id="${partnerId}"]`);
        if (listItem) {
            listItem.classList.add('selected');
            listItem.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
    },

    _getCoords(locality) {
        const coords = { "Cape Town": [-33.9249, 18.4241], "Johannesburg": [-26.2041, 28.0473], "Durban": [-29.8587, 31.0218], "Kruger": [-24.0, 31.5], "Stellenbosch": [-33.9358, 18.8687], "George": [-33.9639, 22.4586] };
        if (!coords[locality]) {
            console.warn(`[MapTab-Geo] Localité inconnue: "${locality}". Utilisation du fallback centre pays.`);
        }
        return coords[locality] || [-29.0, 24.0];
    }
};

window.MapTab = MapTab;
