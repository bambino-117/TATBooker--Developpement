/**
 * ApiService - Adaptateur de communication entre JS et Python (pywebview)
 */
const ApiService = {
    _bridgeReady: false,
    _pendingCalls: [], // Calls made before bridge is ready
    _readyPromise: null, // Promise that resolves when bridge is ready
    _resolveReady: null, // Function to resolve the _readyPromise

    init() {
        if (this._readyPromise) return this._readyPromise; // Return existing promise if already initialized

        this._readyPromise = new Promise((resolve) => {
            this._resolveReady = resolve;
        });

        window.addEventListener('pywebviewready', async () => {
            // Petit délai pour laisser le proxy pywebview se résoudre complètement
            await new Promise(r => setTimeout(r, 200));
            // Poll for pywebview.api to be fully populated
            const checkApiReady = async () => {
                if (window.pywebview && window.pywebview.api && typeof window.pywebview.api.execute === 'function') {
                    // We check for a known method to ensure the API is fully exposed
                    this._bridgeReady = true;
                    console.log('[API] Bridge is ready, flushing pending calls.');
                    while (this._pendingCalls.length > 0) {
                        const { resolve, method, args } = this._pendingCalls.shift();
                        resolve(await this.call(method, ...args)); // Await each call to ensure order
                    }
                    this._resolveReady(); // Resolve the promise once all pending calls are flushed
                } else {
                    console.log('[API] Waiting for pywebview.api to be fully ready...');
                    setTimeout(checkApiReady, 100); // Check again after 100ms
                }
            };
            checkApiReady();
        });
        return this._readyPromise; // Return the promise
    },

    async call(handlerName, methodName, params = {}) {
        console.log('[API] call() démarré', { handlerName, methodName, params, hasBridge: !!window.pywebview?.api });

        if (!this._bridgeReady && window.navigator.userAgent.includes('webview') && this._readyPromise && !window.pywebview?.api?.execute) {
            console.log('[API] Attente de la disponibilité complète du bridge pour:', method);
            await this._readyPromise;
        }

        const api = window.pywebview?.api; // The pywebview.api object is the WebApi instance from Python
        if (api && typeof api.execute === 'function') {
            try {
                console.log(`[API] Exécution de la méthode bridge via execute: ${handlerName}.${methodName}`);
                const result = await api.execute(handlerName, methodName, params);
                console.log('[API] Réponse bridge reçue.', { handlerName, methodName, result });
                if (window.logger) window.logger.debug('API response received', { handlerName, methodName, result });
                return result;
            } catch (error) {
                console.error('API BRIDGE ERROR', { handlerName, methodName, error, params });
                if (window.logger) window.logger.error('API error', { handlerName, methodName, error: error?.message, params });
                throw error;
            }
        } else {
            console.warn(`[API] Fallback navigateur pour execute(${handlerName}, ${methodName}). Le système de mock doit être adapté.`);
            if (window.logger) window.logger.debug(`API mock fallback: ${handlerName}.${methodName}`);
            
            // Délégation au service de mocks externe (Obj 60)
            // Pour l'instant, le mock utilise l'ancien nom de méthode. Une refonte du mock est nécessaire.
            const mock = window.ApiMocks ? window.ApiMocks.getMockData(methodName) : null;
            if (typeof mock === 'function') {
                const result = mock(params); // Passer les params au mock
                return Promise.resolve(result);
            }
            const result = structuredClone(mock);
            return Promise.resolve(result);
        }
    },

    // Authentification
    login: async (u, p, rememberMe = false) => {
        console.log('[API] login called', { username: u, rememberMe });
        if (window.logger) window.logger.info('User login attempt', { username: u });
        const result = await ApiService.call('auth', 'login', { username: u, password: p });
        console.log('[API] login result:', result);
        if (window.logger) window.logger.info('Login result', { success: !!result });
        return result;
    },
    getCurrentUser: async () => {
        console.log('[API] getCurrentUser called');
        if (window.logger) window.logger.debug('Getting current user');
        const result = await ApiService.call('auth', 'get_current_user');
        if (window.logger) window.logger.debug('Current user retrieved', { user: result?.username });
        return result;
    },

    // Settings
    getSetting: async (key, category = 'Company', userId = 0) => {
        console.log(`[API] getSetting called: ${key}`);
        if (window.logger) window.logger.debug('Getting setting', { key, category, userId });
        const result = await ApiService.call('settings', 'get_setting', { key, category, user_id: userId });
        if (window.logger) window.logger.debug('Setting retrieved', { key, value: result });
        return result;
    },
    getSettingsByCategory: async (category, userId = 0) => {
        console.log(`[API] getSettingsByCategory called: ${category}`);
        if (window.logger) window.logger.debug('Getting settings by category', { category, userId });
        const result = await ApiService.call('settings', 'get_settings_by_category', { category, user_id: userId });
        if (window.logger) window.logger.debug('Settings category retrieved', { category });
        return result;
    },
    saveSettings: async (settingsDict, category = 'Company', userId = 0) => {
        console.log(`[API] saveSettings called:`, settingsDict);
        if (window.logger) window.logger.info('Saving multiple settings', { category, userId });
        const result = await ApiService.call('settings', 'save_settings', { settings_dict: settingsDict, category, user_id: userId });
        if (window.logger) window.logger.info('Settings saved', { success: result });
        return result;
    },
    saveSetting: async (key, value, category = 'Company', userId = 0) => {
        console.log(`[API] saveSetting called: ${key} = ${value}`);
        if (window.logger) window.logger.info('Saving setting', { key, value, category, userId });
        const result = await ApiService.call('settings', 'save_setting', { key, value, category, user_id: userId });
        if (window.logger) window.logger.info('Setting saved', { key, success: result });
        return result;
    },
    resetSettings: async () => {
        console.log('[API] resetSettings called');
        if (window.logger) window.logger.info('Resetting settings');
        const result = await ApiService.call('settings', 'reset_settings');
        if (window.logger) window.logger.info('Settings reset', { success: result });
        return result;
    },

    // Dashboard & Stats
    getDashboardStats: async () => {
        console.log('[API] getDashboardStats called');
        if (window.logger) window.logger.debug('Getting dashboard stats');
        const result = await ApiService.call('dashboard', 'get_stats');
        if (window.logger) window.logger.debug('Dashboard stats retrieved', { stats: result });
        return result;
    },

    // Partenaires
    async getPartnerTypes() {
        console.log('[API] getPartnerTypes called');
        if (window.logger) window.logger.debug('Getting partner types');
        const typesStr = await this.getSetting('partner_types', 'Company', 0);
        console.log('[API] getPartnerTypes: typesStr from backend:', typesStr);
        if (window.logger) window.logger.debug('Partner types string retrieved', { typesStr });
        if (!typesStr) {
            console.log('[API] getPartnerTypes: using defaults');
            if (window.logger) window.logger.debug('Using default partner types');
            return ['Hébergement', 'Activité']; // Valeurs par défaut
        }
        const result = typesStr.split(',').map(t => t.trim()).filter(t => t !== "");
        console.log('[API] getPartnerTypes result:', result);
        if (window.logger) window.logger.debug('Partner types retrieved', { types: result });
        return result;
    },

    async savePartnerTypes(typesArray) {
        console.log('[API] savePartnerTypes called:', typesArray);
        if (window.logger) window.logger.info('Saving partner types', { types: typesArray });
        const typesStr = typesArray.join(',');
        console.log('[API] savePartnerTypes: saving as string:', typesStr);
        if (window.logger) window.logger.debug('Partner types string to save', { typesStr });
        const result = await this.saveSetting('partner_types', typesStr, 'Company', 0);
        console.log('[API] savePartnerTypes: backend result:', result);
        if (window.logger) window.logger.info('Partner types saved', { success: result });
        return result;
    },

    requestNegotiation: async (partnerId, price, discount) => {
        console.log('[API] requestNegotiation called:', { partnerId, price, discount });
        if (window.logger) window.logger.info('Requesting negotiation', { partnerId, price, discount });
        const result = await ApiService.call('tour', 'request_negotiation', { partner_id: partnerId, current_price: price, discount_percent: discount });
        if (window.logger) window.logger.info('Negotiation requested', { result });
        return result;
    },
    checkConflicts: async (events) => {
        console.log('[API] checkConflicts called:', events);
        if (window.logger) window.logger.info('Checking for scheduling conflicts', { count: events?.length });
        const result = await ApiService.call('tour', 'check_conflicts', { events });
        if (window.logger) window.logger.info('Conflicts check result', { count: result?.length });
        return result || [];
    },
    getTourPreview: async (data) => {
        console.log('[API] getTourPreview called:', data);
        if (window.logger) window.logger.info('Getting tour preview', { data });
        const result = await ApiService.call('tour', 'get_preview', { data });
        if (window.logger) window.logger.info('Tour preview retrieved', { result });
        return result;
    },
    finalizeTour: async (data, pdfOutputPath) => {
        console.log('[API] finalizeTour called:', { data, pdfOutputPath });
        if (window.logger) window.logger.info('Finalizing tour', { pdfOutputPath });
        const result = await ApiService.call('tour', 'finalize', { data, file_path: pdfOutputPath });
        if (window.logger) window.logger.info('Tour finalized', { success: result });
        return result;
    },
    showSaveFileDialog: async (initialFile, fileTypes) => {
        console.log('[API] showSaveFileDialog called:', { initialFile, fileTypes });
        if (window.logger) window.logger.debug('Showing save file dialog');
        // This method is part of ui_delegate, but exposed via the bridge's ui object
        const result = await ApiService.call('ui', 'ask_save_as_file', { title: "Sauvegarder le fichier", initial_file: initialFile, file_types: fileTypes });
        if (window.logger) window.logger.debug('File dialog result', { path: result });
        return result;
    },
    getPartners: async (filters) => {
        console.log('[API] getPartners called:', filters);
        if (window.logger) window.logger.debug('Getting partners', { filters });
        // PartnerHandler.get_partners does not take filters directly.
        // If filtering is needed, it should be implemented in the handler or passed as part of data.
        const result = await ApiService.call('partners', 'get_partners');
        if (window.logger) window.logger.debug('Partners retrieved', { count: result?.length });
        return result;
    },
    savePartner: async (data) => {
        console.log('[API] savePartner called:', data);
        if (window.logger) window.logger.info('Saving partner', { partnerId: data?.id });
        const result = await ApiService.call('partners', 'save_partner', { data });
        if (window.logger) window.logger.info('Partner saved', { result });
        return result;
    },
    getPartnerAvailabilities: async (partnerId, startDate, endDate) => {
        console.log('[API] getPartnerAvailabilities called:', { partnerId, startDate, endDate });
        if (window.logger) window.logger.debug('Getting partner availabilities', { partnerId, startDate, endDate });
        const result = await ApiService.call('partners', 'get_availabilities', { partner_id: partnerId, start_date: startDate, end_date: endDate });
        if (window.logger) window.logger.debug('Availabilities retrieved', { count: result?.length });
        return result;
    },
    toggleFavoritePartner: async (id, isFavorite) => {
        console.log('[API] toggleFavoritePartner called:', { id, isFavorite });
        if (window.logger) window.logger.info('Toggling favorite partner', { partnerId: id, isFavorite });
        const result = await ApiService.call('partners', 'toggle_favorite', { partner_id: id, is_favorite: isFavorite });
        if (window.logger) window.logger.info('Favorite toggled', { success: result });
        return result;
    },
    importContractFile: async (partnerId) => {
        console.log('[API] importContractFile called:', partnerId);
        if (window.logger) window.logger.info('Importing contract file', { partnerId });
        const result = await ApiService.call('partners', 'import_contract', { partner_id: partnerId });
        if (window.logger) window.logger.info('Contract file imported', { result });
        return result;
    },
    // uploadContractFile: async (partnerId, filename, base64Data) => {
    //     console.log('[API] uploadContractFile called:', { partnerId, filename });
    //     if (window.logger) window.logger.info('Uploading contract file', { partnerId, filename });
    //     // Cette méthode n'a pas encore de handler Python correspondant.
    //     // const result = await ApiService.call('partners', 'upload_contract_file', { partner_id: partnerId, filename, base64_data: base64Data });
    //     // if (window.logger) window.logger.info('Contract file uploaded', { success: result });
    //     // return result;
    //     console.warn("[API] uploadContractFile n'est pas encore implémenté côté Python.");
    //     return { success: false, message: "Non implémenté" };
    // },
    // getSecureDocument: async (filePath) => {
    //     console.log('[API] getSecureDocument called:', filePath);
    //     if (window.logger) window.logger.debug('Getting secure document', { filePath });
    //     // Cette méthode n'a pas encore de handler Python correspondant.
    //     // const result = await ApiService.call('documents', 'get_secure_document', { file_path: filePath });
    //     // if (window.logger) window.logger.debug('Secure document retrieved');
    //     // return result;
    //     console.warn("[API] getSecureDocument n'est pas encore implémenté côté Python.");
    //     return null;
    // },
    purgeUboData: async () => {
        console.log('[API] purgeUboData called');
        if (window.logger) window.logger.info('Purging UBO data');
        const result = await ApiService.call('settings', 'purge_ubo_data');
        if (window.logger) window.logger.info('UBO data purged', { result });
        return result;
    },

    // Prospects
    getProspects: async () => {
        console.log('[API] getProspects called');
        if (window.logger) window.logger.debug('Getting prospects');
        const result = await ApiService.call('prospects', 'get_prospects');
        if (window.logger) window.logger.debug('Prospects retrieved', { count: result?.length });
        return result;
    },
    updateProspectStatus: async (id, status) => {
        console.log('[API] updateProspectStatus called:', { id, status });
        if (window.logger) window.logger.info('Updating prospect status', { prospectId: id, status });
        const result = await ApiService.call('prospects', 'update_status', { prospect_id: id, status });
        if (window.logger) window.logger.info('Prospect status updated', { success: result });
        return result;
    },
    convertProspectToPartner: async (id) => {
        console.log('[API] convertProspectToPartner called:', id);
        if (window.logger) window.logger.info('Converting prospect to partner', { prospectId: id });
        const result = await ApiService.call('prospects', 'convert_to_partner', { prospect_id: id });
        return result;
    },
    addProspect: async (data) => {
        console.log('[API] addProspect called:', data);
        if (window.logger) window.logger.info('Adding new prospect', { data });
        const result = await ApiService.call('prospects', 'add_prospect', { data }); // Pass the data object
        return result;
    },
};

// Export to global scope for module compatibility
window.ApiService = ApiService;
// Self-initialize to listen for the bridge event
ApiService.init();
