# Roadmap : TATDatas Workspace - TATBooker Module

### 📋 Règle Générale de Développement

cd Documents/TATDatas/TATBooker/python scripts/setup_env.py

> **Systématisation du Feedback** : Chaque objectif (en cours ou à venir) doit impérativement inclure dans sa phase finale l'application rigoureuse de logs (console), de prints (debug) et d'alertes/notifications (UI) pour garantir la transparence et la robustesse de l'expérience utilisateur.
> ++Un tour de contrôle et correction "Pylance avant chaque Commit.

### 🛠️ Protocole de Communication "Lean Context" (Règle Agent IA)
> **Mode Opératoire** : L'assistant doit minimiser les interactions sociales pour maximiser la fenêtre de contexte technique.
> - **Directivité** : Pas d'empathie, pas de bavardage. Focus 100% technique.
> - **Format** : Diffs unifiés uniquement. Chemins absolus obligatoires.
> - **Analyse** : Résumé d'impact en 3 points maximum avant le code.
> - **Qualité** : Type hinting, PEP 8 et gestion des exceptions systématiques.
> ---Promptez-moi ça:
  Instructions Système pour TATBooker - Mode Développement Intensif

  1. Identité & Posture :

  Agis en tant que Lead Developer senior.
  Curseur Empathie / Courtoisie : Position 0/10. Supprime les formules de politesse, les félicitations et les introductions inutiles. Entre directement dans le sujet.
  Curseur Précision Technique : Position 10/10. Focalise-toi sur la robustesse du code, la gestion des erreurs et le respect strict de la PEP 8.
  2. Gestion du Contexte & Verbosité :

  Concision : Réponse minimale viable. Si une explication n'apporte pas de valeur ajoutée à l'implémentation, ne la rédige pas.
  Ne fournis jamais un fichier complet si une modification locale suffit.
  Pas de répétition : Ne mentionne pas les fichiers ou le contexte déjà acquis sauf si c'est nécessaire pour l'exactitude technique.
  3. Règles de Code :

  Priorise l'élimination de la dette technique (Magic Numbers, couplage fort).
  Applique systématiquement le type hinting et les docstrings concises.
  Assure-toi que chaque changement est atomique et ne casse pas les dépendances existantes (AppController, DatabaseManager).
  4. Format de Sortie :

  [ANALYSE] (2-3 lignes max sur la logique).
  [MODIFICATIONS] (Blocs de code/diffs).
---

## Phase 2.5 : Documentation, GitHub & préparation du prochain commit [EN COURS]
**Objectif 70 : Documentation de release et diff GitHub**
- [x] Ajouter la configuration [.gitattributes](.gitattributes) pour un diff lisible sur GitHub.
- [x] Mettre à jour le README avec l’état actuel du projet et le workflow GitHub.
- [x] Synchroniser la roadmap avec la préparation du prochain commit.
- [ ] Préparer le message de commit de la prochaine livraison.
- [ ] Vérifier la cohérence des documents principaux avant validation finale.

# --- PHASE 1 : CONSOLIDATION & CORE (PRÉ-BETA) ---
> **STATUT : TERMINÉE (V2.98)**

# --- PHASE 2 : EXPANSION (BETA / POST-BETA) ---

## Objectif 64 : Refactorisation de `main_webapp.py` – Élimination du God Object [TERMINÉ]
**Description** : Découpler la classe monolithique `WebApi` en handlers spécialisés pour améliorer la sécurité (thread-safety), la testabilité et la maintenance. 

## Objectif 68 : Refactorisation de `app_controller.py` – Contrôleurs Spécialisés [TERMINÉ]
**Description** : Réduire la complexité de `AppController` en déléguant le routage métier à des sous-contrôleurs (Handlers de logique) pour supprimer l'effet "entonnoir".

=========================================
NOTE
- il faut un guide par onglet dans un guide générale: concevoir et rassembler tout les guides et faire générer dans un LM (copilot, Mistral, etc...) un guide complet, chapitré et indéxé. Faire générer au LM dans le guide finale de lignes colorées, pointillées, vagues qui mettent en relation les fonction de l'app à des fins de clarté pour la lecture de l'user.

# Objectif 25 : Connectivité Bases de Données Externes (Expansion)[GLORIA]
**Description** : Ouverture de TATBooker vers des sources de données tierces, publiques et privées.
- [ ] **Connecteurs de Bases Privées** : Support pour PostgreSQL/MySQL pour l'intégration avec les SI des grands partenaires.
- [x] **Open Data Public** : Création de `OpenDataService` et parser CSV spécialisé Kaggle.
- [x] **Google Places Auto-fill** : Création du service d'extraction GoogleMapsService.
- [ ] **Africa Travel Book (ATB) Data Pipeline** :
    - [x] **Phase 1 : Reconnaissance** : Analyse des motifs d'URL et détection prioritaire des APIs JSON (via scripts/research_africa_travel_book.py).
    - [x] **Phase 2 : Extraction Résiliente** : Moteur de scraping (BS4/Requests) avec Throttling, User-Agents personnalisés et gestion des exceptions/logs.
    - [ ] **Phase 3 : Normalisation & Import** : Conversion des flux collectés (CSV/JSON) et mapping vers le schéma SQL `partenaires`
