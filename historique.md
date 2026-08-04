# 📜 Historique des Modifications - TATBooker

## [V3.1.1] - 2026-08-05 : Stabilisation & Corrections de Régressions

### ✨ Fonctionnalités
- **Système de Mise à Jour (Étape 1 & 2)**:
    - Ajout d'un bouton "Vérifier les mises à jour" dans les paramètres.
    - Le système compare la version locale à un `manifest.json` distant pour détecter les nouvelles versions.
    - Une modale de confirmation s'affiche si une mise à jour est disponible, présentant les notes de version et proposant de lancer la mise à jour.
    - Le processus de téléchargement est initié en arrière-plan et l'application est configurée pour se fermer automatiquement.

### 🐛 Corrections & Améliorations
- **API Système (Points 6, 8)**: Le `SystemHandler` a été correctement enregistré dans `main_webapp.py`, restaurant les fonctionnalités dépendantes (guide utilisateur, modification du chemin P2P).
- **Widget de Session (Points 2, 3)**:
  - La persistance du minuteur de session est maintenant assurée via le `localStorage`, permettant au compteur de survivre à un rafraîchissement de la page.
  - La logique du bouton de session a été entièrement restaurée : le bouton bascule correctement entre "Démarrer" et "Terminer la session".
- **Parsing des Paramètres (Point 1)**: Correction de l'erreur `The specified value "null" cannot be parsed` dans `settingsTab.js` en utilisant l'opérateur de coalescence (`??`) pour fournir des valeurs par défaut.
- **Bascule de Thème (Point 4)**: La logique a été corrigée dans `ThemeManager.js`. La classe `theme-dark` est maintenant appliquée sur `document.body` et la persistance utilise `ApiService` au lieu du `localStorage`.
- **Modale des Logs (Point 5)**: Remplacement de l'appel obsolète `TemplateService.showCustomModal` par `ModalService.show` dans `settingsTab.js`, réactivant l'affichage de l'historique des sessions.
- **Formulaire Utilisateur (Point 7)**: La modale de création d'utilisateur a été migrée vers `ModalService` dans `staffTab.js`, rendant le bouton "Annuler" fonctionnel et améliorant l'affichage des erreurs (ex: limite de sièges atteinte).
- **Améliorations UI (Point 9)**:
  - Le nom de l'utilisateur et l'indicateur "ONLINE" ont été déplacés du header vers la barre de statut.
  - Le style des notifications (toasts) a été revu pour un meilleur contraste et une animation plus douce.
- **Erreurs Backend (`analytics_service.py`)**:
  - Correction d'une erreur d'encodage sur les statuts (`Confirmé`).
  - Suppression de l'argument `dict_factory` non supporté lors de la récupération des revenus mensuels.
- **Robustesse au Démarrage**: Implémentation d'un import paresseux (lazy import) pour les dépendances PDF (`markdown2`, `weasyprint`) dans `system_handler.py`, empêchant l'application de crasher si elles ne sont pas installées.

- **Statut Utilisateur P2P**: Le sélecteur de statut ("En travail", "En pause", etc.) envoie désormais les mises à jour au backend pour une future diffusion sur le réseau P2P.
- **Synchronisation Statut/Session**: Le sélecteur de statut est maintenant dynamiquement activé ou désactivé en fonction de l'état de la session de travail, améliorant la cohérence de l'UX.

### 🏗️ Architecture & Backend
- **`main_webapp.py`**: Enregistrement du `SystemHandler` dans le bridge de l'API.
- **`core/update_service.py`**: Création du service pour gérer la logique de vérification de version, de téléchargement et de lancement du bootstrapper.
- **`infra/webapp/handlers/system_handler.py`**:
    - Ajout de l'endpoint `check_for_updates` pour interroger le service de mise à jour.
    - Ajout de l'endpoint `start_update` qui lance le téléchargement dans un thread séparé et prépare la fermeture de l'application.
- **`main_webapp.py`**: Le `api_bridge` est maintenant accessible depuis les handlers via le `service_locator` pour permettre la fermeture de l'application.
- **`core/analytics_service.py`**: Correction de la requête SQL (encodage) et suppression de l'argument `dict_factory`.
- **`infra/webapp/handlers/system_handler.py`**: Refactorisation pour utiliser un import paresseux des bibliothèques de conversion PDF.

### 🎨 Frontend
- **`webapp/js/components/sessionWidget.js`**: Refonte complète pour gérer la persistance de session via `localStorage`, la logique de bascule du bouton, et la synchronisation de l'état du sélecteur de statut. Ajout de l'envoi du statut P2P.
- **`webapp/js/components/settingsTab.js`**: Correction des appels de modale et de la gestion des valeurs `null`.
- **`webapp/js/managers/themeManager.js`**: Correction de la cible CSS (`document.body`) et de la méthode de persistance du thème.
- **`webapp/js/components/staffTab.js`**: Migration de la modale de création d'utilisateur vers `ModalService` pour une meilleure gestion des erreurs et de l'UX.
- **`webapp/js/components/settingsTab.js`**: Ajout du bouton "Vérifier les mises à jour" et de la logique d'appel API. La fonction `checkForUpdates` a été enrichie pour afficher une modale détaillée (`ModalService`) en cas de nouvelle version.
- **`webapp/index.html` & `webapp/styles.css`**: Réorganisation de l'affichage du statut utilisateur et amélioration du style des notifications.

## [V3.1.0] - 2026-08-04 : Géocodage Dynamique & Améliorations UX

### ✨ Fonctionnalités
- **Carte Interactive Améliorée (Point 51)**: Un clic sur un partenaire dans la liste latérale de l'onglet "Carte" centre désormais la vue sur le marqueur correspondant avec une animation de survol et ouvre sa bulle d'information, améliorant considérablement l'exploration.
- **Géocodage Dynamique des Partenaires**: La carte n'utilise plus une liste statique de coordonnées. Elle interroge désormais le backend pour géocoder les localités des partenaires en temps réel via l'API Nominatim, avec un système de cache pour optimiser les performances et la précision.

