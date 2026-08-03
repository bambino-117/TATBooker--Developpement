1:
    settingsTab.js:52
    The specified value "null" cannot be parsed, or is out of range.
    render	@	settingsTab.js:52
    await in render		
    navigateTo	@	router.js:88
    (anonymous)	@	main_app.js:43


2:
    persistence du compteur de sesion sur les actualisation de la fenêtre principale?

3:
    bouton fin de session? il doit remplacer démarrer la session quand il est actif mais là...rien

4:
    la bascule de theme ne fonctionne pas, il n'ya aucun message dans le debug...comme si les bouton étaient juste clqiauble et sans aucun effet. [ENQUETER]

5:
    log de session:
            settingsTab.js:497
        [SettingsTab] Erreur lors de la récupération des logs de session: TypeError: TemplateService.showCustomModal is not a function
            at Object.showSessionLogs (settingsTab.js:489:29)
        showSessionLogs	@	settingsTab.js:497
        await in showSessionLogs

6:
    onglet paramètre: bouton midifier pour le path du dossier de transfert de fichier P2P: 
        Erreur: Handler API 'system' non trouv�.

7:
    ajout d'utilisateur:
    il y a un probleme dans la logique d'ajout utilisateur. Il faut peut être penser à consulter la documentation dans le workspace si elle y est toujours afin de comprendre comment vont s'enchainer les processus d'ajout d'utilisateur et de copie de l'app. 
        comportement de la fenêtre: le bouton annuler n'a aucun effet, il devrait au minimum ferme la fenêtre d'ajout.

8:  [ENQUETER]
    grosse erreur: section guide utilisateur, le bouton consulter et exporter en pdf renvoient ceci qui concerne une liste utilisateur:
        [DEBUG] user_management_service: R�cup�ration de la liste des utilisateurs.
        [DEBUG] license_service: Chargement de la licence depuis 'licence.txt'.
        [ERROR] license_service: Fichier 'licence.txt' introuvable.
        2026-08-03 08:54:45,015 - ERROR - Handler API 'system' non trouv�.

9:
    comportement fenêtre:
        - déménager ONLINE dans la barre d'état (position actuelle: header droite)
        - déménager admin (ou affichage nom user) dans la barre d'état (position actuelle: header droite)
        - revoir le timing d'affichage des notifications, ajouter un léger fond à peine opaque en bords arrondis