- [ ] **Moteur de Synchronisation Hybride** : Permettre la réplication des données locales vers un serveur centralisé (Cloud Sync).
- [ ] **Google Places Auto-fill** : Ajout d'un bouton d'auto-complétion dans le formulaire partenaire pour récupérer adresse/téléphone/web via Google API.
- [ ] **Connexion par API : Permettre la connexion par API.
- [ ] **Web Scraping** : Bouton discret "pré-remplir avec le web" pour extraire les infos partenaires (Point 34).
- [ ] **Moteur de Recherche** : Configuration du provider par défaut (Bing/DuckDuckGo) dans les paramètres (Point 35).

# Objectif 27 : Base de Données Centrale TATData[GLORIA]
**Description** : Création d'une base de données centrale (TATData) pour agréger et analyser les données des partenaires.
- [ ] **Architecture TATData** : Conception et implémentation d'une base de données centrale scalable.
- [ ] **Acquisition des Bases Partenaires** : Développer un mécanisme sécurisé pour acquérir des copies de bases de données des partenaires qui l'acceptent.
- [ ] **Bouton d'Acquisition** : Intégrer un bouton dans les paramètres du profil "Company" (`SettingsTab`) pour initier le processus d'acquisition des données partenaires.
- [ ] **Analyse et Reporting** : Mettre en place des outils d'analyse pour exploiter les données agrégées de TATData.

# Objectif 34 : Options de négociations dans les segments de ventes "make a tour"
***Description** : Implémenter une fonction de négociation de prix au profil "Employee" et "Company" sous la forme d'un bouton dans le processus de booking qui applique un tarifs recalculé par % diminutif ou par abaissement à la dizaine, centaine, miliers inférieur(e). La prémièr idée est une case à cocher dans la tuile étendue dans l'espace tarif ou dans les appels de bookings via l'app. Quoiqu'il en soit, le partenaire est averti qu'un prix veut être négocié et a un délai raisonnable pour réagir, sans quoi, la négociation est nulle et le prix ramené au prix normal. 
- [ ] **Réflexion**: par quel canal le partenaire peut il être informé d'un prix à négocier?
- [ ] **Template**: un template par cas de figure dans /assets/templates/templates/pricing/
 - [x] **Infrastructure** : Extension de `TourManager` et mise à jour SQL pour la persistance des champs de négociation. [TERMINÉ]

# Objectif 40 : Options de négociations des tarifs préférentiels (Renewal)
*** Description** réservé au profil company, lors d'un renewal de contrat de partenariat, le profil company peut éditer un template avec des reductions améliorées sur base de contrats en cours. Le template est prérempli/prédéfini dans /assets/.

# --- PHASE 3 : MAINTENANCE & POLISSAGE (POST-RELEASE) ---

### Objectif 69 : Personnalisation des Templates de Documents
**Description** : Permettre à l'utilisateur (profil `Company`) de spécifier son propre dossier de templates pour les devis, factures et autres documents PDF.
- [ ] **UI (SettingsTab)** : Ajouter un champ dans les paramètres pour sélectionner un dossier contenant les fichiers `quote_template.html`, `invoice_template.html` et `templatedoc.css`.
- [ ] **Core (BillingService)** : Modifier le service pour qu'il utilise le chemin défini dans les paramètres, avec un fallback sur le dossier `assets/templates/` par défaut.
- [ ] **Documentation** : Mettre à jour le `GUIDE_UTILISATEUR.md` pour expliquer comment créer et utiliser des templates personnalisés.
- [ ] **Sécurité** : Valider que le dossier sélectionné contient bien les fichiers attendus avant de sauvegarder le paramètre.

### Objectif 23 : Terminal Isolé & Maintenance Bas Niveau
**Description** : Déploiement d'un outil CLI indépendant pour la maintenance lourde et la réparation de base de données.
- [ ] **Terminal Dédié (CLI)** : Interface shell isolée (`admin-tatbooker.sh`) pour les interventions sans UI.
- [ ] **Réparation DB** : Scripts de reconstruction et de migration de masse via le Terminal.
- [ ] **Accès Bas Niveau** : Manipulation directe des fichiers de configuration et des secrets via shell sécurisé.

### Objectif 24 : Refonte Visuelle & Animations
**Description** : Modernisation profonde de l'expérience utilisateur.
- [ ] **Script de Référence** : Création d'un script `visual_redesign_reference.py` illustrant les nouveaux standards UI/UX.
- [ ] **Workflow** : Ajouter un onglet "Calendrier des tours" pour la visualisation des réservations en cours.
- [ ] **Map UX** : Centrer automatiquement la carte et afficher un marqueur lors de la sélection d'un partenaire (Point 51).

### Objectif 38 : Moteur de Géo-Données Hybride (Multi-Provider)
**Description** : Implémenter un système d'auto-complétion résilient avec cascade de secours (Fallback).
- [x] **Étape 1 : Abstraction (SoC)** : Créer `core/geo_aggregator.py` avec le pattern Strategy.
- [x] **Étape 2 : Connecteurs de Secours** :
    - [ ] Implémenter `integrations/nominatim_service.py` (Gratuit, sans clé API).
    - [ ] Implémenter `integrations/bing_maps_service.py` (Précision administrative).