### 🏗️ Architecture & Backend
- **`core/geocoding_service.py`**: Création d'un nouveau service dédié au géocodage. Il centralise la logique d'appel à l'API externe (Nominatim) et intègre un cache en mémoire pour éviter les requêtes redondantes durant une session.
- **`infra/webapp/handlers/geo_handler.py`**: Création d'un nouveau handler pour exposer le service de géocodage de manière sécurisée au frontend.
- **`main_webapp.py`**: Le nouveau `GeoHandler` est enregistré dans le bridge de l'application, le rendant accessible via `ApiService`.
- **Infrastructure P2P (`core/p2p_discovery_service.py`)**: Création du service de découverte de pairs. Ce service, fonctionnant en arrière-plan, est conçu pour annoncer la présence d'un utilisateur sur le réseau local et écouter les autres, posant la première pierre de l'écosystème P2P.
- **Cycle de vie P2P (`main_webapp.py`)**: Le cycle de vie du `P2PDiscoveryService` est maintenant géré par l'application. Le service est démarré après une connexion réussie et proprement arrêté à la fermeture de la fenêtre, garantissant une gestion propre des threads.
- **Messagerie P2P (`core/p2p_discovery_service.py`)**: Le service de découverte a été étendu pour inclure un serveur TCP d'écoute des messages, permettant une communication P2P fiable.
- **Service de Transfert de Fichiers P2P (`core/p2p_file_transfer_service.py`)**: Création d'un service dédié à l'envoi et la réception de fichiers en P2P via TCP, incluant un serveur d'écoute multithread.
- **Handler P2P (`infra/webapp/handlers/p2p_handler.py`)**: Création du handler pour exposer les données du service de découverte (liste des utilisateurs en ligne) au frontend via le bridge de l'application.
- **Sécurité P2P**: Implémentation d'une règle de sécurité qui empêche les utilisateurs avec le rôle `Employee` d'initier des conversations entre eux. La règle est appliquée à la fois sur le frontend (désactivation visuelle) et sur le backend (blocage de l'envoi de message).

### 🎨 Frontend
- **`webapp/js/managers/P2PManager.js`**: Création du manager P2P pour orchestrer la logique de messagerie, l'ouverture des fenêtres de chat et la communication avec le backend.
- **`webapp/js/components/ChatWindow.js`**: Création du composant pour une fenêtre de chat flottante, draggable et stylisée, posant les bases de l'interface de messagerie P2P.
- **`webapp/js/components/dashboardTab.js`**: Le widget "Utilisateurs en Ligne" est maintenant entièrement interactif. Il se connecte au backend pour afficher les pairs, et un clic sur un utilisateur appelle le `P2PManager` pour ouvrir la fenêtre de chat correspondante (`ChatWindow`).
- **Médiation de Groupe P2P**: Les managers peuvent désormais sélectionner plusieurs utilisateurs en ligne pour créer un groupe de discussion. L'action est journalisée et les invitations sont envoyées aux participants.
- **Menu Contextuel P2P**: Un clic droit sur un utilisateur en ligne ouvre désormais un menu "Envoyer un fichier à...", initiant le processus de transfert de fichier P2P. La logique est centralisée dans `P2PManager.js`.
- **`webapp/js/components/settingsTab.js`**: Ajout d'une section "Transferts de Fichiers (P2P)" permettant à l'utilisateur de visualiser et de modifier le dossier de réception des fichiers.
- **`webapp/js/components/mapTab.js`**: Refactorisation majeure du composant de la carte :
    - La méthode `_getCoords` est maintenant asynchrone et appelle le `GeoHandler` du backend au lieu de lire un dictionnaire statique.
    - Implémentation de la méthode `selectPartner` qui orchestre le centrage de la carte (`flyTo`), l'ouverture de la popup du marqueur et la mise en évidence de l'élément dans la liste.
    - L'initialisation de la carte (`_initializeMap`) gère désormais les appels asynchrones pour le géocodage de tous les partenaires, garantissant que tous les marqueurs sont placés correctement.

### 📚 Documentation
- **`docs/GUIDE_UTILISATEUR.md`**: Ajout d'une section complète dédiée aux fonctionnalités Peer-to-Peer (messagerie, transfert de fichiers, permissions).

### 🧹 Nettoyage
- **Dépréciation des coordonnées statiques**: La liste de coordonnées en dur a été supprimée du fichier `mapTab.js`, au profit du nouveau service dynamique.

---

## [V3.0.15] - 2026-07-30 : Intégrations, Améliorations & Outils

### ✨ Fonctionnalités
- **Nettoyage des Sessions de Tour**: Ajout d'un bouton "Nettoyer les sessions de tour" dans l'onglet "Paramètres". Cette action permet de supprimer toutes les sessions de création de tour sauvegardées dans le navigateur, utile pour repartir sur une base saine ou libérer de l'espace.
- **Sauvegarde des Sessions de Tour**: L'état de l'assistant "Make a Tour" (tous les onglets ouverts, leur contenu, l'étape en cours) est désormais sauvegardé automatiquement dans le `localStorage` du navigateur.
- **Restauration au Démarrage**: Au rechargement de l'application, les sessions de création de tour sont restaurées, permettant de reprendre le travail exactement là où il a été laissé.
- **Assistant Multi-Tours**: L'onglet "Make a Tour" a été entièrement repensé pour gérer plusieurs créations de tours simultanément. Chaque tour (qu'il soit vierge ou issu d'un prospect) s'ouvre dans un onglet vertical dédié, permettant de passer facilement d'un devis à l'autre.
- **Création d'Onglets**: Un bouton "+" permet de créer un nouvel onglet de tour vierge. L'export depuis l'onglet "Prospects" crée également un nouvel onglet sans écraser le travail en cours.
- **Ancrage CRM**: Ajout d'un bouton "Export to Tour" sur la fiche des prospects. Un clic sur ce bouton bascule l'utilisateur vers l'onglet "Make a Tour" et pré-remplit les informations du client (nom, contact), accélérant ainsi la création de devis pour les leads qualifiés.
- **Icône d'Application Native**: L'application affiche désormais une icône personnalisée (`logo tat coloured`) dans la barre des tâches, le dock et le menu Démarrer, améliorant la reconnaissance de la marque.
- **Compatibilité Multi-Plateforme**: Le système détecte automatiquement le système d'exploitation (Windows, macOS, Linux) pour charger le format d'icône approprié (`.ico`, `.icns`, `.png`).
- **Édition de Devis en Direct (WYSIWYG)**: Intégration de l'éditeur TinyMCE pour permettre la modification du contenu des devis (formatage, images, tableaux) avant l'export PDF.
- **Sauvegarde des Devis Modifiés**: Le contenu HTML édité des devis est désormais sauvegardé de manière persistante dans la base de données (`tours_valides.final_html_content`), assurant la traçabilité et la possibilité de ré-édition.
- **Calendrier des Tours Interactif**:
    - **Nouvel Onglet "Calendrier"**: Ajout d'un onglet dédié pour une visualisation centralisée des tours réservés, utilisant la bibliothèque FullCalendar.
    - **Gestion des Statuts**: Ajout d'une colonne `status` ('Confirmé', 'Annulé', 'Provisoire') dans la base de données. Le statut est modifiable depuis l'interface et change la couleur des événements dans le calendrier.
    - **Filtrage Avancé**: Implémentation de filtres côté client par nom de client, par statut et par plage de dates.
    - **Persistance des Filtres**: L'état des filtres est sauvegardé dans le `localStorage` du navigateur pour être restauré lors des visites ultérieures.
    - **Actions Rapides**:
        - **Création de Tour**: Un clic sur une date vide du calendrier lance la création d'un nouveau tour avec la date pré-remplie.
        - **Consultation & Modification**: Un clic sur un événement ouvre une modale avec les détails du tour, permettant de modifier son statut ou de le charger dans l'onglet "Make a Tour" pour une édition complète.
    - **Pagination & Impression**: La vue "Liste" du calendrier inclut désormais une pagination pour gérer un grand nombre de tours et un bouton pour imprimer la liste filtrée.

### 🏗️ Architecture & Backend
- **`main_webapp.py`**: La logique de création de fenêtre a été mise à jour pour utiliser `sys.platform` afin de déterminer dynamiquement le chemin vers le bon fichier d'icône.
- **`core/billing_service.py`**: La méthode `generate_invoice` a été rendue plus flexible. Elle peut maintenant accepter un contenu HTML brut (`html_content`) fourni par le frontend, court-circuitant le moteur de template Jinja2 pour générer un PDF à partir du contenu modifié.
- **`infra/webapp/handlers/tour_handler.py`**: Le handler a été mis à jour pour extraire le `html_content` optionnel des données de la requête et le passer au `BillingService`.
- **`core/tour_service.py`**: Le service gère la logique de sauvegarde du tour finalisé, y compris le contenu HTML personnalisé, dans la table `tours_valides`.
- **`infra/app_controller.py`**: La méthode `finalize_tour_and_invoice` orchestre désormais la sauvegarde en base de données via le `TourService` avant de lancer la génération du PDF, assurant que les données sont persistées avant d'être exportées.
- **`infra/webapp/handlers/calendar_handler.py`**: Création d'un nouveau handler pour exposer les données des tours au frontend et permettre la mise à jour des statuts.
- **`core/tour_service.py`**: La méthode `get_all_finalized_tours` a été mise à jour pour inclure le nouveau champ `status`.
- **`webapp/js/managers/TourManager.js`**: Ajout d'une méthode `clearAllTourSessions` qui gère la suppression des données du `localStorage`, la réinitialisation de l'état et la redirection de l'utilisateur si nécessaire.
- **`webapp/js/components/SettingsTab.js`**: Intégration du bouton de nettoyage et de l'événement de clic associé qui appelle la nouvelle méthode du `TourManager`.

- **`webapp/js/managers/TourManager.js`**: Le manager intègre désormais des méthodes `saveSessions` et `loadSessions` pour gérer la persistance dans le `localStorage`. Les objets partenaires sont stockés par ID pour alléger la sauvegarde et "réhydratés" au chargement.

- **`webapp/js/managers/TourManager.js`**: Refactorisation majeure pour gérer un état de sessions de tours multiples (`StateStore.state.tours`) au lieu d'un seul. Toutes les méthodes opèrent désormais sur la session active.
- **`webapp/js/components/TourTab.js`**: Création d'un nouveau composant qui gère l'interface à onglets verticaux. Il est responsable du rendu des onglets, du contenu de la session active et de la gestion des événements de navigation entre les onglets.

- **`webapp/js/components/ProspectsTab.js`**: Le composant gérant l'onglet des prospects intègre désormais un bouton d'action "Export to Tour" et la logique événementielle associée pour initier le transfert.
- **`webapp/js/managers/TourManager.js`**: Enrichissement du manager avec une nouvelle méthode `startTourFromProspect` qui orchestre la réinitialisation de la session de tour, le pré-remplissage des données et l'activation de l'onglet de création de tour.

### 🎨 Frontend
- **`webapp/assets/`**: Ajout des différents formats d'icônes (`logo tat coloured.ico`, `logo_tat_coloured.icns`, `logo_tat_coloured.png`).
- **`webapp/js/services/DocumentEditorService.js`**: Création d'un nouveau service dédié qui encapsule toute la logique d'initialisation, d'affichage et de destruction de l'éditeur TinyMCE, le rendant réutilisable.
- **`webapp/js/managers/TourManager.js`**: La modale d'aperçu (`_showPreviewModal`) a été enrichie avec un bouton "Éditer le devis". Ce bouton appelle le `DocumentEditorService` avec le HTML du devis et définit une fonction de rappel (`onSave`) pour envoyer le contenu modifié au backend.
- **`webapp/js/managers/TourManager.js`**: La méthode `_executeFinalSave` a été mise à jour pour envoyer l'objet de données complet du tour (`fullTourData`) au backend, garantissant que toutes les informations nécessaires à la sauvegarde en base de données sont transmises.
- **`webapp/index.html`**: Ajout de la bibliothèque TinyMCE via CDN et inclusion du nouveau `DocumentEditorService.js`.
- **`webapp/js/components/calendarTab.js`**: Création et enrichissement progressif du composant gérant l'onglet calendrier, incluant l'intégration de FullCalendar, la logique de filtrage, les modales et les actions utilisateur.
- **`webapp/index.html`**: Ajout de la bibliothèque FullCalendar via CDN et du nouvel onglet "Calendrier" dans la barre de navigation.

### 🛠️ Outils & Développement
- **Guide de Style Visuel**: Création d'un script de référence (`scripts/visual_redesign_reference.py`) pour les futurs standards UI/UX.
- **Référence "Glassmorphism"**: Le script lance une page HTML (`visual_reference.html`) qui sert de guide de style interactif, illustrant les principes du design "Glassmorphism" qui sera adopté dans les prochaines versions.

---

## [V3.0.14] - 2026-07-29 : Module RH - Rémunération & Commissions

### ✨ Fonctionnalités
- **Enrichissement Fiche Employé**: Ajout de champs RH critiques dans le formulaire de l'employé :
    - **Pays & Devise** : Le pays de l'employé détermine désormais les devises salariales possibles, rendant le formulaire plus intelligent.
    - **Date d'embauche** et **Date de naissance**.
    - **Numéro de Sécurité Sociale** avec chiffrement de bout en bout.
    - **Commission de Vente (%)** : Ajout d'un champ dédié dans la section Rémunération, modifiable par les profils autorisés.
- **Gestion des Données Sensibles**:
    - **Contrôle d'accès par rôle** : Seuls les profils `Company` et `Admin` peuvent voir et modifier les nouvelles données RH (pays, devise, dates). Les employés standards ne voient pas ces champs, même sur leur propre profil.
    - **Indicateur Visuel Interactif** : Le badge "Données sensibles" est désormais cliquable, permettant de révéler/masquer les informations RH à la demande pour une interface plus épurée.
    - **Journalisation d'Audit** : La consultation des données sensibles par un manager est maintenant enregistrée dans le journal d'audit, assurant une traçabilité complète de l'accès à l'information.
- **Aide Contextuelle à la Rémunération** : Un bouton "Consulter la source légale" apparaît désormais dynamiquement sous le champ "Pays" dans le formulaire de l'employé, offrant un lien direct vers l'autorité fiscale du pays concerné.

### 🏗️ Architecture & Backend
- **`core/encryption_service.py`**: Introduction d'un service dédié au chiffrement/déchiffrement des données sensibles (ex: N° de sécurité sociale) en utilisant `cryptography.fernet`.
- **`core/user_management_service.py`**: La méthode `update_user` a été renforcée pour filtrer les champs sensibles et chiffrer le `national_number` avant de le sauvegarder.
- **`infra/webapp/handlers/auth_handler.py`**: Ajout d'un endpoint `log_sensitive_data_view` pour la journalisation d'audit. Le handler gère aussi le déchiffrement des données pour l'affichage.
- **`datas/database_manager.py`**: Le schéma de la table `users` a été mis à jour pour inclure les colonnes `country_code`, `hire_date`, `hourly_wage`, `is_wage_locked` et `sales_commission_pct`.
- **`assets/config/legal_info_sources.json`**: Création et remplissage d'un référentiel structuré par continent pour les sources d'informations légales et fiscales des principaux pays (Europe, Amériques, Asie, Océanie).
- **`core/legal_info_service.py`**: Création d'un service dédié pour lire le référentiel `legal_info_sources.json` et fournir les informations pour un pays donné.

### 🎨 Frontend
- **`webapp/js/components/StaffDetail.js`**:
    - La vue détaillée affiche désormais les informations RH conditionnellement au rôle de l'utilisateur.
    - Le badge "Données sensibles" est maintenant interactif, masque les informations par défaut, et déclenche un événement d'audit lors de la consultation.
- **`webapp/js/services/TemplateService.js`**:
    - Le formulaire `staffForm` génère dynamiquement les champs RH (y compris la commission) uniquement pour les utilisateurs autorisés, en se basant sur le `StateStore`.
- **`webapp/js/components/staffTab.js`**:
    - La liste du personnel (`_generateRow`) affiche le badge "Données sensibles" pour une identification rapide.
    - La logique de sauvegarde (`editMember`) a été mise à jour pour inclure les nouvelles données de rémunération et de commission.
    - Le formulaire d'édition (`editMember`) appelle désormais le backend pour afficher le lien légal contextuel lors du changement de pays.

## [V3.0.13] - 2026-07-28 : Exports Flexibles & Robustesse

### ✨ Fonctionnalités
- **Export de Logs Multi-formats**: Dans la vue détaillée "Worksheet" d'un employé, le bouton d'exportation propose désormais plusieurs formats (CSV, JSON, Markdown) via un menu déroulant, offrant plus de flexibilité pour l'analyse des données d'audit.

### 🏗️ Architecture & Frontend
- **`webapp/js/components/staffTab.js`**:
    - Ajout des méthodes `exportLogs`, `_logsToCSV`, `_logsToJSON`, `_logsToMarkdown` pour gérer la conversion des données et le dialogue de sauvegarde de fichier.
    - La méthode `showUserWorksheets` intègre désormais un menu déroulant pour le choix du format d'export.
    - La gestion des événements du menu (`bindExportMenu`) a été simplifiée pour plus de clarté.
- **`webapp/js/managers/TourManager.js`**:
    - La méthode `finalizeTour` a été rendue plus robuste en améliorant la gestion des erreurs lors de la génération de l'aperçu PDF et en s'assurant que le statut de l'application est correctement réinitialisé même en cas d'échec.
    - L'aperçu de la facture transmet désormais les dates du tour au backend pour une génération plus précise.

---

## [V3.0.12] - 2026-07-27 : Stabilisation Post-Basculement

### 🐛 Corrections & Améliorations
- **`datas/database_manager.py`**: Correction d'une erreur critique (`NameError: name 'cursor' is not defined`) dans la fonction `initialize_db` qui empêchait la création correcte des tables et faisait échouer le basculement de la base de données.
- **Minuteur de Session**: Rétablissement du minuteur de session qui ne se déclenchait plus après le clic sur "Démarrer la session".

### 🏗️ Architecture & Frontend
- **`webapp/js/components/sessionWidget.js`**: Création d'un nouveau composant dédié pour isoler la logique du widget de session (bouton et minuteur).
- **`webapp/js/components/dashboardTab.js`**: Le composant du tableau de bord a été nettoyé et délègue maintenant l'affichage et la gestion du widget de session au nouveau `SessionWidget`.
- **Correction d'appel `onclick`**: L'appel de la fonction `startWorkSession` a été corrigé pour pointer vers `SessionWidget` au lieu de l'ancien `SessionManager`.

### 📚 Documentation
- **`docs/GUIDE_UTILISATEUR.md`**: Mise à jour du guide pour refléter le nouveau fonctionnement du démarrage de l'application et le rôle du bouton "Démarrer la session".

---

## [V3.0.11] - 2026-07-27 : Démarrage Robuste (Objectif 60)

### ✨ Fonctionnalités
- **Démarrage Isolé (`init.db`)**: L'application démarre désormais sur une base de données modèle (`init.db`) vierge et versionnée, garantissant un lancement sans erreur même si `tatbooker.db` est corrompue ou absente.
- **Basculement Actif de Base de Données**: La connexion à la base de données de travail (`tatbooker.db`) est déclenchée explicitement par l'utilisateur via le bouton "Démarrer la session" sur le tableau de bord.
- **Test d'Intégrité au Basculement**: Un test de santé est effectué sur `tatbooker.db` lors du basculement, permettant de détecter et de signaler les bases de données corrompues sans crasher l'application.

### 🏗️ Architecture & Backend
- **`scripts/create_init_db.py`**: Création d'un script dédié pour générer le fichier `init.db` avec le schéma de base et le compte administrateur par défaut. Ce script utilise la nouvelle méthode de basculement.
- **`datas/database_manager.py`**:
    - Refactorisation majeure pour une gestion plus robuste des connexions et du basculement.
    - Implémentation de `DatabaseFactory.switch_database()` pour changer dynamiquement la source de données (de `init.db` à `tatbooker.db`).
    - La configuration par défaut (`DbConfig`) pointe désormais vers `assets/db/init.db` au démarrage de l'application.
    - Gestion thread-safe des connexions SQLite via `threading.local` et `threading.RLock`.
- **`infra/webapp/handlers/dashboard_handler.py`**: Ajout de la méthode `start_work_session` qui orchestre le basculement de la base de données et gère les succès/échecs.
- **`main_webapp.py`**: Correction de l'instanciation du `DashboardHandler` pour lui passer les dépendances nécessaires.

### 🎨 Frontend
- **`webapp/js/components/dashboardTab.js`**: Le bouton "Démarrer la session" appelle désormais l'endpoint `dashboard.start_work_session` et gère l'affichage des messages de succès/erreur, ainsi que le rafraîchissement des statistiques.
- **Gestion des Erreurs UI**: Affichage de messages clairs en cas d'échec du chargement des statistiques ou du basculement de la base de données.

---

## [V3.0.10] - 2026-07-27 : Dilemmito, c'est un genre de petit dilemme

### ✨ Fonctionnalités
- **Onglet "Base de Données"**: Création d'un nouvel onglet dédié à la maintenance et à la consultation de la base de données, accessible au profil `Company`.
- **Console SQL (Lecture Seule)**: Intégration d'une console dans le nouvel onglet, permettant d'exécuter des requêtes `SELECT` pour visionner les données brutes des tables.
- **Historique des Requêtes**: La console sauvegarde automatiquement les 5 dernières requêtes exécutées dans le `localStorage` du navigateur, permettant de les réutiliser facilement.

### 🏗️ Architecture & Backend
- **`infra/webapp/handlers/database_handler.py`**: Création d'un nouveau handler pour exposer les fonctionnalités de la base de données à l'interface.
- **Endpoint `execute_sql`**: Ajout d'un endpoint sécurisé qui n'autorise que les requêtes `SELECT` côté serveur et retourne les résultats au format JSON.

### 🎨 Frontend
- **`webapp/js/components/databaseTab.js`**: Création du composant qui gère l'affichage de l'onglet, des cartes de statistiques, des boutons de maintenance et de la nouvelle console SQL.
- **`renderResultsTable()`**: Implémentation d'une fonction pour générer dynamiquement un tableau HTML à partir des résultats de la requête.
- **Gestion de l'historique**: Ajout des fonctions `updateHistory`, `renderHistory` et `useHistoryItem` pour gérer la persistance et l'affichage de l'historique des requêtes.

---

## [V3.0.9] - 2026-07-26 : Résilience & Personnalisation (aka Le dilemito, un genre de ptit dilemme)

### ✨ Fonctionnalités
- **Gestion des Templates Personnalisés**: Une nouvelle section dans les "Paramètres" permet aux utilisateurs d'importer, créer, éditer et supprimer leurs propres templates (HTML, Markdown) pour la génération de documents.
- **Héritage de Templates (Surcharge)**: Le moteur de rendu supporte désormais un système à deux niveaux. Les templates utilisateur peuvent hériter des templates de base de l'application, permettant une personnalisation avancée des devis et autres documents sans modifier les fichiers système.
- **Éditeur de Template en Ligne**: Un éditeur de texte simple est intégré dans une fenêtre modale pour créer ou modifier directement le code des templates.
- **Accès au Guide Utilisateur**: Ajout de boutons dans les paramètres pour consulter directement le guide utilisateur ou l'exporter au format PDF.
- **Mode de Démarrage Sécurisé (Safe Mode)**: Pour garantir la robustesse de l'application, un mode de démarrage dégradé a été implémenté. Il peut être déclenché manuellement (via l'argument `--safe-mode`) ou automatiquement après plusieurs échecs de démarrage consécutifs, en ne chargeant que les services essentiels.
- **Sauvegarde Automatique de Session**: L'application sauvegarde désormais périodiquement l'état de l'interface dans un dossier temporaire (`.temp/`) pour prévenir la perte de travail. La fonctionnalité est activable et configurable (fréquence) dans les paramètres.

### 🏗️ Architecture & Backend
- **`core/billing_service.py`**: Le service de facturation a été refactorisé pour utiliser un `ChoiceLoader` de Jinja2, qui cherche les templates d'abord dans le dossier utilisateur (`data/templates/`) puis dans le dossier système (`assets/templates/`).
- **`core/session_state_service.py`**: Le service a été adapté pour permettre la sauvegarde dans des sous-dossiers spécifiques (ex: `.temp`).
- **`infra/webapp/handlers/system_handler.py`**: Création d'un nouveau handler pour centraliser les actions système :
    - Gestion du CRUD (Créer, Lire, Mettre à jour, Supprimer) pour les templates utilisateur.
    - Logique pour ouvrir le guide utilisateur localement et le convertir en PDF à la volée.
- **`infra/webapp/handlers/session_handler.py`**: Ajout d'un nouvel endpoint `auto_save_state` pour gérer les sauvegardes automatiques initiées par le frontend.
- **`infra/crash_manager.py`**: Création d'un nouveau service pour suivre les échecs de démarrage critiques (`crash_counter.json`) et décider si un démarrage en mode sans échec est nécessaire.
- **`main_webapp.py`**: Le point d'entrée de l'application gère désormais la détection des arguments de lancement et la capture des exceptions fatales pour enregistrer les crashs.
- **`infra/application_initializer.py`**: La méthode `startup` accepte maintenant un drapeau `safe_mode` pour ne charger que les services essentiels en cas de besoin.

### 🎨 Frontend
- **`webapp/js/components/maintenanceTab.js`**: Création du composant pour l'interface du mode sans échec.
- **`webapp/js/managers/autoBackupManager.js`**: Création d'un nouveau manager pour orchestrer la sauvegarde automatique périodique (`setInterval`).
- **`webapp/js/components/settingsTab.js`**: Ajout de deux nouvelles sections repliables : "Aide & Support" et "Gestion des Templates", avec les interfaces correspondantes pour lister, importer et éditer les templates.
- **`webapp/js/components/settingsTab.js`**: Ajout des contrôles (activation, intervalle) pour la sauvegarde automatique dans la section "Session".
- **`webapp/js/main_app.js`**: Le manager de sauvegarde automatique est désormais démarré après une connexion réussie.

---

## [V3.0.8] - 2026-07-25 : Exports Flexibles & Dashboard Dynamique

### ✨ Fonctionnalités
- **Export de Logs Multi-formats**: Dans la modale "Historique des sessions", le bouton d'exportation propose désormais plusieurs formats (CSV, JSON, Markdown) via un menu déroulant, offrant plus de flexibilité pour l'analyse des données.
- **Dashboard Dynamique**: Ajout d'une nouvelle carte statistique sur le tableau de bord affichant le nom et la date d'ajout du dernier partenaire enregistré, offrant une meilleure visibilité sur l'activité récente.

### 🏗️ Architecture & Backend
- **`datas/database_manager.py`**:
    - Harmonisation complète du schéma de la table `partenaires` en y intégrant les colonnes de traçabilité (`created_at`, `updated_at`, `deleted_at`), légales (`nom_gerant`, `numero_tva`), bancaires (`iban`, `swift_bic`) et métier (`logo_url`, `volume_booke`).
    - Standardisation des tables `prospects` et `disponibilites` avec l'ajout des colonnes de timestamp.
    - Centralisation de la création de la table `prospects` pour une meilleure cohérence.
- **`datas/partner_service.py`**: Création de la méthode `get_last_added_partner()` pour récupérer efficacement le dernier partenaire ajouté.
- **`infra/webapp/handlers/dashboard_handler.py`**: Le handler du dashboard inclut désormais les informations du dernier partenaire dans les statistiques envoyées au frontend.

### 🎨 Frontend
- **`webapp/js/components/settingsTab.js`**: Implémentation du menu déroulant pour l'exportation des logs et des fonctions de conversion de données côté client.
- **`webapp/js/components/dashboardTab.js`**: Ajout d'une nouvelle carte "Dernier Partenaire Ajouté" et de la logique d'affichage correspondante.

### 🧹 Nettoyage
- Suppression des scripts de migration (`V3_0_8_...`) et du fichier de référence `structure_de_base_de_données.sql`, devenus obsolètes suite à l'intégration directe des schémas dans `database_manager.py`.

---

## [V3.0.7] - 2026-07-24 : Contrôle Granulaire de la Journalisation des Employés

### ✨ Fonctionnalités
- **Contrôle de Journalisation** : Les managers (`Company`) peuvent désormais définir un niveau de journalisation ("Réduit" ou "Complet") pour chaque employé individuellement depuis l'onglet "Personnel".
- **Gouvernance & Confidentialité** : Permet un équilibre entre la supervision nécessaire pour la sécurité et le support, et le respect de la confidentialité des employés en réduisant la collecte de données.

### 🏗️ Architecture & Backend
- **`infra/activity_service.py`**: La fonction `record_activity` filtre désormais les logs de niveau `INFO` pour les employés, en se basant sur leur paramètre `log_level`. Les actions `CRITICAL` sont toujours enregistrées.
- **`datas/settings_service.py`**: La logique d'héritage a été étendue pour permettre un paramètre `log_level` spécifique à un employé, avec un repli sur le paramètre global de l'entreprise.
- **`datas/database_manager.py`**: La table `audit_trail` a été mise à jour avec une colonne `level` pour stocker la criticité de chaque action.

### 🎨 Frontend
- **`webapp/js/components/staffTab.js`**: Ajout d'une colonne "Niveau de Journalisation" avec un menu déroulant pour chaque employé, permettant une configuration directe et un retour visuel de la sauvegarde.

### 📚 Documentation
- **`docs/GUIDE_UTILISATEUR.md`**: Ajout de sections détaillées sur le contrôle de la journalisation des employés, les différents lieux de stockage des logs (audit, technique, session) et les méthodes pour consulter le journal d'audit depuis l'interface.

### � Pilotage
- **`_ECOSYSTEM/roadmap.md`**: Création de l'Objectif 55 pour suivre l'amélioration de l'ergonomie de cette fonctionnalité (infobulles, guide utilisateur).

---

## [V3.0.6] - 2026-07-23 : Fiche Employé Détaillée & Authentification par ID

### ✨ Fonctionnalités
- **Fiche Détaillée du Personnel** :
    - Création d'une vue détaillée (`StaffDetail.js`) accessible depuis la liste du personnel, affichant toutes les informations (photo, nom complet, poste, contacts).
    - Le formulaire de création/édition a été enrichi avec les nouveaux champs (nom complet, téléphone, poste).
    - Le grand sage en haut de Wu-Tang méditait lorsque l'un des disciples interrompit sa sieste. Affolé, haletant, le disciple s'agenouilla et mit front à terre pour implorer le grand sage de l'aider: "- Grand maître, jean-mi Tcheung s'est coincé les klaouis dans la cuiseuse de riz"
- **Gestion de l'ID Employé** :
    - Ajout d'un bouton "Générer" sur la fiche détaillée, réservé au rôle "Company", pour créer un ID Employé unique (`EMP-XXXXXX`).
    - Ajout d'un bouton "Copier" à côté de l'ID Employé (dans la liste et la fiche détaillée) pour une utilisation rapide.
- **Authentification Flexible** :
    - La page de connexion (`splash.js`) accepte désormais le `username` ou l'**ID Employé** comme identifiant pour se connecter.

### 🏗️ Architecture & Backend
- **`core/services/user_service.py`** :
    - Création du service pour centraliser la logique métier des utilisateurs.
    - Ajout de `get_user_by_identifier` pour rechercher un utilisateur par login ou ID Employé.
    - Ajout de `generate_and_set_employee_id` pour créer et assigner un ID unique de manière sécurisée.
- **`infra/webapp/handlers/auth_handler.py`** :
    - La méthode `login` a été mise à jour pour utiliser `get_user_by_identifier`, permettant la connexion flexible.
    - Nouvel endpoint `generate_employee_id` pour exposer la fonctionnalité de génération d'ID au frontend.
- **`webapp/js/components/StaffDetail.js`** : Création d'un nouveau composant dédié à l'affichage de la fiche détaillée du personnel.

---

## [V3.0.5] - 2026-07-22 : Journalisation des Actions de Session (Backend)

### ✨ Fonctionnalités
- **Journalisation des Actions** :
    - Le `SessionStateService` a été étendu pour gérer une liste d'actions (`session_actions`) en mémoire pour chaque utilisateur.
    - Une nouvelle méthode `record_action` a été ajoutée pour permettre d'enregistrer une action (type, détails, timestamp) durant la session active.
    - Lors de la sauvegarde de la session (`save_state`), la liste complète des actions est écrite dans le fichier de session JSON, en plus de l'état de l'interface.

### 🏗️ Architecture & Backend
- **`core/session_state_service.py`** : Ajout de la logique de gestion du journal d'actions (initialisation, enregistrement, sauvegarde).
- **`infra/webapp/handlers/session_handler.py`** : Exposition d'un nouvel endpoint `record_action` pour permettre au frontend de notifier le backend des actions utilisateur en temps réel.

---

## [V3.0.4] - 2026-07-21 : Standardisation des Formulaires & Corrections UI

### ✨ Fonctionnalités
- **Standardisation des Formulaires** :
    - Le formulaire d'ajout de **prospect** a été entièrement revu pour correspondre au design du formulaire partenaire, offrant une interface plus riche et cohérente.
    - Le formulaire d'ajout de **membre du personnel** a également été standardisé, améliorant l'ergonomie et la maintenance.

### 🐛 Corrections & Améliorations UX
- **Correction des Erreurs de Démarrage** : Résolution de plusieurs erreurs `is not a function` en implémentant les méthodes manquantes (`staffTabContent`, `badge`, `showFormModal`) dans `TemplateService.js`.
- **Correction Fiche Partenaire** : Rétablissement de l'affichage de la modale de détail des partenaires qui ne s'ouvrait plus suite à des incohérences dans `PartnersTab.js`.
- **Cohérence des Modales** : Uniformisation de l'appel et de la gestion des modales de formulaire à travers l'application.

---

## [V3.0.3] - 2026-07-21 : Refonte Fiche & Formulaire Partenaire

### ✨ Fonctionnalités
- **Fiche Partenaire (Modale)** :
    - Refonte visuelle complète avec une mise en page en deux colonnes : image du partenaire à gauche, informations détaillées à droite.
    - Ajout d'un emplacement pour l'image du partenaire, avec une image par défaut si aucune n'est fournie.
    - Affichage des nouvelles informations : contact, gérant, TVA, IBAN et SWIFT.
    - Ajout de boutons "Copier" pour l'IBAN et le SWIFT/BIC pour faciliter les transactions.
- **Formulaire d'Édition Partenaire** :
    - Refonte de l'interface avec une disposition en deux colonnes pour une meilleure organisation.
    - Ajout de nombreux champs : URL de l'image, personne de contact, email, téléphone, nom du gérant, N° TVA, IBAN, SWIFT/BIC, et service de calendrier.
    - Le bouton "Éditer" sur la fiche partenaire n'est visible que pour le profil "Company".
- **Upload d'Image** :
    - Implémentation complète (frontend et backend) de la fonctionnalité d'upload d'image.
    - Un bouton "Changer l'image" dans le formulaire ouvre une boîte de dialogue pour sélectionner un fichier.
    - L'image est copiée dans le dossier `assets/uploads/partners` et son chemin est sauvegardé.

### 🐛 Corrections & Améliorations UX
- **Validation IBAN** : Ajout d'une validation en temps réel du format IBAN dans le formulaire, avec un retour visuel (bordure verte/rouge).
- **Confirmation de Sauvegarde** : Un message de confirmation ("toast") est désormais affiché après chaque sauvegarde réussie d'un partenaire.

## [V3.0.2] - 2026-07-20 : Journalisation Détaillée & Améliorations UX

### ✨ Fonctionnalités
- **Journal d'Actions de Session** :
    - Mise en place d'un système qui enregistre les actions clés de l'utilisateur durant une session (consultation de partenaire, ajout/conversion de prospect).
    - Les actions sont collectées en temps réel et sauvegardées à la fin de la session.
- **Consultation Détaillée** :
    - La modale "Historique des sessions" affiche désormais une icône pour déplier le détail des actions de chaque session.
    - Les actions sont présentées dans un tableau clair avec heure, type d'action et détails.
- **Export CSV Enrichi** :
    - Le nom du fichier d'export CSV suit maintenant le format `[Utilisateur]-WorkSheet-[Date]-[Heure].csv`.
    - L'export inclut désormais toutes les actions détaillées enregistrées.

### 🐛 Corrections & Améliorations UX
- **Icône de détail (Partenaires)** : Remplacement de l'icône survolée par une icône de détail (`<i class="fas fa-search-plus"></i>`) fixe et toujours visible dans la première colonne du tableau des partenaires, pour une meilleure découvrabilité et cohérence avec les autres vues.

---

## [V3.0.1] - 2026-07-20 : Amélioration de la Gestion de Session

### ✨ Fonctionnalités
- **Historique des Sessions** :
    - Ajout d'un bouton "Consulter" dans les paramètres (`SettingsTab`) pour afficher l'historique des sessions de travail dans une modale.
    - Les logs sont stockés de manière sécurisée sur le serveur et présentés en lecture seule pour garantir leur intégrité.
    - Ajout d'un bouton "Exporter en CSV" dans la modale, qui génère un fichier protégé côté serveur.
    - Pour les administrateurs, la vue de l'historique et l'export CSV incluent une colonne "Utilisateur" pour une supervision complète.
- **Persistance d'État Étendue** :
    - L'état du filtre de recherche de l'onglet "Partenaires" est désormais sauvegardé lors de la fin d'une session et restauré automatiquement au redémarrage.

### 🐛 Corrections & Améliorations UX
- **Compteur de Travail (Dashboard)** : Correction du bouton "Terminer la session" qui devenait non cliquable. Il se réinitialise maintenant correctement en "Démarrer la session", permettant d'enchaîner plusieurs sessions de travail de manière fluide.

---

## [V3.00] - 2026-07-19 : Stabilisation Démarrage & Authentification Web (Session Amazon Q)


### 🐛 Corrections Critiques
- **main_webapp.py** : Suppression de l'import `WebApi` inexistant et de toutes les références à l'ancienne architecture (`AppController` couplé à `WebApi`). Réécriture propre du point d'entrée autour de `AppController` + `Bridge`.
- **main_webapp.py** : `js_api` désormais passé directement dans `create_window()` — obligatoire dans pywebview 6.x pour que le bridge soit exposé au JS. L'assignation post-création (`window.js_api = ...`) ne fonctionnait pas.
- **main_webapp.py** : Ajout du `title` manquant dans `create_window()` (argument positionnel obligatoire).
- **bridge.py** : Ajout de la méthode `register_handler()` manquante. Ajout des méthodes directes `login()`, `getCurrentUser()`, `is_backend_ready()`, `getSetting()` pour les appels directs du splash via `window.pywebview.api`.
- **bridge.py** : Logique d'appel intelligente dans `execute()` — unpacking kwargs si le payload est un dict, fallback positionnel en cas de `TypeError`.
- **base_controller.py** : `self._ui` résolu via `getattr(ui_orchestrator, 'ui', ui_orchestrator)` pour accepter un `WebUIDelegate` direct ou un orchestrateur avec `.ui`.
- **app_controller.py** : Enregistrement du module `settings_service` dans le `ServiceLocator` — requis par `NotificationService` au démarrage.
- **system_service.py** : Ajout de la méthode `get_root_dir()` manquante, appelée par `SessionStateService`.
- **validation_service.py** : Ajout du paramètre `url` à `_fetch_json_from_url()` — la fonction était définie sans argument mais appelée avec une URL.
- **AuthManager.js** : Protection de `bindEvents()` contre les éléments DOM manquants (`#remember-me-v`, `#toggle-password`, `#forgot-password-btn`) — crash silencieux qui bloquait le login.
- **api.js** : Condition de readiness changée de `getCurrentUser` vers `execute` (plus fiable). Délai de 200ms avant le premier poll pour laisser le proxy pywebview se résoudre.
- **splash.js** : Appel login robuste avec fallback `execute('auth', 'login', ...)` si `api.login()` échoue. Protection de `updateVersion()` contre un bridge non encore disponible.

### 🏗️ Architecture & Handlers
- **main_webapp.py** : Enregistrement de `AuthHandler`, `SettingsHandler`, `DashboardHandler`, `PartnerHandler`, `ProspectHandler`, `TourHandler` dans le bridge avec `SessionManager`, `WindowManager` et `AvailabilityService`.
- **prospect_handler.py** : Réécriture complète — ajout des méthodes `get_prospects()`, `update_status()`, `convert_to_partner()`, `add_prospect()` manquantes. Suppression de la dépendance à `BaseController`.
- **dashboard_handler.py** : Renommage `get_dashboard_stats()` → `get_stats()` pour correspondre à l'appel JS `dashboard.get_stats`.
- **settings_handler.py** : Correction de la résolution du `user_id` — les catégories `Company` et `Editor` utilisent toujours `user_id=0`, `Employee` utilise la session courante. Corrige le retour `null` de tous les settings.

### 📋 Résultat
- Démarrage sans erreur bloquante.
- Authentification fonctionnelle (login/password via splash).
- Tous les onglets chargent leurs données : Partenaires (15), Prospects, Tour, Carte, Paramètres, Staff.
- Dashboard affiche les vraies statistiques.
- Settings correctement peuplés depuis la base.

---

## [V2.99] - 2026-06-29 : Gestion de Session Persistante (Objectif 70)

### ✨ Fonctionnalités
- **Gestion de Session (Dashboard)** : Ajout d'un widget de session en bas à gauche du tableau de bord.
    - **Bouton de Session** : Un bouton "Démarrer la session" qui devient "Terminer la session" une fois la session active.
    - **Minuteur de Session** : Un chronomètre affiche la durée de la session de travail en temps réel. Il se déclenche à la première action de l'utilisateur (clic, touche) ou manuellement.
    - **Sauvegarde d'État** : Le clic sur "Terminer la session" sauvegarde l'état de l'interface (onglet actif) dans un fichier de session propre à l'utilisateur via `DashboardHandler`.
    - **Bouton Quitter** : Un bouton "QUITTER" apparaît après une sauvegarde réussie, permettant de fermer l'application proprement.
- **Restauration de Session (Login)** : Au moment de la connexion, si un état de session précédent est trouvé, l'application restaure automatiquement l'onglet qui était actif et relance le minuteur.

### 🏗️ Architecture & Backend
- **DashboardHandler (Infra)** : Création du handler pour gérer les appels API liés au dashboard, notamment `end_session` pour la sauvegarde.
- **API Bridge (Infra)** : Exposition d'une nouvelle méthode `system.exit_app` pour permettre au frontend de déclencher la fermeture de l'application.
- **Auth (Frontend)** : La fonction `onLoginSuccess` dans `main_app.js` gère désormais la logique de restauration de session en se basant sur les données retournées par le backend.

# Journal Historique - TATBooker

## [V2.98] - 2026-06-28 : Stabilisation Démarrage & Corrections Runtime

### 🐛 Corrections Critiques
- **BillingService (Core)** : Résolution du `ModuleNotFoundError: No module named 'weasyprint'` qui bloquait le démarrage. Import de WeasyPrint rendu **paresseux** (lazy import au moment de la génération PDF, pas au chargement du module). Le service démarre sans les bibliothèques système GTK/Pango.
- **BillingService (Core)** : Correction de la signature du constructeur — accepte désormais un `ServiceLocator`, un `Path`, ou rien (résolution automatique du dossier `assets/templates`).
- **WindowManager (Infra)** : Résolution du `'bool' object is not callable` au moment de la transition login → fenêtre principale. `window.focus` est un **attribut bool** dans cette version de pywebview, pas une méthode callable. Suppression de l'appel `main_window.focus()` au profit de `bring_to_front()` si disponible.
- **require_permission (BaseController)** : Résolution de `Contexte d'exécution invalide pour AppController`. Le décorateur cherchait `_ui.current_user_role` sur `WebUIDelegate` qui ne possède pas cet attribut. Ajout d'un **fallback sur le `SessionManager` singleton** pour résoudre le rôle et l'ID utilisateur quand `_ui` ne les expose pas directement.

### 🏗️ Architecture
- **require_permission** : Le décorateur est désormais compatible avec `AppController` (pas de `_ui_orchestrator`) — l'accès refusé ne génère pas de feedback UI dans ce cas, il log simplement.
- **BillingService** : Ajout de `_check_weasyprint()` pour une détection unique et mise en cache de la disponibilité de WeasyPrint.

### 📦 Dépendances
- Installation de `weasyprint==69.0` et ses dépendances (`pydyf`, `tinyhtml5`, `tinycss2`, `cssselect2`, `Pyphen`, `brotli`, `zopfli`). Note : la génération PDF reste **désactivée** tant que GTK/Pango ne sont pas installés sur le système Windows.

---

## [V2.95] - 2026-06-01 : Consolidation Technique & Nettoyage Dette

## [V2.97] - 2026-06-01 : Clôture Objectif 64 (Phase 10)

### 🏗️ Architecture & Refactorisation
- **Objectif 64 (Phase 1)** : Création de `infra/webapp/session_manager.py`. Implémentation d'un Singleton thread-safe avec `threading.RLock` pour centraliser l'état utilisateur et sécuriser les accès concurrents depuis le bridge.
- **Objectif 64 (Phase 2)** : Création de `infra/webapp/ui_delegate.py`. Isolation des interactions UI (toasts, barres d'état, dialogues natifs) pour découpler le bridge de l'implémentation technique de la Webview.
- **Objectif 64 (Phase 2 suite)** : Création de `infra/webapp/window_manager.py`. Isolation de la gestion des fenêtres (Splash, Login, Main) et des transitions post-authentification. Migration de la logique d'affichage et de masquage vers le délégué.
- **Objectif 64 (Phase 3)** : Création de `infra/webapp/handlers/auth_handler.py`. Migration de la logique de login, logout et récupération de session. Début du dégraissage de `main_webapp.py`.
- **Objectif 64 (Phase 4)** : Création de `infra/webapp/handlers/settings_handler.py`. Migration de l'intégralité de la gestion des paramètres (lecture, sauvegarde, thèmes, purges RGPD). Intégration de la validation des permissions pour la catégorie Company.
- **Objectif 64 (Phase 5)** : Création de `infra/webapp/handlers/partner_handler.py`. Migration de la logique métier des partenaires : CRUD, favoris, import de contrats et requêtes de disponibilité.
- **Objectif 64 (Phase 6)** : Création de `infra/webapp/handlers/prospect_handler.py`. Migration de la gestion CRM (Prospects) : récupération, ajout, mise à jour de statut et conversion en partenaire.
- **Objectif 64 (Phase 7)** : Création de `infra/webapp/handlers/tour_handler.py`. Migration de la logique du Tour Builder : conflits, aperçus devis, finalisation facture et négociations de prix.
- **Objectif 64 (Phase 8)** : Création de `infra/webapp/handlers/dashboard_handler.py`. Migration de la collecte des statistiques agrégées et préparation de l'intégration des flux d'activités.
- **Objectif 64 (Phase 9)** : Transformation de `WebApi` en routeur minimaliste. Purge des imports de services et implémentation de la méthode `execute` pour la distribution générique des appels vers les handlers spécialisés.
- **Objectif 64 (Phase 10)** : Nettoyage final des stubs (`getMapData`) et sécurisation de la méthode `handle_download_admin_guide` dans `AppController` via le système de permissions.
- **Traçabilité** : Intégration systématique de logs de débogage et de prints de contrôle dans le cycle de vie de la session et des interactions UI.
- **Schéma de flux** : alignement parfait avec la refacto en V2.97

### 📋 Pilotage & Roadmap
- **Consolidation Globale** : Migration intégrale des 52 points de l'inventaire temporaire vers la `roadmap.md` principale.
- **Structuration Expansion** : Définition des Objectifs 65 (Pipeline Leads), 66 (Workflow Multi-Session) et 67 (Design System & Polissage).
- **Nettoyage** : Archivage et obsolescence du fichier d'inventaire externe.

### 🏗️ Architecture & Core
- **Optimisation Architecture API (Obj 60)** : Extraction des mocks vers `api/mocks.js` et suppression de la logique pywebview obsolète dans `api.js` pour alléger le bridge.
- **Gestion de la Licence (Obj 61)** : Mise en place d'un système de gestion de licence pour contrôler l'accès aux fonctionnalités et le nombre d'utilisateurs (sièges).
    - **Backend**:
        - Création de `core/license_service.py` pour charger, valider (HMAC-SHA256) et interpréter le fichier `licence.txt`.
        - Création d'un endpoint `get_license_info` dans `auth_handler.py` pour exposer les détails de la licence.
        - Intégration de la vérification des quotas de sièges (`can_add_user`) dans `user_management_service.py`.
    - **Frontend (UI/UX)**:
        - Dans `webapp/js/components/settingsTab.js`, ajout d'une section "Licence & Facturation" qui affiche les informations de la licence.
    - **Outils & Scripts**:
        - Création d'un script `scripts/generate_license.py` pour générer de nouveaux fichiers `licence.txt` signés, avec des quotas et une date d'expiration personnalisables.
- **Sécurisation Console Diagnostic (Obj 61.1)** : Remplacement du mécanisme "Easter Egg" par un déclencheur plus formel et sécurisé pour la production.
- **Cleanup Login Service (Obj 62)** : Suppression définitive de `datas/login_service.py` pour éliminer toute confusion architecturale avec la couche infrastructure.
- **Unification Permission Services (Obj 63)** : Centralisation de la logique de permission vers `infra/permission_service.py` et suppression des matrices divergentes dans `core/`.
- **Validation Sécurité & Privacy (Obj 42)** : Finalisation du géo-gating RGPD (Europe/ZA), unification des tables utilisateurs et gestion de l'expiration des accès temporaires.

### 🎨 UI & UX
- **Retouches de Polissage (Obj 53)** : Vue grille par défaut, fenêtres de détail non-bloquantes (multi-fenêtrage), animations de statistiques et feedback "Remember Me".
- **Widgets Clearable (Obj 39)** : Implémentation des champs de saisie avec bouton d'effacement rapide et validation visuelle temps réel.

---

## [V2.92] - 2026-05-30 : Sprint Frontend - Nettoyage & Standardisation

## [V2.94] - 2026-05-31 : Stabilisation Dashboard & Synchronisation API Bridge

### 🐛 Corrections Critiques
- **DashboardTab (Component)** : Correction des erreurs de syntaxe fatales (`SyntaxError`) qui empêchaient le chargement de l'interface principale.
- **DashboardTab (Robustesse)** : Ajout d'une garde (`if (!stats)`) pour prévenir les erreurs de rendu si l'API retourne des données nulles ou incomplètes.
- **API Bridge (Frontend)** : Synchronisation des signatures d'appels API dans `webapp/api.js` pour `checkConflicts`, `getTourPreview`, `finalizeTour`, `showSaveFileDialog`, `importContractFile`, `getSecureDocument`.
- **API Bridge (Backend)** : Implémentation des méthodes manquantes dans `main_webapp.py` pour `checkConflicts`, `get_tour_preview`, `finalize_tour_and_invoice`, `show_save_file_dialog`, `import_contract_file`, `get_secure_document`.

### 📈 Améliorations
- **Performance** : Le Dashboard est désormais plus résilient aux latences ou erreurs du backend.

## [V2.93] - 2026-05-31 : Refactorisation TourManager & Délégation UI

### 🏗️ Architecture & SoC (Separation of Concerns)
- **TourManager** : Centralisation complète de la logique métier du tour. Migration des méthodes de vérification de disponibilité, de sélection de partenaires et de navigation d'étape.
- **TourTab (Component)** : Purge massive de la logique métier. Le composant se limite désormais au rendu HTML et délègue l'intégralité des interactions au `TourManager`.
- **Pattern Délégation** : Implémentation de la délégation d'événements dans `TourManager.bindTourEvents()` pour la sélection des tuiles partenaires, optimisant les performances et simplifiant le DOM.
- **Navigation** : Les boutons du stepper appellent désormais directement les méthodes de transition globale de `TourManager`.
- **Maintenance** : Mise à jour globale de la documentation technique, du guide utilisateur et de l'inventaire des licences pour refléter la version V2.93.

---

### 🎨 UI & UX (Standardisation V2.90)
- **Pattern d'Événements** : Migration des composants `PartnersTab`, `ProspectsTab` et `StaffTab` vers le pattern `bindEvents`. Suppression radicale des `onclick` inline au profit de `addEventListener`.
- **Consolidation CSS** : Fusion des styles GED et des modales génériques dans `webapp/styles.css`. Suppression des doublons dans `/css/` et `/js/services/`.
- **Vestiges** : Retrait définitif du sélecteur de thèmes rotatif (Knob) et suppression des fichiers `patterns.js` et `test_themes.html`.
- **Splash & Login** : Synchronisation des IDs HTML avec `splash.js` et robustification de la vérification du succès de connexion pour supporter les objets Mock.
- **Maintenance** : Création et routage du composant `MaintenanceTab` pour l'infrastructure d'Auto-Update.
- **StateStore** : Ajout du flag `authStatus` pour faciliter le débogage du tunnel d'authentification.

## [V2.91] - 2026-05-28 : Stabilisation Critique & Rétablissement de l'UI

### 🛠 Corrections Majeures (Rétablissement Fenêtre Principale)
- **UserService (Core)** : Correction de la `KeyError` sur la session (`id` -> `user_id`). C'était le bloqueur principal empêchant l'appel à `_build_main_interface`.
- **DatabaseManager (Datas)** : Correction du moteur de traduction PostgreSQL (`?` -> `%s`) et complétion du schéma des tables `users` et `partenaires` (colonnes de permissions et favoris manquantes).
- **PartnerService (Datas)** : Correction des erreurs de syntaxe SQL critiques dans les requêtes `INSERT` et `UPDATE`. Harmonisation de l'ordre des colonnes pour l'import CSV.
- **ActivityService (Infra)** : Passage de `record_activity` en mode **asynchrone**. Supprime les gels de l'interface causés par l'écriture en base de données sur le thread principal.
- **ApplicationInitializer (Infra)** : Enregistrement des services manquants (`user_service`, `tour`, `calendar`) dans le `ServiceLocator` pour éviter les exceptions au démarrage.
- **UIOrchestrator (Infra)** : Correction des appels de méthodes déléguées (`ask_save_as_file`, `ask_open_file`) et sécurisation des accès session via `getattr`.
- **UIService (Infra)** : Correction de la signature d'import CRM depuis la carte pour correspondre aux requis du `prospect_service`.

### 🏗 Architecture & Infrastructure
- **Pattern Strategy** : Sécurisation de la couche `datas` avec des null-guards et des try/except systématiques sur les opérations IO.
- **ConnectivityService** : Implémentation d'un cache d'état réseau pour supprimer le délai de 3s (timeout DNS) lors des appels UI.
- **ServiceLocator** : Ajout d'une journalisation explicite des enregistrements pour faciliter le diagnostic du bootstrapping.
- **AdminBackdoor** : Correction de la signature du mode Sudo et sécurisation de la restauration de session administrateur.
- **Integrations** : Sécurisation de `GoogleMapsService` et `GoogleCalendarService` contre les erreurs réseau et les données de notation manquantes.

### 🧹 Nettoyage & Dette Technique
- **Neutralisation de Tkinter** : Dépréciation de `CompanyProfileModal` pour éviter les conflits de boucles d'événements avec pywebview.
- **Standardisation des Logs** : Remplacement de 100% des `print` par `logger` dans les couches `core` et `infra` pour une intégration propre avec la console de diagnostic.
- **Sécurité (Debug)** : Retrait du mécanisme "Easter Egg" de la console de diagnostic (Objectif 61) en attente d'un trigger plus formel.
- **Planification API** : Lancement de l'Objectif 60 pour la refactorisation modulaire de `webapp/api.js`.
- **Dépollution** : Identification et mise au rebut des doublons `datas/login_service.py` et `integrations/calendar_service.py`.

### 📈 Optimisations
- **Caching** : Implémentation d'un cache mémoire dans `SettingsService` et `LicenseService` pour accélérer le chargement des préférences au boot.
- **PricingLogic** : Correction des imports et ajout de fallbacks robustes pour le calcul de la haute saison.
- **Maintenance** : Passage des purges de données (partenaires supprimés, UBO) en threads d'arrière-plan via `SystemService`.

---

## [V2.90] - 2026-05-20 : Architecture Lean & Splash/Auth V2
- **Migration SoC** : Séparation stricte entre `infra` (système), `core` (métier) et `datas` (persistance).
- **Nouveau Splashscreen** : Implémentation du timer de sécurité 6s et du moteur de progression fluide.


## [V2.90] - 2026-05-20 : Orchestration Lean & Robustesse UI
**Log Compression** :
- **Architecture Lean (Obj 59)** :
    - {Controller: Transformation d'AppController en pur orchestrateur}
    - {Convergence Web (Obj 57): Autonomie 100% Webview et pipeline de conversion Prospects}
    - {Services: Extraction massive vers +10 services via ServiceLocator}
    - {Security: Implémentation de `EncryptionService` (AES-128 Fernet) pour conformité UBO/RGPD} 
    - {Refacto-JS (Obj 58): Extraction massive de `app.js` vers managers spécialisés (Session, Theme, Tour, Auth, Settings)}
    - {Availability: Nouveau service `AvailabilityService` avec support mondial (Holidays/Working days via `workalendar`)}
    - {ServiceLocator: Centralisation et unification de l'accès aux services (pattern DI)}
    - {UIDelegate: Abstraction totale des interactions UI (Confirm, Notify, File Dialogs) pour compatibilité Web/Native}
    - {System: Migration de la validation OpenSSL vers `cryptography` native (Indépendance OS)}
    - {UI: Nouveau moteur de détection de conflits légaux et bouton de rafraîchissement synchrone dans la modale partenaire}
    - {Managers: Migration physique de tous les managers vers `webapp/js/managers/`}
    - {Splash: Orchestration du Splashscreen (6s timer, progression fluide, transition vers login)}
    - {Auth: Gestion du "Remember Me" (toggle UI, transmission backend, redirection directe si session active)}

## [V2.88-V2.89] - 2026-05-13 : Bugfix Session & Stabilité
**Log Compression** :
- **DB-Fix** : Correction du crash PostgreSQL au démarrage (Bypass automatique vers SQLite).
- **JS-Fix** : Résolution des `ReferenceError` via l'export global (`window.*`) des Managers et Tabs (Prospects, Partners, Modals).
- **Thread-Safety** : Généralisation de `run_on_main_thread` pour sécuriser les retours asynchrones vers l'UI.
- **Compatibility** : Correction des paramètres Pywebview (`private_storage_path`) et du formatage des devises dans le Dashboard.

## [V2.87] - 2026-05-07 : Améliorations Webapp & Industrialisation
**Log Compression** :
- **Webapp Core** :
    - `NotificationManager.js` pour les Toasts (remplace messagebox Tkinter).
    - `GlobalStore.js` pour la synchronisation d'état (thème, permissions, logs, updates).
    - `LogService.js` pour l'affichage des logs techniques dans l'UI.
    - `TemplateService.js` pour les templates HTML réutilisables et fragments (FormTab).
    - Refactorisation des composants JS en modules ES (`import/export`) et suppression des expositions globales.
    - Correction des erreurs de syntaxe JS (`partnersTab.js`, `tourTab.js`).
- **Infrastructure** : (V2.86)
    - `main.py` mis à jour pour `pywebview` (serveur web intégré, bridge `WebApi` avec `getDashboardStats`, `getPartners`, `getProspects`, `getSetting`, `saveSetting`, `resetSettings`, `getCurrentUser`, `toggleFavoritePartner`, `checkConflicts`, `finalize_tour_and_invoice`, `show_save_file_dialog`, `show_open_file_dialog`, `checkForUpdates`, `applyUpdate`).
    - `SettingsTab.js` implémenté pour la gestion des devises et du mode discret.
    - `js_syntax_validator.py` intégré pour la validation JS au démarrage.
    - `UpdateService.js` et `MaintenancePage.js` pour l'UI de l'auto-updater.
## [V2.85] - 2026-05-05 : Phase Web & Refonte Visuelle
**Log Compression** :
- **Bridge** : {ApiService: OK, MockMode: OK, Py-JS-Sync: OK}
- **UI** : {Thème-Persistance: OK, Icons-Outline: OK, Flash-Fix: OK}
- **Core** : {Settings-Save: OK, App-Init-Bugfix: OK, Auth-Rename: OK}

## [V2.84] - 2026-05-04 : Automatisation OSM (Obj. 41)
**Log Compression** :
- **OSM** : {SearchService: OK, Nominatim-API: OK, Overpass-API: OK}
- **UI/UX** : {MapTab-Refonte: OK, Export-DB: OK, CRM-Coupling: OK}

## [V2.83] - 2026-04-25 : Sécurité & Trust
**Log Compression** :
- **Infra** : {Certutil-Auto: OK, OpenSSL-Check: OK, Identity-Final: OK}
- **Build** : {Sign-Workflow: OK, PS-Scripts-Unification: OK}

## [V2.80-V2.82] - 2026-04-24 : Certification & Polissage
**Log Compression** :
- **Security** : {PFX-Automation: OK, Binary-Signature: OK, Metadata-Fix: OK}
- **UI/UX** : {OSM-Default: OK, Dynamic-Types: OK, LabeledEntryGroup: OK}
- **Validation** : {Geo-Gating: OK, Rights-Expiration: OK}
## [HOTFIX] - 2026-04-24 : Debug Amazon Q
**Log Compression** :
- **DB** : {Auto-Migrations: OK, Unification-Users-Table: OK}
- **UI** : {Connectivity-Service: OK, Unicode-cp1252-Fix: OK, Widget-Kwargs-Filtering: OK}
- **Core** : {Recommendation-Type-Cast: OK, Reference-Fixes-FormTab: OK}

## [V2.79] - 2026-04-24 : Privacy & Compliance (Obj. 48)
**Log Compression** :
- **Security** : {RBAC-JSON-Permissions: OK, Time-Based-Access: OK, Geo-Gating-EU: OK}
- **Workflow** : {Presence-Engine: OK, Access-Request-Flow: OK, Audit-Trail-Rights: OK, Auto-Absent-Hook: OK}

## [V2.78] - 2026-04-24 : Résilience UI
**Log Compression** :
- **Robustness** : {Error-Boundaries-Tabs: OK, BadgeService: OK}

## [V2.74-V2.77] - 2026-04-23 : Masse & Maintenance (Obj. 47)
**Log Compression** :
- **Actions** : {Bulk-Type-Change: OK, Bulk-Delete: OK, Bulk-Export-JSON: OK, Undo-Toast: OK}
- **Maintenance** : {Auto-Purge-30d: OK, DB-Vacuum-Logic: OK}

## [V2.70-V2.73] - 2026-04-23 : Standardisation & Compatibilité
**Log Compression** :
- **Widgets** : {ValidatedEntry: OK, TagEntry: OK, ClearableWidgets: OK}
- **Compatibility** : {UISymbols-Service: OK, Unicode-Glyphs-Migration: OK}
- **Services** : {Validation-Centralization: OK, Connectivity-Ping-DNS: OK, Interface-Tab-Cleanup: OK}

## [V2.69] - 2026-04-23 : Cycle de Vie des Contrats (Obj. 40 & 46)
**Log Compression** :
- **UX** : {Renewal-Button: OK, Direct-Flow-From-Details: OK}
- **Core** : {Contract-Status-Decoration: OK, Alert-Badge: OK}
- **Data** : {Dict-Uniformization-View: OK, Tile-Service-Coupling: OK, ContractService-Creation: OK, SQL-Migration-Contract-Fields: OK}

## [V2.68] - 2026-04-23 : Visualisation UX des Contrats (Obj. 46)
**Log Compression** :
- **UI** : {Contract-Badges-Integration: OK, Dynamic-Status-Calculation: OK}

## [V2.67] - 2026-04-23 : Pivot Map & Cycle de Vie des Contrats (Obj. 45, 46)
**Log Compression** :
- **Core** : {TourService-State-Buffering: OK, ContractService-Parser-Robust: OK, AppController-Map-Coupling: OK}
- **UI** : {MapTab-Refonte-Panning: OK, Discovery-Panel: OK, TourTab-Buffer-Consumption: OK, Context-Badge: OK}
- **Data** : {SQL-Migration-Contract-Columns: OK}
- **Workflow** : {Auto-Validate-Location: OK, CRM-Map-Import: OK}
- **UX** : {Confirmation-Dialog-Tour: OK}
- **Security** : {Duplicate-Modal-Prevention: OK}

## [V2.66] - 2026-04-22 : Console Diagnostic & Corrections
**Log Compression** :
- **UI** : {Debug-Console-Duplicate-Folding: OK, Search-Bar: OK, Navigation-Controls: OK, Ctrl+L/Ctrl-F-Shortcuts: OK}
- **Services** : {activity_service-Log-Filtering: OPTIMIZED}
- **Core** : {Dev-Mode-License-Bypass: OK, Session-Timeout-Extended: OK}
- **Security** : {Premium-Upgrade-Incentive: OK}
- **Bugfixes** : {map_tab-Import-Fix: FIXED, threading-NameError: FIXED, execute_query-Commit-Arg: FIXED, SQL-Alter-Table: FIXED, set_status-Bootstyle-Fix: FIXED}

## [V2.65] - 2026-04-21 : Sécurité, Licences & Pivot Map (Obj. 31, 43, 44, 45)
**Log Compression** :
- **Build** : {SignTool-Automation: OK, RFC-3161-Timestamp: OK}
- **Security** : {Binary-Integrity-Checks: OK, RBAC-MANAGE_TEAM: OK, HMAC-SHA256-License: OK}
- **Core** : {license_service-Creation: OK, Seat-Quota-Blocking: OK}
- **UI** : {MapTab-Search-Bar: OK, Maps-Redirect: OK}
- **Scripts** : {initialize_license-py: OK}

## [V2.64] - 2026-04-21 : Planification Stratégique & Compliance (Obj. 43-52)
**Log Compression** :
- **Roadmap** : {Pre-Beta-Expansion: DONE, Post-Release-Strategy: DONE, Prompts-Cleaning: CLEANED}
- **Documentation** : {README-Security-Pillars: UPDATED, GUIDE_UTILISATEUR-SHA256: UPDATED}
- **Estimation** : {Pre-Beta-Remaining-Work: CALCULATED}

## [V2.63] - 2026-04-20 : Ergonomie Administrative (Obj. 36)
**Log Compression** :
- **UI** : {Add-Manager-Button: OK, Add-Collab-Button: OK, Employee-Modal-Shortcut: OK, Calendar-Placeholder: OK}
- **Settings** : {calendar_buffer-Param: OK}

## [V2.62] - 2026-04-20 : Orchestration & Certificat (Obj. 37, 31)
**Log Compression** :
- **Infra** : {AppController-Startup-Sequence: REFACT, Redundant-Calls-Removed: CLEANED}
- **Build** : {Self-Signed-PFX-Generation: OK}

## [V2.60-V2.61] - 2026-04-20 : Auto-fill & Multi-Search (Obj. 25)
**Log Compression** :
- **Integrations** : {Google-Maps-Places-API: OK, Bing-Search-Coupling: OK}
- **Core** : {Address-Normalization: OK}
- **UI** : {FormTab-Search-Button: OK, AppController-Handle-Search: OK}

## [V2.58-V2.59] - 2026-04-20 : Intégration Web & Durcissement Console
**Log Compression** :
- **Debug** : {Console-Timeout-Reduction: OK}
- **UI** : {Google-Search-Integration: OK}

## [V2.57] - 2026-04-20 : Cycle d'Impersonnalisation (Obj. 33)
**Log Compression** :
- **Core** : {AppController-Sudo-Methods: OK}
- **UI** : {Dashboard-Right-Click-Sudo: OK, Dashboard-CA-Refresh: FIXED}

## [V2.56] - 2026-04-20 : Renforcement Intégrité (Obj. 18)
**Log Compression** :
- **Security** : {check_system_integrity-Audit-Log: OK, INTEGRITY_ALERT-Trigger: OK}

## [V2.55] - 2026-04-20 : Nettoyage & Refactoring (Obj. 24)
**Log Compression** :
- **UI** : {interface-py-Cleanup: CLEANED, Obsolete-Comments-Removed: CLEANED}

## [V2.54] - 2026-04-20 : Expansion Open Data (Obj. 25)
**Log Compression** :
- **Core** : {open_data_service-Creation: OK}
- **Data** : {Kaggle-CSV-Parser: OK}

## [V2.53] - 2026-04-20 : IA & Recommandations (Obj. 30)
**Log Compression** :
- **Core** : {recommendation_service-UCB1: OK}
- **UI** : {TourTab-Intelligent-Sorting: OK, Dynamic-Badges: OK}

## [V2.52] - 2026-04-20 : Cycle de vie des Mots de Passe (Obj. 35)
**Log Compression** :
- **UI** : {forced_password_change_modal: OK}
- **Security** : {Password-Complexity-Validation: OK}

## [V2.51] - 2026-04-20 : Connectivité Offline (Obj. 28)
**Log Compression** :
- **Core** : {availability_request_service: OK, Token-Engine: OK}

## [V2.50] - 2026-04-20 : Sécurisation & Permissions (Obj. 29)
**Log Compression** :
- **DB** : {Users-Schema-Migration: OK, permissions_json-Added: OK}
- **Security** : {login_service-Temp-Password: OK}
- **UI** : {Force-Password-Change-Interceptor: OK}

## [V2.49] - 2026-04-20 : Migration Modale Équipe (Obj. 36)
**Log Compression** :
- **UI** : {employee_management_modal-Creation: OK, Real-Time-Validation: OK}

## [V2.48] - 2026-04-20 : Onboarding Wizard (Obj. 32)
**Log Compression** :
- **UI** : {onboarding_wizard_modal: OK, Forced-3-Steps-Flow: OK}
- **Team** : {Employee-Creation-Integrated: OK}

## [V2.47] - 2026-04-20 : Profil Entreprise & Modales (Obj. 26)
**Log Compression** :
- **UI** : {company_profile_modal: OK}
- **Services** : {settings_service-Persistence: OK}

## [V2.46] - 2026-04-19 : Phase Ultra-Lean - Dépollution Totale (Obj. 34-37)
**Log Compression** :
- **Infra** : {AppController-Integration: MIGRATED, interface-py-Proxy-Removal: CLEANED}
- **UI** : {ui_factory-Creation: OK, Modals-Migration: MIGRATED}
- **Services** : {Geo-Detection-Refactor: REFACT, Calendar-Sync-Orchestration: REFACT}

## [V2.45] - 2026-04-19 : Encapsulation et Découplage Final (Obj. 34)
**Log Compression** :
- **Infra** : {activity_service-Migration: MIGRATED, image_service-Async: MIGRATED, ShortcutManager-F1: MIGRATED}
- **Services** : {validation_service-Geo: REFACT, partner_service-Import: REFACT, calendar_service-Sync: REFACT}
- **UI** : {ThemeManager-EasterEggs: MIGRATED, AppBoboRecrute-Logic-Reduction: CLEANED, Dead-Proxy-Code: CLEANED}

## [HOTFIX] - 2026-04-19 : Session de Correction de Bugs (Post-Diagnostic)
**Log Compression** :
- **Bugfixes** : {settings_service-signature: FIXED, settings_mgr-NameError: FIXED, disponibilites-Init: FIXED, currency-labels-refresh: FIXED, set_status-Tkinter-Error: FIXED}
- **Debug** : {debug_console-injection: FIXED, Toplevel-title-collision: FIXED, Publisher-Subscription-Cleanup: FIXED}

## [FIN DE PHASE 1] - 2026-04-19 : Consolidation Terminée
**Log Compression** :
- **Core** : {PEP-484-Compliance: DONE, PEP-257-Documentation: DONE}

## [V2.42] - 2026-04-19 : Validation Temporelle Dynamique (Obj. 24.7)
**Log Compression** :
- **Core** : {get_housing_date_range: IMPL}
- **Workflow** : {Make-a-Tour-Dates-Sync: DONE}

## [V2.40-V2.41] - 2026-04-19 : Status Network & Threading (Obj. 24.5-24.6)
**Log Compression** :
- **UX** : {Network-Status-Temporization: OK}
- **Security** : {threading-Lock-Integrity: OK}
- **Quality** : {PEP-484-Type-Hinting: OK, PEP-257-Docstrings: OK}

## [V2.37-V2.39] - 2026-04-19 : Branding & Documentation Standardisée
**Log Compression** :
- **Quality** : {PEP-484-Integration: DONE, PEP-257-Systematic: DONE}
- **Finance** : {InvoiceService-Typing: DONE, Dynamic-Currency-Formatting: OK}
- **PDF** : {Logo-Integration: OK, Legal-Info-Injection: OK}

## [V2.34-V2.36] - 2026-04-19 : Flexibilité Fiscale & Monétaire (Obj. 24.3)
**Log Compression** :
- **Finance** : {VAT-Migration-Dynamic: OK, VAT-Fallback-15: OK, Pricing-Round-Precision: OK}
- **Refactoring** : {InvoiceService-Magic-Index-Removal: CLEANED, TourService-Dict-Access: CLEANED}

## [V2.32-V2.33] - 2026-04-19 : Console Diagnostic & Refactoring (Obj. 24.1, 36)
**Log Compression** :
- **UI** : {debug_console-Component: IMPL, Log-Level-Filter: OK, Markdown-Export: OK, Safe-Query-Engine: OK}
- **Refactoring** : {SoC-Debug-Console: DONE, Type-Hinting-Generalization: DONE}
- **Infra** : {AppController-LowLevel-Config: MIGRATED}

## [V2.30-V2.31] - 2026-04-17/18 : Découplage Majeur & Pipeline Commercial (Obj. 24, 34)
**Log Compression** :
- **CRM** : {Lead-Status-Introduction: OK, DB-Prospects-Schema: MIGRATED}
- **Architecture** : {interface-py-Massive-Cleanup: CLEANED, PartnerService-Migration: MIGRATED, ValidationService-Migration: MIGRATED}
- **Core** : {TourService-clear_session: OK, Dynamic-Location-Generation: OK}
- **Testing** : {Non-Regression-Tests: CREATED}

## [V2.28-V2.29] - 2026-04-16 : Immersion Thématique & Archivage (Obj. 21, 22, 24)
**Log Compression** :
- **UI** : {Themes-Miami-Vice: DONE, Themes-Afrika-Springbok: DONE, ThemeService-Migration: MIGRATED}
- **Quality** : {Magic-Index-Removal: CLEANED, Obj-1-20-Historization: DONE}

## [V2.26-V2.27] - 2026-04-15/16 : Sécurité, Administration, Dashboard (Obj. 14, 18, 19, 20)
**Log Compression** :
- **Security** : {SecurityService-Chiffrement: OK, AdminBackdoorService-Sudo: OK, DebugConsoleService-Safe-Query: OK}
- **Infra** : {setup_env-Script: CREATED, FallbackServer-Flask: OK, Integrity-Checks-Boot: OK}
- **Dashboard** : {CA-Stats-Integration: OK, Performance-by-Employee: OK, InvoiceService-Audit: OK}

## [V2.22-V2.25] - 2026-04-15 : Intelligence Contextuelle & Moteurs
**Log Compression** :
- **UI/UX** : {Dynamic-F1-Help: OK, Geo-Detection-IP: OK, Validation-Engine-Import: OK}
- **Finance** : {VAT-Configurable: OK, Invoice-Logo-Support: OK}
- **Data** : {CSV-Import-Validation: OK}

## [V2.19-V2.21] - 2026-04-15 : Design System & Audit (Obj. 11 Phase D)
**Log Compression** :
- **UI** : {theme_service-padding-centralization: REFACT, settings_tab-hardcode-cleanup: CLEANED, Labelframe-Accent-Border: IMPL}
- **Security** : {INTEGRITY_ALERT-Audit: OK, setup_env-Interactive: OK}
- **Bugfixes** : {Canvas-Visibility: FIXED, Resize-Sync: FIXED}

## [V2.16-V2.18] - 2026-04-15 : Améliorations UX & Pipeline
**Log Compression** :
- **UI** : {Easter-Egg-Animation: OK, Special-Theme-Async-Images: OK, Prospects-Table-Last-Contact: OK}
- **Pipeline** : {DB-Prospects-Schema-Update: OK}

## [V2.13-V2.15] - 2026-04-15 : Immersion Visuelle & Easter Eggs (Obj. 11)
**Log Compression** :
- **UI** : {theme_service-special-effects: IMPL, Long-Click-Detection: OK, Button-Pulse-Animation: OK}
- **Integrations** : {Calendar-Async-Sync: OK, Drag-Drop-ICS: OK}
- **Security** : {Google-API-Check: OK}

## [V2.10] - 2026-04-15 : CRM & Reporting Financier (Obj. 14, 17)
**Log Compression** :
- **CRM** : {ProspectsTab-Creation: OK, prospect_service-Creation: OK, Prospect-to-Partner-Migration: OK, Semantic-Line-Coloring: OK}
- **Finance** : {invoice_service-Creation: OK, Pricing-Service-Centralization: OK, Multi-Currency-Converter: OK, Mass-Price-Recalc: OK, Invoice-History-Dashboard: OK}
- **Core** : {tour_service-Persistence: OK, PDF-Export: OK, Smart-Conflict-Notifications: OK}
- **Scripts** : {list_tours-py: CREATED}

## [V2.8] - 2026-04-13 : Finalisation Structurelle & Debug UI
**Log Compression** :
- **Architecture** : {Domain-Migration: MIGRATED, ui-components-Standardization: REFACT}
- **UI** : {Theme-Button-Visibility: FIXED, Dynamic-Typography: OK}
- **Bugfixes** : {Login-Grid/Pack-Conflict: FIXED, ttkb-Widget-Constructor: FIXED, Relative-Imports: FIXED, import_data-missing: FIXED}

## [V2.7] - 2026-04-13 : Planification Industrielle
**Log Compression** :
- **Roadmap** : {Architecture-Migration-Plan: DEFINED}

## [V2.6] - 2026-04-13 : Refactorisation Structurelle & Orchestration
**Log Compression** :
- **Infra** : {AppController-Creation: IMPL, Dependency-Injection: IMPL}
- **Services** : {PermissionService-RBAC: IMPL, PricingService-Logic: IMPL, PDF-Service-Integration: IMPL, ActivityService-File-Mgmt: IMPL}
- **Refactoring** : {interface-py-Cleanup: CLEANED, sqlite3-Row-Migration: REFACT}

## [V2.5] - 2026-04-13 : Intelligence Métier & Sécurité Avancée
**Log Compression** :
- **Security** : {Security-Logging-Violations: OK, Audit-Trail-Partners: OK, Admin-Auto-Provisioning: OK, Backup-Config-JSON: OK, Export-JSON-Catalogue: OK}
- **Core** : {tour_service-Extraction: OK, pricing_logic-Seasonality: OK, Round-Precision-System: OK}
- **UI** : {Top-Booking-Badge: OK, Password-Visibility-Toggle: OK, Remember-Me-Checkbox: OK, DB-Restore-Logic: OK}
- **UX** : {Login-Error-Status: OK, DateEntry-Integration: OK}

## [V2.4] - 2026-04-12 : Gestion End-to-End (Objectif 5)
**Log Compression** :
- **UI** : {Grid-Gallery-View-Toggle: IMPL, Real-Time-Filters: IMPL, Scrollable-Container: IMPL}

## [V2.3] - 2026-04-12 : Ergonomie & UX (Objectif 3)
**Log Compression** :
- **UI** : {Detail-Modal-Star-Rating: IMPL, Price-Clarity-UI: IMPL}

## [V2.2] - 2026-04-12 : Synchronisation Temps Réel & Intelligence Calendrier
**Log Compression** :
- **Bugfixes** : {Threading-Main-Loop-Crash: FIXED, Missing-UI-Methods: FIXED, SQL-Log-Deadlock: FIXED}
- **Integrations** : {Hybrid-Calendar-Sync: IMPL, Overlap-Detection: IMPL}
- **UI** : {Toast-Conflict-Alerts: IMPL, DateEntry-Auto-Check: IMPL}

## [V2.1] - 2026-04-12 : Refactorisation Majeure & Industrialisation
**Log Compression** :
- **Architecture** : {ui_components-Modularization: MIGRATED, services-Dedicated-Modules: MIGRATED}
- **Security** : {RBAC-Profiles: IMPL, SHA256-Authentication: IMPL, Copy-Paste-Blocking: IMPL}
- **UI** : {ThemeManager-ttkbootstrap: IMPL, Easter-Egg-Africa: IMPL, Unified-Status-Bar: IMPL, Async-Image-Loading: IMPL}
- **Data** : {Pricing-Engine: IMPL, Currency-Converter: IMPL, Auto-Backup-System: IMPL}
- **Bugfixes** : {Recursion-Log-Crash: FIXED, ttkb-Style-Init: FIXED}
---
*Dernière mise à jour : 25 avril 2026 - Migration vers Workspace TATDatas*