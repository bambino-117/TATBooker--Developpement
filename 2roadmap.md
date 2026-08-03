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
- [x] Préparer le message de commit de la prochaine livraison.
- [x] Vérifier la cohérence des documents principaux avant validation finale.

## Phase 2.6 : DEBUGGAGE [EN COURS]
**Objectif 80 : Correction des régressions et bugs de l'interface Web**
- [X] **Erreur de Parsing (`settingsTab.js`)** (Point 1)
    - [x] **Analyse (Terminée)**: L'erreur se produit car une valeur de paramètre récupérée depuis le backend est `null` et est directement assignée à la propriété `.value` d'un champ de formulaire HTML.
    - [x] **Action Corrective (Terminée)**: Dans `settingsTab.js`, les opérateurs `||` ont été remplacés par l'opérateur de coalescence (`??`) dans le template de rendu. Cela garantit qu'une valeur `null` ou `undefined` est systématiquement remplacée par une chaîne de caractères vide ou '0', évitant ainsi l'erreur de parsing.
- [X] **Persistance de Session**: Assurer que le compteur de session de travail persiste correctement après une actualisation de la page. (Point 2)
    - [x] **Analyse (Terminée)**: Le compteur se réinitialisait car l'heure de début n'était pas stockée dans le `localStorage`.
    - [x] **Action Corrective (Terminée)**: La logique a été ajoutée dans `sessionWidget.js` pour utiliser le `localStorage` afin de sauvegarder (`startWorkSession`), restaurer (`checkExistingSession`) et nettoyer (`endWorkSession`) le timestamp de début de session.
- [X] **Logique du Bouton de Session**: Le bouton "Terminer la session" doit correctement remplacer "Démarrer la session" lorsque celle-ci est active. (Point 3)
    - [x] **Analyse (Terminée)**: La logique de bascule du bouton et la méthode `endWorkSession` étaient manquantes dans `SessionWidget.js`.
    - [x] **Action Corrective (Terminée)**: La méthode `endWorkSession` a été créée et la méthode `startWorkSession` a été mise à jour pour modifier dynamiquement le texte et l'attribut `onclick` du bouton, assurant une bascule correcte entre les deux états.
- [X] **Bascule de Thème**: Réactiver la fonctionnalité de changement de thème qui est actuellement inactive. (Point 4)
    - [x] **Analyse (Terminée)**: Le bouton dans `settingsTab.js` appelle `ThemeManager.toggleTheme()`. L'absence d'erreur indique que la fonction existe mais est inefficace, probablement une régression de la refactorisation V2.90.
    - [x] **Action Corrective (Terminée)**: La logique a été corrigée dans `webapp/js/managers/themeManager.js`. La classe `theme-dark` est maintenant appliquée sur `document.body` (au lieu de `documentElement`). La persistance du thème utilise désormais `ApiService` pour sauvegarder et charger le paramètre `active_theme` (catégorie `Employee`), au lieu du `localStorage`.
- [ ] **Modale des Logs de Session** (Point 5):
    - [x] **Analyse (Terminée)**: L'erreur `TemplateService.showCustomModal is not a function` est due à une refactorisation. La fonctionnalité de modale générique a été déplacée vers `ModalService.show`.
    - [x] **Action Corrective (Terminée)**: Remplacement de l'appel erroné par `ModalService.show` dans `settingsTab.js`, en adaptant la structure des paramètres pour correspondre à la nouvelle API du service.
- [ ] **Handler API 'system' manquant**:
    - [x] **Analyse (Terminée)**: L'enquête confirme que `infra/webapp/handlers/system_handler.py` a été créé (voir `historique.md` V3.0.9) mais n'a jamais été enregistré dans le bridge de l'API dans `main_webapp.py`.
    - [ ] **Impacts Identifiés**:
        - `settingsTab.js` : Bouton de modification du chemin de transfert P2P (Point 6).
        - `settingsTab.js` : Boutons "Consulter" et "Exporter" du guide utilisateur (Point 8).
    - [x] **Action Corrective (Terminée)**: Le `SystemHandler` a été enregistré dans `main_webapp.py`, rendant ses fonctionnalités (guide utilisateur, etc.) de nouveau accessibles à l'API.