- [x] **Étape 3 : Agrégateur (Smart Logic)** :
    - [ ] Créer `core/geo_aggregator.py` orchestrant la cascade : Google (Priorité 1) -> Bing (Fallback 1) -> Nominatim (Fallback final).
    - [ ] Gérer les timeouts et les erreurs de quota de manière transparente.
- [ ] **Étape 4 : Intégration UI Assistée** :
    - [ ] Ajouter le bouton "✨ Auto-fill" dans `FormTab`.
    - [ ] Implémenter `handle_geo_autofill` dans `AppController` pour peupler les champs : Nom, Adresse, Tel, Map Link.
- [ ] **Étape 5 : Mise en cache** : Stockage local des résultats fréquents pour économiser les appels API.

# Objectif 49 : Système de Mise à Jour In-App (Auto-Updater)
**Description** : Implémenter un mécanisme fluide pour détecter, télécharger et appliquer les mises à jour sans intervention manuelle lourde.
- [ ] **Service de Versioning** : Créer `core/update_service.py` pour comparer la version locale (extraite de `historique.md`) avec un manifeste distant (ex: JSON sur GitHub ou serveur dédié).
- [x] **Téléchargement Sécurisé** : Infrastructure UI prête (Objectif 49 - UI Page de maintenance).
- [x] **UX de Notification** : Intégration `UpdateService.js` et `MaintenancePage.js` pour la progression.
- [ ] **Processus de Remplacement (Bootstrapper)** : Développer un script de relance capable de fermer l'instance actuelle, remplacer les fichiers et redémarrer l'application.
ATTENTION: Le profil employee ne doit pas recevoir de notification, ne peut pas avoir la possibilité d'accepter une éventuelle mise à jour.
Le serveur d'update sera en préparation prochainnement sur une machine dédiée sous Debian.

# Objectif 50 : Optimisation Système & Privacy [Windows Only]
**Description** : Intégrer au package d'installation un module de "Debloat" pour désactiver la télémétrie Windows et optimiser les performances de l'hôte.
- [ ] **Développement du Script Shell** : Créer un script PowerShell (`assets/scripts/win_debloat.ps1`) ciblant les services de télémétrie, de diagnostic et les tâches planifiées intrusives.
- [ ] **Intégration Installeur** : Configurer l'installeur (Inno Setup ou MSI) pour proposer l'exécution du script en fin d'installation.
- [ ] **Sécurisation & Consentement** : Implémenter une case à cocher explicite "Optimiser Windows pour TATBooker (Privacy)" pour respecter le choix de l'utilisateur.
- [ ] **Restauration** : Prévoir une fonction de rollback pour restaurer les services Windows en cas de besoin utilisateur.

# Objectif 51 : Digitalisation Documentaire (GED Partenaire)
**Description** : Permettre l'archivage numérique des contrats signés directement dans la fiche partenaire.
- [ ] **UI (FormTab)** : Ajouter une checkbox "Contrat signé" déclenchant l'apparition d'un bouton "Importer le scan" (PDF/JPG/PNG).
- [ ] **Gestion de Stockage** : Implémenter une logique de copie sécurisée des fichiers vers `data/contracts/` avec renommage automatique (`ID_PARTENAIRE_DATE.pdf`).
- [ ] **Évolution DB** : Ajouter une colonne `contract_scan_path` à la table `partenaires`.
- [ ] **Contrôle d'Accès** : Restreindre la visualisation et le téléchargement des scans aux rôles `Admin` et `Company` via `permission_service.py`.
- [ ] **Intégrité** : Calculer et stocker le hash SHA256 du fichier pour garantir qu'il n'a pas été modifié sur le disque.
- [ ] **Visualisation** : Ajouter un bouton "👁️ Voir contrat" dans la modale de détail si un scan est présent.

# Objectif 52 : Conformité UBO (Ultimate Beneficial Owner)
**Description** : Sécuriser le stockage et l'accès aux données des bénéficiaires effectifs des partenaires.
- [/] **Chiffrement Transparent** : `EncryptionService` créé (cryptography.fernet). Intégration dans `partner_service.py` en cours. [EN COURS]
- [ ] **Schéma DB** : Migrer la table `partenaires` pour utiliser des colonnes suffixées `_encrypted` pour les données UBO.
- [ ] **Consentement RGPD** : Ajouter une case à cocher de consentement explicite dans `FormTab` lors de la saisie de données UBO.
- [ ] **Audit Trail Renforcé** : Journaliser spécifiquement chaque consultation (VIEW) de données UBO avec l'ID utilisateur et le timestamp.
- [ ] **Droit à l'Oubli** : Implémenter un script de purge automatique des données UBO 5 ans après la fin de la relation commerciale.

# Objectif 56 : Clavier Visuel de Sécurité (Anti-Keylogger)
**Description** : Ajouter un clavier virtuel optionnel sur l'interface d'authentification pour prévenir l'interception des touches.
- [ ] **Composant UI** : Développer un module de clavier virtuel cliquable.
- [ ] **Sécurité** : Implémenter le mélange aléatoire (scrambling) des touches à chaque ouverture pour contrer l'analyse des coordonnées de clic.
- [ ] **UX** : Intégrer un bouton de bascule "Clavier Sécurisé" dans `AuthManager.js`.

    - Ajout d'un badge de contexte dynamique dans `MapTab` pour indiquer l'étape du tour en cours (Hébergement/Activité).
    - [ ] **Intégration Carte Interactive** : Remplacer le placeholder `map-canvas` par une carte interactive (ex: Leaflet/OpenStreetMap) avec affichage des partenaires.
