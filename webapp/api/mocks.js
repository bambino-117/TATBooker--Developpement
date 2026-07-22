/**
 * ApiMocks - Données de développement pour fallback navigateur
 * Utilisé quand pywebview n'est pas disponible (développement hors conteneur)
 */
const ApiMocks = {
    getMockData(method) {
        const mocks = {
            'login': (u, p) => {
                const validUsers = {
                    'm.naudain': { pwd: 'koneparaoul', role: 'Admin' },
                    'admin': { pwd: 'root', role: 'Admin' },
                    'patatmayo': { pwd: 'malokoxis', role: 'Company' },
                    'leuji': { pwd: 'celeuhess', role: 'Editor' }
                };
                if (validUsers[u] && validUsers[u].pwd === p) {
                    return { username: u, role: validUsers[u].role, email: `${u}@tatbooker.dev` };
                }
                return null;
            },
            'getCurrentUser': { username: 'admin', role: 'Admin' },
            'getDashboardStats': { revenue: "142,500 ZAR", partners_count: 158, active_tours: 12 },
            'getPartners': [
                { id: 1, nom: "Hôtel de la Plage", localite: "Cape Town", type: "Hébergement", isFavorite: true },
                { id: 2, nom: "Safari Express", localite: "Kruger", type: "Activité", isFavorite: false },
                { id: 3, nom: "Vignobles de Stellenbosch", localite: "Stellenbosch", type: "Hébergement", isFavorite: true },
                { id: 4, nom: "Table Mountain Cableway", localite: "Cape Town", type: "Activité", isFavorite: false },
                { id: 5, nom: "Boulders Beach", localite: "Cape Town", type: "Activité", isFavorite: false },
                { id: 6, nom: "Garden Route Hotel", localite: "George", type: "Hébergement", isFavorite: false }
            ],
            'getSetting': (key) => {
                const settingsMocks = {
                    'theme': 'light',
                    'agency_name': 'Mock Agency',
                    'agency_margin': '20',
                    'currency_main': 'EUR',
                    'currency_secondary': 'ZAR',
                    'pricing_round_tat': 'True',
                    'currency_exchange_rate': '20.0',
                    'pricing_round_precision': '10',
                    'persist_active_theme': 'False',
                    'ui_language': 'fr'
                };
                return settingsMocks[key] || null;
            },
            'getSettingsByCategory': (category) => {
                if (category === 'UI_State') {
                    return {
                        'settings_section_general_folded': 'False',
                        'settings_section_company_folded': 'False',
                        'settings_section_account_folded': 'False',
                        'settings_section_maintenance_folded': 'False'
                    };
                }
                return {};
            },
            'saveSetting': (key, value, category, userId) => {
                console.log(`Mock: Saving setting ${key} = ${value} (Category: ${category}, User: ${userId})`);
                return true;
            },
            'toggleFavoritePartner': (id, isFavorite) => {
                console.log(`Mock: Toggling favorite status for partner ${id} to ${isFavorite}`);
                const partner = mocks.getPartners.find(p => p.id === id);
                if (partner) {
                    partner.isFavorite = isFavorite;
                    return true;
                }
                return false;
            },
            'getPartnerAvailabilities': (partnerId, startDate, endDate) => {
                console.log(`Mock: Getting availabilities for partner ${partnerId} from ${startDate} to ${endDate}`);
                if (partnerId === 1 && startDate === '2026-05-10' && endDate === '2026-05-15') {
                    return [{ start: '2026-05-11', end: '2026-05-13', summary: 'Maintenance' }];
                }
                return [];
            },
            'getProspects': [
                { id: 101, nom: "Gîte du Sommet", ville: "Drakensberg", statut: "Nouveau" },
                { id: 102, nom: "Exploration Marine", ville: "Hermanus", statut: "Contacté" },
                { id: 103, nom: "Air Ballooning Ltd", ville: "Hoedspruit", statut: "En attente" }
            ],
            'convertProspectToPartner': (id) => {
                console.log(`Mock: Converting prospect ${id} to partner.`);
                return true;
            }
        };
        return mocks[method] || null;
    }
};

// Export vers le scope global
window.ApiMocks = ApiMocks;