- [ ] **Formulaire d'Ajout d'Utilisateur** (Point 7):
    - [x] **Analyse (Terminée)**:
        - **Logique d'ajout**: L'échec est probablement dû au système de licence (V2.97) qui bloque la création si la limite de "sièges" est atteinte. Le frontend ne gère pas l'erreur retournée par le backend.
        - **Bouton "Annuler"**: Le bouton est inopérant car la modale utilise une implémentation obsolète.
    - [x] **Action Corrective (Terminée)**:
        - La modale de création d'utilisateur dans `StaffTab.js` a été migrée vers le `ModalService` standard.
        - Le bouton "Annuler" est désormais fonctionnel et ferme correctement la modale.
        - La logique de création intercepte et affiche maintenant les erreurs spécifiques retournées par le backend (ex: "Limite de sièges atteinte"), améliorant le feedback utilisateur.
- [ ] **Améliorations UI/UX** (Point 9):
    - [X] **Déplacement d'éléments UI (Point 9)**:
        - [x] **Action Corrective (Terminée)**: Dans `webapp/index.html`, les éléments `#user-display` et `#connection-status` ont été déplacés du header vers la barre de statut.
        - [x] **Action Corrective (Terminée)**: Dans `styles.css`, des styles spécifiques ont été ajoutés pour que ces éléments s'affichent correctement dans la barre de statut (taille de police, padding, couleur).
    - [ ] **Style des Notifications (Point 9)**:
        - [x] **Action Corrective (Terminée)**: Dans `styles.css`, le style des `.toast` a été revu pour un fond semi-opaque plus contrasté, des bords arrondis et une animation d'entrée/sortie plus douce.
    - [ ] **Sélecteur de Statut Utilisateur**:
        - [ ] Le sélecteur de statut (`En travail`, `En pause`, etc.) doit être désactivé (grisé) par défaut.
        - [x] **Action Corrective (Terminée)**: La logique a été ajoutée dans `sessionWidget.js` pour activer/désactiver le sélecteur au début/fin d'une session de travail.
    - [ ] **Intégration P2P du Statut Utilisateur**:
        - [x] **Analyse (Terminée)**: L'intégration nécessite des modifications à la fois sur le frontend et le backend pour propager le changement de statut sur le réseau P2P.
        - [x] **Action Corrective (Frontend - Terminée)**:
            - Dans `sessionWidget.js`, un écouteur d'événement a été ajouté sur le sélecteur `#user-status-select`.
            - Au changement, il appelle la méthode `ApiService.call('p2p', 'update_status', { status: newStatus })`.
        - [ ] **Action Corrective (Backend)**:
            - Dans `p2p_handler.py`, créer une nouvelle méthode `update_status` qui relaie le statut au `P2PDiscoveryService`.
            - Dans `p2p_discovery_service.py`, stocker le statut de l'utilisateur et l'inclure dans le message de broadcast UDP.
        - [ ] **Action Corrective (Affichage)**:
            - Mettre à jour le `dashboardTab.js` pour récupérer et afficher le statut de chaque utilisateur dans le widget "Utilisateurs en Ligne".
- [X] **Erreur d'encodage SQL (`analytics_service.py`)**: Corrigé en forçant l'encodage `utf-8-sig` à la lecture des fichiers Markdown dans `system_handler.py`. Cela assure une interprétation correcte des caractères spéciaux comme 'é'.
- [X] **Argument `dict_factory` inattendu (`analytics_service.py`)**: Corrigé en supprimant l'argument `dict_factory` de l'appel à `execute_query`. La `row_factory` est déjà configurée au niveau de la connexion pour retourner des dictionnaires.

# --- PHASE 1 : CONSOLIDATION & CORE (PRÉ-BETA) ---
> **STATUT : TERMINÉE (V2.98)**

# --- PHASE 2 : EXPANSION (BETA / POST-BETA) ---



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

# Objectif 34 : Options de négociations dans les segments de ventes "make a tour" [SUSPENDU]
***Description** : Implémenter une fonction de négociation de prix au profil "Employee" et "Company" sous la forme d'un bouton dans le processus de booking qui applique un tarifs recalculé par % diminutif ou par abaissement à la dizaine, centaine, miliers inférieur(e). La prémièr idée est une case à cocher dans la tuile étendue dans l'espace tarif ou dans les appels de bookings via l'app. Quoiqu'il en soit, le partenaire est averti qu'un prix veut être négocié et a un délai raisonnable pour réagir, sans quoi, la négociation est nulle et le prix ramené au prix normal. 
- [ ] **Réflexion**: par quel canal le partenaire peut il être informé d'un prix à négocier?
- [ ] **Template**: un template par cas de figure dans /assets/templates/templates/pricing/
 - [x] **Infrastructure** : Extension de `TourManager` et mise à jour SQL pour la persistance des champs de négociation. [TERMINÉ]

