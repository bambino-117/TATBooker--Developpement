/**
 * webapp/js/store/stateStore.js
 * Centralise l'état global de l'application TATBooker.
 */
console.log("[Store] stateStore.js: Initialisation du stockage d'état...");

const StateStore = {
    state: {
        currentUser: null,
        authStatus: 'pending', // 'pending', 'authenticated', 'guest'
        activeTab: 'dashboard',
        isLoading: false,
        initialized: false,
        allPartners: [],
        allProspects: [],
        currentTheme: 'light',
        sessionStart: null,
        update: {
            status: 'idle', // 'idle', 'checking', 'downloading', 'ready', 'error'
            progress: 0,
            newVersion: null,
            details: ''
        },
        tour: {
            step: 0,
            locality: '',
            housing: null,
            activity: null,
            startDate: '',
            endDate: '',
            activityDate: '',
            clientName: ''
        }
    },

    // Des méthodes pour manipuler l'état pourraient être ajoutées ici plus tard,
    // par exemple, setState(key, value) ou des getters/setters spécifiques.
};

window.StateStore = StateStore; // Rendre le store accessible globalement

console.log("[Store] StateStore prêt et exposé globalement.");