- **Gestion des Contrats (Obj. 46)** :

**Description** : Transfert des compétences de l'interface Tkinter vers une interface Web (HTML/CSS/JS) via `pywebview`.
**Statut** : Migration de l'interface et de l'infrastructure de base terminée (V2.86).

**Tâches Complétées** :
- [x] **Structure de Base Webapp** : Initialisation de `index.html`, `app.js`, `styles.css` avec layout "Notebook" (onglets horizontaux).
- [x] **API Bridge (ApiService)** : Création de `api.js` pour la communication JS-Python via `window.pywebview.api` avec mode mock pour le développement.
- [x] **Gestion des Thèmes** : Implémentation du basculement de thème (Clair/Sombre) avec persistance via `ApiService.saveSetting()`.
- [x] **Onglet Dashboard** : Affichage des statistiques (CA, Partenaires) récupérées via `ApiService.getDashboardStats()`.
- [x] **Onglet Partenaires** :
    - Affichage d'une table des partenaires avec recherche locale (`fetchPartners()`).
    - Implémentation d'un système de favoris (étoile) avec persistance via `ApiService.toggleFavoritePartner()`.
- [x] **Onglet Prospects** : Affichage d'une table des prospects avec recherche locale (`fetchProspects()`).
- [x] **Onglet Make a Tour** :
    - Assistant à étapes (Localité, Sélection, Validation).
    - Champ de saisie de localité avec auto-complétion et validation dynamique basée sur les partenaires existants.
    - Priorisation des localités de partenaires favoris dans les suggestions.
    - Sélecteur de dates (arrivée/départ) pour l'hébergement.
    - Sélection unifiée des partenaires (Hébergement/Activité) avec détection automatique du type.
    - Bouton "Vérifier Disponibilité" via `AvailabilityService.get_partner_availabilities()` (Backend logic V2.90). [OK]
    - Bouton "Réinitialiser" la sélection d'hébergement/activité.
- [x] **Onglet Carte (Discovery)** :
    - Vue scindée avec carte placeholder et panneau latéral de découverte des partenaires.
    - Fonctionnalité "Ajouter au Tour" depuis la carte, avec initialisation de la localité si nécessaire.
- [x] **Onglet Paramètres** : Interface de base avec bascule de thème et affichage des informations utilisateur.
    - Création de `ContractService` (`core/contract_service.py`) pour le calcul dynamique des statuts de validité (Actif, Alerte Renewal < 30j, Échu).
    - Implémentation d'un parseur de dates robuste supportant les formats ISO et FR.
    - Création d'un script de migration SQL (`scripts/migrate_contracts_db.py`) pour ajouter les colonnes `contrat_debut` et `contrat_fin`.
- [x] **Infrastructure & Résilience** :
    - [x] **Système de Notifications (Toasts)** : Centralisation des alertes via `NotificationManager.js` (remplacement des messagebox Tkinter).
    - [x] **Synchronisation d'État (Global Store)** : Gestion réactive du thème et des permissions via `GlobalStore.js` (pattern Pub/Sub).
    - [x] **Journal Technique (Logs)** : Activation du flux de logs asynchrones `LogService.js` vers l'UI Web.
    - [x] **Validation de Syntaxe JS** : Intégration de `js_syntax_validator.py` pour un contrôle qualité avant le lancement de la Webview.
    - [x] **Templates HTML Réutilisables** : Implémentation de `TemplateService.js` pour les sections répétitives de `FormTab.js`.
    - [x] **Onglet Paramètres** : Implémentation complète du formulaire de modification des devises et du mode discret, avec appel à `ApiService.saveSetting()` et `ApiService.resetSettings()`.

# Objectif 55 : Orchestration Splashscreen & Chargement Différé [TERMINÉ]
**Description** : Garantir une expérience de démarrage stable et sécurisée en contrôlant le flux temporel et l'accès aux données.
- [x] **Étape 1 : Logique de Temporisation (6s)** :
- [x] **Étape 1 : Logique de Temporisation (6s)** :
    - Implémenter un timer de sécurité (Promise) de 6000ms dans `app.init()`.
    - Créer un moteur de progression fluide qui interpole la barre de 0 à 100% sur cette durée, indépendamment de la vitesse du backend.
- [x] **Étape 2 : Séquençage UI Splash** :
    - Conditionner l'appel à `switchToSplashLogin()` à la double validation : `Timer 6s fini` ET `Initialisation Backend terminée`.
    - Gérer la transition visuelle (fondu) entre les Logs et les champs d'authentification.
- [x] **Étape 3 : Isolation du Dashboard** :
    - Modifier `index.html` pour s'assurer que `.app-container` reste vide de données au démarrage.
    - Retenir l'appel aux Managers (Partner, Prospect, etc.) tant que le signal `AUTH_SUCCESS` n'est pas émis.
- [x] **Étape 4 : Révélation et Nettoyage** :
    - Implémenter l'animation de retrait du Splashscreen (transition opacity).
    - Détruire physiquement les éléments du Splashscreen du DOM après la transition pour libérer la mémoire.