# Objectif 40 : Options de négociations des tarifs préférentiels (Renewal)
*** Description** réservé au profil company, lors d'un renewal de contrat de partenariat, le profil company peut éditer un template avec des reductions améliorées sur base de contrats en cours. Le template est prérempli/prédéfini dans /assets/.

# --- PHASE 3 : MAINTENANCE & POLISSAGE (POST-RELEASE) ---

### Objectif 69 : Personnalisation des Templates de Documents
**Description** : Permettre à l'utilisateur (profil `Company`) de spécifier son propre dossier de templates pour les devis, factures et autres documents PDF.
- [X] **UI (SettingsTab)** : Ajouter un champ dans les paramètres pour sélectionner un dossier contenant les fichiers `quote_template.html`, `invoice_template.html` et `templatedoc.css`.
- [X] **Core (BillingService)** : Modifier le service pour qu'il utilise le chemin défini dans les paramètres, avec un fallback sur le dossier `assets/templates/` par défaut.
- [X] **Documentation** : Mettre à jour le `GUIDE_UTILISATEUR.md` pour expliquer comment créer et utiliser des templates personnalisés.
- [ ] **Sécurité** : Valider que le dossier sélectionné contient bien les fichiers attendus avant de sauvegarder le paramètre.

### Objectif 75 : Écosystème Peer-to-Peer (P2P) via Employee ID
**Description** : Développer un ensemble de fonctionnalités de collaboration directe entre utilisateurs, en utilisant l'Employee ID comme identifiant unique pour établir des connexions P2P.
**Note de Versionning** : Cette fonctionnalité représente une avancée majeure et sera publiée sous la version `V3.1.x`.
- [X] **Étape 1 : Infrastructure (Discovery Service)**
    - [X] **Backend** : Créer `core/p2p_discovery_service.py` pour gérer la présence des utilisateurs sur le réseau. (Implémentation du broadcast UDP)
    - [X] **Backend** : Créer `infra/webapp/handlers/p2p_handler.py` pour exposer la liste des utilisateurs en ligne.
    - [X] **Backend** : Mettre à jour `main_webapp.py` pour lancer le service de découverte dans un thread séparé.
    - [X] **Frontend** : Modifier `webapp/js/components/dashboardTab.js` pour ajouter un widget "Utilisateurs en Ligne" et appeler le nouveau handler.

- [X] **Étape 2 : Messagerie Instantanée Simplifiée**
    - [X] **Backend** : Étendre `core/p2p_discovery_service.py` pour inclure une logique de communication par sockets pour les messages.
    - [X] **Frontend** : Créer un nouveau composant `webapp/js/components/ChatWindow.js` pour l'interface de chat flottante.
    - [X] **Frontend** : Créer un nouveau manager `webapp/js/managers/P2PManager.js` pour gérer l'état des conversations et la communication avec le backend.
    - [X] **Frontend** : Mettre à jour `webapp/js/components/dashboardTab.js` pour que le clic sur un utilisateur ouvre une `ChatWindow`.

- [X] **Étape 3 : Échange de Fichiers P2P**
    - [X] **Backend** : Créer `core/p2p_file_transfer_service.py` pour gérer l'envoi et la réception de fichiers en P2P.
    - [X] **Backend** : Mettre à jour `core/settings_service.py` pour gérer le chemin du dossier de réception.
    - [X] **Frontend** : Ajouter une section dans `webapp/js/components/settingsTab.js` pour configurer le dossier de réception des fichiers.
    - [X] **Frontend** : Ajouter un menu contextuel "Envoyer à..." dans les onglets pertinents (ex: `PartnersTab.js`) qui interagira avec le `P2PManager`.

- [ ] **Étape 4 : Sécurité & Permissions**
    - [X] **Backend** : Renforcer `infra/webapp/handlers/p2p_handler.py` et `core/p2p_discovery_service.py` pour appliquer les règles de communication (`Employee` -> `Company` uniquement).
    - [X] **Backend** : Ajouter une méthode de médiation dans `p2p_handler.py` et journaliser l'action via `infra/activity_service.py`.
    - [X] **Frontend (UX de Médiation)** : Implémenter la logique de "tirer un fil" dans `webapp/js/components/dashboardTab.js` pour permettre au manager de créer des groupes de discussion.

