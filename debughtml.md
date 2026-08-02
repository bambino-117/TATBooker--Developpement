index.html:6 [UI] index.html: Début du chargement de l'interface...
index.html:28 [UI] index.html: Dépendances CSS et Leaflet chargées.
stateStore.js:5 [Store] stateStore.js: Initialisation du stockage d'état...
stateStore.js:42 [Store] StateStore prêt et exposé globalement.
uiService.js:5 [Service] uiService.js: Initialisation du service UI...
uiService.js:163 [Service] UiService prêt et exposé globalement.
router.js:5 [Service] router.js: Initialisation du moteur de navigation...
router.js:81 [Service] Router prêt.
TemplateService.js:5 [Service] TemplateService.js: Chargement du service de templates...
partnersTab.js:5 [Component] partnersTab.js: Chargement du composant Partenaires...
prospectsTab.js:5 [Component] prospectsTab.js: Chargement du composant Prospects...
mapTab.js:5 [Component] mapTab.js: Chargement du composant Carte...
settingsTab.js:373 Uncaught SyntaxError: Unexpected identifier 'clearSessionsBtn' (at settingsTab.js:373:23)
tourTab.js:5 [Component] tourTab.js: Chargement du composant Tour...
formTab.js:5 [Component] formTab.js: Chargement du composant Formulaire...
SessionManager.js:5 [Service] SessionManager.js: Chargement du service de gestion de session...
TourManager.js:583 Uncaught SyntaxError: Missing catch or finally after try (at TourManager.js:583:13)
index.html:136 [UI] index.html: Parsing DOM terminé, scripts applicatifs injectés.
index.html:139 [UI] DOMContentLoaded: Initialisation de MainApp
main_app.js:3 [MainApp] Démarrage de l’application principale.
api.js:25 [API] Bridge is ready, flushing pending calls.
SessionManager.js:22 [SessionManager] Initialisation...
api.js:97 [API] getSetting called: session_heartbeat_interval
api.js:42 [API] call() démarré {handlerName: 'settings', methodName: 'get_setting', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: settings.get_setting
api.js:54 [API] Réponse bridge reçue. {handlerName: 'settings', methodName: 'get_setting', result: null}
api.js:88 [API] getCurrentUser called
api.js:42 [API] call() démarré {handlerName: 'auth', methodName: 'get_current_user', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: auth.get_current_user
api.js:54 [API] Réponse bridge reçue. {handlerName: 'auth', methodName: 'get_current_user', result: {…}}
main_app.js:21 [MainApp] Utilisateur courant récupéré: {id: 1, username: 'admin', role: 'Admin', permissions: Array(2)}
main_app.js:50 [MainApp] showApp() appelé avec: {id: 1, username: 'admin', role: 'Admin', permissions: Array(2)}
uiService.js:26 [UI-Status] SUCCESS: DB: rôle utilisateur vérifié et chargé.
main_app.js:67 [MainApp] StateStore mis à jour avec l’utilisateur courant: {id: 1, username: 'admin', role: 'Admin', permissions: Array(2)}
main_app.js:75 [MainApp] Conteneur principal révélé (.init-hidden retiré)
main_app.js:38 [MainApp] Liaison des événements de navigation.
main_app.js:93 [MainApp] Routage vers le Dashboard...
router.js:14 [Router] Navigation demandée vers: dashboard
router.js:25 [Router] Navigation vers: Dashboard (dashboard)
router.js:37 [Router] Exécution du rendu pour : dashboard
api.js:42 [API] call() démarré {handlerName: 'dashboard', methodName: 'get_stats', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: dashboard.get_stats
api.js:54 [API] Réponse bridge reçue. {handlerName: 'dashboard', methodName: 'get_stats', result: {…}}
api.js:42 [API] call() démarré {handlerName: 'p2p', methodName: 'get_online_peers', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: p2p.get_online_peers
api.js:54 [API] Réponse bridge reçue. {handlerName: 'p2p', methodName: 'get_online_peers', result: {…}}
api.js:42 [API] call() démarré {handlerName: 'p2p', methodName: 'get_online_peers', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: p2p.get_online_peers
api.js:54 [API] Réponse bridge reçue. {handlerName: 'p2p', methodName: 'get_online_peers', result: {…}}
api.js:42 [API] call() démarré {handlerName: 'dashboard', methodName: 'start_work_session', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: dashboard.start_work_session
api.js:54 [API] Réponse bridge reçue. {handlerName: 'dashboard', methodName: 'start_work_session', result: {…}}
router.js:14 [Router] Navigation demandée vers: partners
router.js:25 [Router] Navigation vers: Partenaires (partners)
router.js:37 [Router] Exécution du rendu pour : partners
partnersTab.js:15 [PartnersTab] Initialisation du rendu...
api.js:97 [API] getSetting called: discreet_mode
api.js:42 [API] call() démarré {handlerName: 'settings', methodName: 'get_setting', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: settings.get_setting
api.js:54 [API] Réponse bridge reçue. {handlerName: 'settings', methodName: 'get_setting', result: 'False'}
PartnerManager.js:200 [PartnerManager] Récupération de la liste des partenaires...
api.js:208 [API] getPartners called: undefined
api.js:42 [API] call() démarré {handlerName: 'partners', methodName: 'get_partners', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: partners.get_partners
api.js:54 [API] Réponse bridge reçue. {handlerName: 'partners', methodName: 'get_partners', result: Array(0)}
PartnerManager.js:18 [PartnerManager] Initialisation du tri pour la table: #partners-table
PartnerManager.js:80 [PartnerManager] Mise à jour des indicateurs visuels de tri pour: #partners-table
partnersTab.js:81 [PartnersTab] Rendu terminé.
formTab.js:9 [FormTab] Initialisation du rendu (Nouveau)
formTab.js:15 [FormTab] Récupération des types de partenaires via API...
api.js:143 [API] getPartnerTypes called
api.js:97 [API] getSetting called: partner_types
api.js:42 [API] call() démarré {handlerName: 'settings', methodName: 'get_setting', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: settings.get_setting
api.js:54 [API] Réponse bridge reçue. {handlerName: 'settings', methodName: 'get_setting', result: null}
api.js:146 [API] getPartnerTypes: typesStr from backend: null
api.js:149 [API] getPartnerTypes: using defaults
formTab.js:159 [FormTab] Rendu terminé.
placeholder-image.png:1  GET http://127.0.0.1:15041/assets/images/placeholder-image.png 404 (Not Found)
Image
render @ formTab.js:20
await in render
(anonymous) @ partnersTab.js:94
formTab.js:351 [FormTab-Save] Préparation des données pour sauvegarde...
formTab.js:379 [FormTab-Save] Envoi des données à l'API : {nom: 'Zeubi', type: 'Hébergement', localite: 'Cape Town', image_url: 'null', contact_personne: 'Machin Chose', …}
PartnerManager.js:235 [PartnerManager] Tentative de sauvegarde du partenaire: Zeubi
uiService.js:66 [UI-Network] Tasks active: 1 (Delta: 1)
api.js:217 [API] savePartner called: {nom: 'Zeubi', type: 'Hébergement', localite: 'Cape Town', image_url: 'null', contact_personne: 'Machin Chose', …}
api.js:42 [API] call() démarré {handlerName: 'partners', methodName: 'save_partner', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: partners.save_partner
api.js:54 [API] Réponse bridge reçue. {handlerName: 'partners', methodName: 'save_partner', result: false}
uiService.js:66 [UI-Network] Tasks active: 0 (Delta: -1)
router.js:14 [Router] Navigation demandée vers: prospects
router.js:25 [Router] Navigation vers: Prospects (prospects)
router.js:37 [Router] Exécution du rendu pour : prospects
prospectsTab.js:12 [ProspectsTab] Initialisation du rendu...
api.js:97 [API] getSetting called: discreet_mode
api.js:42 [API] call() démarré {handlerName: 'settings', methodName: 'get_setting', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: settings.get_setting
api.js:54 [API] Réponse bridge reçue. {handlerName: 'settings', methodName: 'get_setting', result: 'False'}
ProspectManager.js:10 [ProspectManager] Récupération des prospects...
uiService.js:66 [UI-Network] Tasks active: 1 (Delta: 1)
api.js:274 [API] getProspects called
api.js:42 [API] call() démarré {handlerName: 'prospects', methodName: 'get_prospects', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: prospects.get_prospects
api.js:54 [API] Réponse bridge reçue. {handlerName: 'prospects', methodName: 'get_prospects', result: Array(0)}
uiService.js:66 [UI-Network] Tasks active: 0 (Delta: -1)
ProspectManager.js:19 [ProspectManager] 0 prospects récupérés.
prospectsTab.js:46 [ProspectsTab] Rendu terminé.
ProspectManager.js:100 [ProspectManager] Démarrage du processus d'ajout d'un nouveau prospect.
uiService.js:66 [UI-Network] Tasks active: 1 (Delta: 1)
api.js:143 [API] getPartnerTypes called
api.js:97 [API] getSetting called: partner_types
api.js:42 [API] call() démarré {handlerName: 'settings', methodName: 'get_setting', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: settings.get_setting
api.js:54 [API] Réponse bridge reçue. {handlerName: 'settings', methodName: 'get_setting', result: null}
api.js:146 [API] getPartnerTypes: typesStr from backend: null
api.js:149 [API] getPartnerTypes: using defaults
uiService.js:66 [UI-Network] Tasks active: 0 (Delta: -1)
ProspectManager.js:114 [ProspectManager] Formulaire d'ajout de prospect affiché.
ProspectManager.js:100 [ProspectManager] Démarrage du processus d'ajout d'un nouveau prospect.
uiService.js:66 [UI-Network] Tasks active: 1 (Delta: 1)
api.js:143 [API] getPartnerTypes called
api.js:97 [API] getSetting called: partner_types
api.js:42 [API] call() démarré {handlerName: 'settings', methodName: 'get_setting', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: settings.get_setting
api.js:54 [API] Réponse bridge reçue. {handlerName: 'settings', methodName: 'get_setting', result: null}
api.js:146 [API] getPartnerTypes: typesStr from backend: null
api.js:149 [API] getPartnerTypes: using defaults
uiService.js:66 [UI-Network] Tasks active: 0 (Delta: -1)
ProspectManager.js:114 [ProspectManager] Formulaire d'ajout de prospect affiché.
router.js:14 [Router] Navigation demandée vers: database
router.js:25 [Router] Navigation vers: Base de Données (database)
router.js:37 [Router] Exécution du rendu pour : database
api.js:42 [API] call() démarré {handlerName: 'database', methodName: 'get_db_status', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: database.get_db_status
api.js:54 [API] Réponse bridge reçue. {handlerName: 'database', methodName: 'get_db_status', result: {…}}
router.js:14 [Router] Navigation demandée vers: staff
router.js:25 [Router] Navigation vers: Staff (staff)
router.js:37 [Router] Exécution du rendu pour : staff
api.js:42 [API] call() démarré {handlerName: 'auth', methodName: 'get_staff_list', params: {…}, hasBridge: true}
api.js:52 [API] Exécution de la méthode bridge via execute: auth.get_staff_list
api.js:54 [API] Réponse bridge reçue. {handlerName: 'auth', methodName: 'get_staff_list', result: Array(1)}
staffTab.js:331 [StaffTab] Affichage de la modale de création d'utilisateur.
TemplateService.js:386 Uncaught TypeError: modalEl.querySelector is not a function
    at Object.showFormModal (TemplateService.js:386:17)
    at Object.showCreateUserModal (staffTab.js:334:25)
    at createBtn.onclick (staffTab.js:159:55)
showFormModal @ TemplateService.js:386
showCreateUserModal @ staffTab.js:334
createBtn.onclick @ staffTab.js:159
router.js:14 [Router] Navigation demandée vers: settings
router.js:25 [Router] Navigation vers: Paramètres (settings)
router.js:37 [Router] Exécution du rendu pour : settings
router.js:72 [Router] Erreur lors du rendu de l'onglet. {tabId: 'settings', error: ReferenceError: SettingsTab is not defined
    at Object.navigateTo (http://127.0.0.1:15041/js/serv…}
navigateTo @ router.js:72
(anonymous) @ main_app.js:43
router.js:14 [Router] Navigation demandée vers: calendar
router.js:25 [Router] Navigation vers: Calendrier (calendar)
router.js:37 [Router] Exécution du rendu pour : calendar
router.js:69 [Router] Onglet inconnu: calendar
navigateTo @ router.js:69
(anonymous) @ main_app.js:43