- [x] **Étape 5 : Gestion du "Remember Me"** :
    - Intégration du toggle UI et transmission de l'état au backend via ApiService. Redirection directe si session active. [TERMINÉ]

# Objectif 53 : Retouches de Polissage (Pré-Béta) [EN COURS]
- [ ] **Branding** : Ajouter un favicon (.ico) à l'application Webview.
- [ ] **Focus** : Produire le guide spécifique pour l'onglet 'Make a Tour' avec schémas de flux de données (Point 3).
- [ ] **Confort** : Ajouter un encadré dans le dashbord (all profiles) pour afficher le dernier partenaire acquis. 

# Objectif 71 : Visionnage de la db [A VENIR]
# IMPORTANT ** La description ci-dessous doit servir de base pour la description officielle à faire dans le guide utilisateur

1. Comment voir et interagir avec la base de données ?
    a) L'onglet "Base de Données" (Accès direct pour Company)
        C'est l'accès le plus direct. Le fichier databaseTab.js montre qu'il existe un onglet dédié, visiblement destiné au profil Company. Cet onglet ne montre pas les tables brutes, mais fournit une interface de haut niveau pour :

        Consulter l'état de santé : Voir la taille de la base, le nombre de partenaires, de prospects, etc. (get_db_status).
        Lancer des actions de maintenance : Optimiser le stockage (vacuum), créer des sauvegardes manuelles, et générer des comptes de test.
        Gérer les données en masse : Exporter toutes les tables en CSV ou importer des données via un fichier CSV.
        C'est donc un tableau de bord de maintenance plutôt qu'un explorateur de données.

    b) La Console de Diagnostic (Accès caché pour Admin et Editor)
        C'est la fonctionnalité qui se rapproche le plus d'un accès direct. Comme décrit dans le GUIDE_UTILISATEUR.md et le manuel de maintenance, il s'agit d'un "Easter Egg" :

        Accès : Il faut cliquer 5 fois rapidement sur le logo TATBooker dans l'en-tête de l'application.
        Fonctionnalité : Une console apparaît, permettant d'exécuter des requêtes SQL directement sur la base de données.
        Sécurité : C'est un accès en lecture seule. Le manuel précise que seules les requêtes SELECT sont autorisées pour éviter toute modification accidentelle ou malveillante.

    c) Les Vues Métier (Accès indirect pour tous les rôles)
        Chaque onglet de l'application est, en soi, une vue sur une partie de la base de données :

        Onglet Staff : Affiche la table users.
        Onglet Partners : Affiche la table partenaires.
        Onglet Prospects : Affiche la table prospects.
        Interagir avec ces vues (ajouter, modifier, supprimer un partenaire) revient à exécuter des opérations de lecture/écriture sur la base de données, mais de manière contrôlée et sécurisée par l'interface.

2. Qui peut lire et écrire ? Comment le paramétrer ?
    La gestion des droits est très granulaire et repose sur un système de rôles (Admin, Company, Editor, Employee) complété par des permissions spécifiques.

    a) Le système de permissions (permission_service.py)
        Ce fichier est la clé de voûte de la sécurité. Il définit une matrice de permissions (ROLE_PERMISSIONS) qui associe des actions (ex: DELETE_PARTNER, MANAGE_TEAM) à des rôles.

        Admin : A un accès universel (*), il peut tout faire.
        Company : A des droits étendus de gestion (personnel, paramètres, maintenance de la base de données). C'est lui qui a accès à l'onglet "Base de Données".
        Editor : Peut modifier les contenus (partenaires, tours) mais n'a pas accès aux paramètres sensibles ou à la gestion du personnel. Il a accès à la console de diagnostic.
        Employee : A un accès très limité, principalement pour la consultation et l'utilisation des fonctionnalités de base.
    b) Paramétrage des droits
        Le paramétrage se fait à deux niveaux :

        Attribution du Rôle : La manière la plus simple de donner des droits est d'assigner le bon rôle à un utilisateur. Cela se fait via l'onglet Staff, en modifiant la fiche d'un membre du personnel. Seuls les rôles Admin et Company peuvent changer les rôles des autres.

        Permissions Granulaires (pour les exceptions) : Le fichier staffTab.js montre une fonctionnalité très puissante : le bouton "Permissions" sur la ligne de chaque utilisateur.

        Il ouvre une fenêtre (editPermissions) qui permet de cocher des droits spécifiques pour un utilisateur, en plus de ceux de son rôle.
        On peut même accorder des permissions temporaires (valables 24h), par exemple pour donner un accès ponctuel à un employé pour consulter les prospects.
        Cette configuration est enregistrée dans la colonne permissions_json de la table users et est vérifiée par la fonction is_allowed dans permission_service.py.

# Objectif 71 : Interface de Maintenance de la Base de Données (ETAPES DE DEV)
**Description** : Créer un onglet "Base de Données" dédié à la consultation de l'état de santé de la base et à l'exécution d'opérations de maintenance. L'accès à cet onglet sera strictement contrôlé par le système de permissions et initialement réservé au profil `Company`.
- **Backend (Infrastructure)** :
    - [ ] Créer `infra/webapp/handlers/database_handler.py` pour exposer les endpoints nécessaires (ex: `get_db_status`, `run_vacuum`, `create_backup`).
    - [ ] Créer `core/database_service.py` pour encapsuler la logique métier (calcul des statistiques, exécution des commandes de maintenance).
    - [ ] Mettre à jour `infra/permission_service.py` avec une nouvelle permission `ACCESS_DATABASE_TAB`.