- [ ] **Étape 5 : Documentation**
    - [X] **Guide** : Mettre à jour `docs/GUIDE_UTILISATEUR.md` avec de nouvelles sections dédiées à la messagerie, à l'échange de fichiers et à la gestion des permissions P2P.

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
- [ ] **Développement du Script Shell** : Créer un script PowerShell (`assets/scripts/win_debloat.ps1`) ciblant les services de télémétrie, de diagnostic et les tâches planifiées intrusives. (pour profile Admin et Editor seulement - à renseigner dans le guide comme option pour optimisation de machine hôte)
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
- [X] **Chiffrement Transparent** : `EncryptionService` créé (cryptography.fernet). Intégration dans `partner_service.py` en cours. [EN COURS]
- [X] **Schéma DB** : Migrer la table `partenaires` pour utiliser des colonnes suffixées `_encrypted` pour les données UBO.
- [ ] **Consentement RGPD** : Ajouter une case à cocher de consentement explicite dans `FormTab` lors de la saisie de données UBO.
- [X] **Audit Trail Renforcé** : Journaliser spécifiquement chaque consultation (VIEW) de données UBO avec l'ID utilisateur et le timestamp.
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



# Objectif 53 : Retouches de Polissage (Pré-Béta) [EN COURS]
- [X] **Branding** : Ajouter un favicon (.ico) à l'application Webview.
- [ ] **Focus** : Produire le guide spécifique pour l'onglet 'Make a Tour' avec schémas de flux de données (Point 3).
- [x] **Confort** : Ajouter un encadré dans le dashbord (all profiles) pour afficher le dernier partenaire acquis. 


# Objectif 23 : Terminal Isolé & Maintenance Bas Niveau[ABANDONDRE]
# Objectif 24 : Refonte Visuelle & Animations [COMPLETE]
# Objectif 55 : Orchestration Splashscreen & Chargement Différé [TERMINÉ]
# Objectif 60 : Démarrage sur Base de Données Isolée (init.db) [COMPLETE]
# Objectif 64 : Refactorisation de `main_webapp.py` – Élimination du God Object [TERMINÉ]
# Objectif 66 : Workflow "Make a Tour" Multi-Session [COMPLETE]
# Objectif 68 : Refactorisation de `app_controller.py` – Contrôleurs Spécialisés [TERMINÉ]
# Objectif 70 : Gestion de Session Utilisateur Persistante [Backend Terminé]
# Objectif 71 : Interface de Maintenance de la Base de Données (ETAPES DE DEV) [COMPLETE]
# Objectif 73 : Gestion de la Licence[COMPLETE]
# Objectif 72 : Gestion Avancée de la Rémunération [COMPLETE]
# Objectif 74 : Centralisation des Outils de Diagnostic [COMPLETE]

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
Crée une nouvelle tâche dans la roadmap pour permettre l'export des fiches employés en PDF.
Comment pourrions-nous ajouter un champ "Coordonnées" dans le formulaire partenaire pour sauvegarder le résultat du géocodage et éviter les appels répétés ?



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
- [ ] **Télémétrie** : Capturer le parcours utilisateur (User Walkthrough) du site vitrine vers le CRM (Points 22, 26). (TATBooker Web & TATBooker FallBack Web UI)

### Objectif 67 : Polissage UI & Design System
**Description** : Finalisation des éléments cosmétiques et ergonomiques.
**Priorité** : MOYENNE
- [X] **Branding** : Intégration du Favicon et du slogan dans le Header (Points 2, 15).
- [X] **PDF Engine** : Refonte des templates de devis (Logo, Mentions légales, Multi-devises) (Point 10).
- [ ] **Responsive** : Ajustement des ratios de fenêtres et masquage dynamique d'émojis (Géo-Gating) (Points 13, 47).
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

- [ ] Lancer la génération via la **Doc Factory** centrale.
- [ ] Documenter spécifiquement les flux : Synchro Calendrier / Mode Discret / Recalcul Prix.
- [ ] Mettre à jour `GUIDE_UTILISATEUR.md` suite à la V2.85.

#Section
====================================================================
==========================| POST-RELEASE |==========================
====================================================================

- [ ] Lancer la génération via la **Doc Factory** centrale.
- [ ] Documenter spécifiquement les flux : Synchro Calendrier / Mode Discret / Recalcul Prix.
- [ ] Mettre à jour `GUIDE_UTILISATEUR.md` suite à la V2.85.