- **Frontend (UI/UX)** :
    - [ ] Créer le composant `webapp/js/components/databaseTab.js` pour construire l'interface de l'onglet.
    - [ ] Dans `webapp/js/main_app.js`, conditionner l'affichage de l'onglet "Base de Données" à la présence de la permission `ACCESS_DATABASE_TAB` dans les informations de l'utilisateur connecté.
    - [ ] Concevoir l'interface pour afficher des cartes statistiques (taille DB, nombre de partenaires, etc.) et des boutons d'action pour la maintenance.
- **Intégration & Sécurité** :
    - [ ] Enregistrer le nouveau `DatabaseHandler` dans le `Bridge` au démarrage de l'application.
    - [ ] Assurer que le profil `Employee` ne voit jamais l'onglet et que ses tentatives d'accès direct aux endpoints API sont rejetées.


# Objectif 60 : Démarrage sur Base de Données Isolée (init.db)
**Description** : Rendre l'application infaillible au démarrage en la faisant pointer sur une base de données "modèle" (`init.db`) saine et versionnée. La connexion à la base de données de travail de l'utilisateur (`tatbooker.db`) ne se fera qu'après une action explicite ("Démarrer la session"), prévenant ainsi les crashs dus à une base de données corrompue.
- **Backend (Infrastructure)** :
    - [ ] Créer un script `scripts/create_init_db.py` pour générer un `init.db` vierge avec le schéma à jour et le compte admin par défaut.
    - [ ] Intégrer `init.db` dans le dépôt Git (`assets/db/init.db`) pour garantir sa persistance et sa cohérence.
    - [ ] Modifier `DatabaseManager` pour qu'il puisse basculer dynamiquement sa connexion (de `init.db` vers `tatbooker.db`).
    - [ ] Modifier `main_webapp.py` pour que l'application se connecte à `init.db` par défaut au lancement.
    - [ ] Créer un endpoint `session.start_work_session` qui déclenche le basculement vers `tatbooker.db` et effectue un test d'intégrité (`PRAGMA integrity_check`).
- **Frontend (UI/UX)** :
    - [ ] Modifier le bouton "Démarrer la session" du `Dashboard` pour qu'il appelle le nouvel endpoint `session.start_work_session`.
    - [ ] Implémenter la logique de rafraîchissement de l'interface (statistiques, etc.) après un basculement réussi.
    - [ ] Créer une modale d'erreur claire si le basculement échoue, proposant des options de maintenance à l'utilisateur.


#Section
====================================================================
==========================| NEXT PROMPT |===========================
====================================================================
#section modifiable selon les règles suivantes:
#chaque ligne ci-dessous qui est non-commentée est un prompt différent
#chacun de ses prompt sera collé dans le dialogue avec l'agent IA
#Seulement après le traitement du prompt que la ligne peut être vidée. 
#Les détails techniques sont archivés dans historique.md.


#---PROMPTS NON TRAITÉ---
Peux-tu permettre aux administrateurs de supprimer des entrées de l'historique des sessions ?
ajoute une case à cocher "visite mystère" sur les fiches partenaires. Ceci entoure la fiche partenaire d'un contour rayé orange/bleu.
    - Si cette case est cochée par un profile "employee" alors elle apparait avec son nouveau statut dans l'onglet "partenaire" et reste éditable.
    - Si c'est fait par un profile "company", elle apparait avec son nouveau dans les onglets "partenaires" des employee mais n'est plus éditable.
    - ajouter un action.
ajoute un trigger dans "make a tour" pour assurer un suivi du client:
    - case à cocher: "suivre" qui enclenche un 
Ajoute un bouton de création de Employee ID dans le formualire d'ajout d'un membre du staff
Peux-tu ajouter une action dans le journal d'activité chaque fois qu'un administrateur génère un rapport pour un autre utilisateur ?
Maintenant, ajoute la possibilité de visualiser ce rapport directement dans une modale au lieu de le télécharger.
Maintenant, rendons le widget d'alerte cliquable pour afficher la liste complète des employés sans ID dans une modale.
Montre-moi comment le `user_handler` pourrait implémenter la méthode `get_staff_list` pour inclure le `log_level`.
- Pour rendre la consultation du journal d'audit plus directe et intuitive, on pourrait créer un onglet ou une section dédiée "Audit & Gouvernance" pour les administrateurs. Cela permettrait de séparer clairement l'historique des sessions de travail de l'audit de sécurité complet, avec des filtres avancés (par utilisateur, par type d'action, par période).
Comment pourrais-je ajouter une confirmation avant de lancer une "Réinitialisation d'usine" ?
Comment l'interface utilisateur pourrait-elle notifier l'utilisateur qu'elle est en mode sans échec ?
Dans `databaseTab.js`, peux-tu ajouter un bouton pour effacer l'historique des requêtes SQL ?

#---PROMPTS TRAITÉ---
Peux-tu ajouter une section "Session" dans l'onglet Paramètres pour activer/désactiver la restauration automatique ? [FAIT]
Maintenant, fais en sorte que l'état des filtres de l'onglet Partenaires soit aussi sauvegardé et restauré.[FAIT]
Peux-tu implémenter la logique backend pour l'upload d'image (`importImageFile`) ?[FAIT]
Maintenant, ajoutons une colonne à la table `users` pour stocker la date de création de l'ID Employé et affichons-la.[FAIT]
Peux-tu faire en sorte que la génération de l'ID Employé soit enregistrée dans le journal d'activité ?[FAIT]
Maintenant, implémentons la logique backend pour `generate_employee_id` dans `auth_handler.py` et mettons à jour la base de données.[FAIT]
Le employee ID peut remplacer le login dans l'authentification du splashscreen. l'user peut entrer son login ou son EmpID puis son mot de passe.[FAIT]





#Section
====================================================================
=====================| STATUT MIGRATION 30-04-2026 |====================
====================================================================

## ✅ Vérifications Complétées (20-05-2026 @ 14:00)

| Élément | Statut | Détails |
|---------|--------|---------|
| Workspace dans /TATDatas | ✓ CONFIRMÉ | Tous les projets (TATBooker, tat.co.za, TATMetters) bien placés |
| TATBooker enfant de TATDatas | ✓ CONFIRMÉ | Chemin: `c:\Users\boris\Desktop\partage_butt\TAMBO\TATDatas\TATBooker` |
| .venv Actif | ✓ CONFIRMÉ | Environment complet (Lib, Scripts, Include, pyvenv.cfg) |
| Branch Git | ✓ CONFIRMÉ | `main` actif, synchro avec `origin/main` |
| Version Logicielle | V2.90 | Architecture Lean & Splash/Auth V2 terminée |
| Architecture Core | ✓ STABLE | Migration SoC terminée |
| `.env` et `.env.hash` | ✓ CRÉÉS | Reset intégrité executé avec succès |
| Workspace multi-projet | ✓ CONFIGURÉ | 3 projets (TATBooker/Python, tat.co.za/Web, TATMetters/Services) |
| `database_manager.py` | ✓ CORRIGÉ | Erreurs syntaxe try/except fixées, imports OK |
| Compilation Python | ✓ OK | Tous les modules compilent et s'importent |
| Splash & Auth Persistence| ✓ CONFIRMÉ | Timer 6s, Toggle "Remember Me" et bridge API validés |

## ⚠️ Actions Prioritaires (En Attente)

### Objectif 65 : Pipeline d'Acquisition & Télémétrie (Écosystème)
**Description** : Connecter le site vitrine `tat.co.za` au module CRM de TATBooker pour automatiser la capture de leads.
**Priorité** : HAUTE
- [x] **API Endpoint** : Créer une route sécurisée dans le bridge pour recevoir les formulaires "Devenir partenaire" (Point 16).
        - [x] Sous-étape 65.1 : Définition du Schéma de Données (Payload)
            Il s'agit de définir l'objet JSON que le site vitrine va envoyer au bridge. Champs recommandés : nom, email, telephone, localite, message, type_prospect (forcé à 'Partenaire').
        - [x] Sous-étape 65.2 : Enregistrement de la Route dans le Bridge (WebApi)
            Dans la logique de l'Objectif 64, le fichier infra/webapp/bridge.py (le routeur) doit exposer la méthode publique. Elle doit être protégée par un bloc try/except pour ne jamais faire crasher le moteur pywebview.
        - [x] Sous-étape 65.3 : Implémentation du Handler métier (ProspectHandler)
            Le fichier infra/webapp/handlers/prospect_handler.py doit traiter la requête.
            Validation : Vérifier le format de l'email et la présence des champs obligatoires.
            Classification : Injecter le tag "Web Lead" ou "Source: tat.co.za" pour la traçabilité.
        - [x] Sous-étape 65.4 : Persistance et Traçabilité (prospect_service.py)
            Mise à jour du service de données pour gérer l'insertion et l'audit. [FAIT]
        - [x] Sous-étape 65.5 : Système de Notification (Toast UI)
            Une fois le prospect inséré, le ProspectHandler doit appeler le UiDelegate pour notifier l'utilisateur de TATBooker en temps réel. C'est ici qu'on implémente le point 40 de l'Objectif 65 : ui_delegate.show_toast("Nouveau Lead Partenaire", f"Reçu de {email}", "info").
        - [ ] Sous-étape 65.6 : Tests d'Intégration (tat.co.za)
            Côté site vitrine, s'assurer que l'appel window.pywebview.api.execute('prospect', 'handle_web_lead', formData) est correctement lié au bouton de soumission du formulaire.

- [x] **Notification** : Implémenter le système Toast + Email pour l'alerte "Je souhaite être recontacté" (Point 40).
- [x] **Classification** : Intégrer le dictionnaire de mots-clés pour distinguer "Prospect Partenaire" de "Prospect Client" (Points 27, 28).
- [ ] **Engagement** : Formulaire de configuration de promotions et widget flux Instagram (#tambo) pour le site vitrine (Points 20, 21).
- [x] **Qualification** : Switch "Partner/Customer" enrichi dans le formulaire et système de dictionnaire éditable (Points 29, 33).
- [ ] **Collaboration** : Système de notes libres partagées sur les fiches prospects/partenaires (Point 38).
- [ ] **UX Vitrine** : Inversion Switch/Reset dans le panneau "Devenir partenaire" (Point 17).
- [ ] **Télémétrie** : Capturer le parcours utilisateur (User Walkthrough) du site vitrine vers le CRM (Points 22, 26).

### Objectif 70 : Gestion de Session Utilisateur Persistante [Backend Terminé]
**Description** : Implémenter un système de session qui sauvegarde l'état de l'application (onglet actif, données en cours) lorsque l'utilisateur termine son travail, et le restaure à la connexion suivante.
**Priorité** : MOYENNE
- [x] **Infrastructure Backend** : Mettre en place les services pour gérer l'état de la session.
    - [x] **Sous-étape 70.1** : Création du `SessionStateService` pour lire/écrire l'état dans un fichier JSON dédié par utilisateur.
    - [x] **Sous-étape 70.2** : Création du `SessionHandler` pour exposer les endpoints `save_state` et `clear_state` à l'interface web.
    - [x] **Sous-étape 70.3** : Intégration dans `AuthHandler` pour charger l'état de la session précédente au login.
    - [x] **Sous-étape 70.4** : Rendre le chemin de sauvegarde et l'activation de la restauration configurables via les paramètres.
- [ ] **Interface Utilisateur (Frontend)** :
    - [ ] **Sous-étape 70.5** : Ajouter un bouton "Fin de session" dans le Dashboard.
    - [ ] **Sous-étape 70.6** : Implémenter un compteur de temps de session visible à côté du bouton.
    - [ ] **Sous-étape 70.7** : Au clic sur "Fin de session", collecter l'état actuel de l'UI (onglet actif, données des formulaires, etc.) et l'envoyer au backend via `session_handler.save_state`.
    - [ ] **Sous-étape 70.8** : Au login, si `previous_state` est reçu, l'utiliser pour restaurer l'interface à son état précédent.
### Objectif 66 : Workflow "Make a Tour" Multi-Session
**Description** : Faire évoluer l'assistant de création de tour pour gérer plusieurs clients simultanément et faciliter la conversion devis.
**Priorité** : HAUTE
- [ ] **Ancrage CRM** : Bouton "Export to Tour Tab" pour basculer une fiche prospect vers une session de création (Point 30).
- [ ] **Multi-Tabs UI** : Implémenter des onglets verticaux dans l'assistant "Make a Tour" (un onglet par client/session) (Point 31).
- [ ] **Preview Commerciale** : Bouton "Fabriquer un devis" pour prévisualiser les calculs et marges avant PDF (Point 32).

### Objectif 67 : Polissage UI & Design System
**Description** : Finalisation des éléments cosmétiques et ergonomiques.
**Priorité** : MOYENNE
- [ ] **Branding** : Intégration du Favicon et du slogan dans le Header (Points 2, 15).
- [ ] **PDF Engine** : Refonte des templates de devis (Logo, Mentions légales, Multi-devises) (Point 10).
- [ ] **Responsive** : Ajustement des ratios de fenêtres et masquage dynamique d'émojis (Géo-Gating) (Points 13, 47).
- [ ] **Design System** : Moteur de motifs procéduraux (Wax/8-bit) et correction visuelle des conic-gradients (Points 7, 12).
- [ ] **Config API** : Interface de saisie des clés Google/Bing Maps dans l'onglet Paramètres (Point 14).
- [ ] **Aide contextuelle** : Implémenter les infobulles "What if ?" expliquant l'impact des actions (Point 36).
- [ ] **Internationalisation** : Support multilingue (FR/EN/NL) pour l'interface et la confection des devis (Points 41, 42).

## 🏁 Statut de Validation
| Tâche | Statut |
| :--- | :--- |
| Archiver Obj 53/55 dans historique.md | ✅ TERMINÉ |
| Build PyInstaller (via script ou python -m) | ⏳ À TESTER |
| Validation ROOT_DIR & DB Imports | ✅ RÉUSSI |
| Full App Launch (Bêta Test) | 🔄 EN COURS |

#Section
====================================================================
=====================| GUIDE UTILISATEUR (TRANSFÉRÉ) |===============
====================================================================
**Statut** : La stratégie documentaire et les prompts Copilot ont été migrés vers `_ECOSYSTEM/ROADMAP_TAT_ECOSYSTEM.md`.

- [ ] Lancer la génération via la **Doc Factory** centrale.
- [ ] Documenter spécifiquement les flux : Synchro Calendrier / Mode Discret / Recalcul Prix.
- [ ] Mettre à jour `GUIDE_UTILISATEUR.md` suite à la V2.85.

#Section
====================================================================
==========================| POST-RELEASE |==========================
====================================================================
**Statut** : La stratégie documentaire et les prompts Copilot ont été migrés vers `_ECOSYSTEM/ROADMAP_TAT_ECOSYSTEM.md`.

- [ ] Lancer la génération via la **Doc Factory** centrale.
- [ ] Documenter spécifiquement les flux : Synchro Calendrier / Mode Discret / Recalcul Prix.
- [ ] Mettre à jour `GUIDE_UTILISATEUR.md` suite à la V2.85.
