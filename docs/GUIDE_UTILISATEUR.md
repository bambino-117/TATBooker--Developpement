# Guide Utilisateur - TATBooker

## 📑 Sommaire

1. Présentation de l'application
2. Installation et lancement
3. Connexion et rôles utilisateur
4. Structure de l'interface
   - 4.5 Onglet Base de Données
   - 4.6 Onglet Personnel (Gestion des Employés)
5. Gestion des disponibilités
6. Gestion des données et Tarification
7. Sécurité et Confidentialité
8. Personnalisation Avancée (Templates)
9. Résolution de problèmes
10. Support et documentation

## 1. Présentation de l'application

TATBooker est une solution de gestion centralisée des disponibilités touristiques et de création de parcours. L'application permet de gérer les partenaires (hôtels, activités), de détecter les conflits de réservation, de créer et sauvegarder des tours, et de piloter la tarification.
L'interface utilisateur est désormais une application web moderne (HTML/CSS/JS) intégrée dans une fenêtre native grâce à Pywebview.

### Fonctions principales
- Gestion des partenaires et du catalogue de disponibilités.
- Assistant "Make a Tour" pour construire des parcours cohérents.
- Détection des conflits de disponibilité.
- Authentification multi-rôles (`Admin`, `Company`, `Editor`, `Employee`).
- Calcul de prix dynamique avec marge agence et arrondi intelligent.
- Gestion multi-devises (EUR, ZAR, etc.).
- Journal d'audit des actions utilisateur.
- Mode discret pour masquer les informations sensibles.
- Moteur de recommandation intelligent (UCB1).

## 2. Installation et lancement

### Prérequis
- Python 3.10 ou plus récent.
- `pip` installé.
- Optionnel : un environnement virtuel Python.

### Installation
1. Ouvrir un terminal dans le dossier du projet.
2. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
3. Créer le fichier de configuration :
   ```bash
   python scripts/setup_env.py
   ```
   Ce script génère :
   - le fichier `.env`
   - la clé de chiffrement `secret.key`
   - le fichier de contrôle d'intégrité `.env.hash`

4. (Optionnel) Ajouter des partenaires de démonstration :
   ```bash
   python scripts/insert_fictitious_partners.py
   ```

### Démarrage de l'application

Lancer l'application principale (ceci ouvrira la fenêtre de l'interface web) :
```bash
python main_webapp.py
```

### Initialisation automatique
- Au premier lancement, l'application crée automatiquement la base de données SQLite `tatbooker.db` et les tables nécessaires.
- Si aucun compte `admin` n'existe encore, un compte administrateur par défaut est initialisé avec :
  - `username` : `admin`
  - `password` : `root`

## 3. Connexion et rôles utilisateur

TATBooker utilise un système d'authentification avec rôles :
- `Admin` : accès total.
- `Company` : gestion de l'entreprise et des ressources.
- `Editor` : modification des contenus et des partenaires.
- `Employee` : accès métier limité.

### Demande d'accès temporaire (One-Time Access)
Les profils `Employee` peuvent solliciter un accès ponctuel aux onglets verrouillés (Partenaires/Prospects) via un bouton dédié dans les paramètres. Le profil `Company` reçoit une notification pour valider une session d'accès éphémère.

Chaque rôle détermine l'accès aux sections, aux actions de tarification et aux données sensibles.

## 4. Structure de l'interface

L'interface est organisée autour de plusieurs onglets principaux.

### 4.1 Partenaires
- Affiche les partenaires enregistrés et leurs informations.
- Permet de filtrer et trier par localité, prix, type, hashtags, etc.
- Donne accès aux détails de contact, localisation, tarifs et disponibilité.
- **Gestion Documentaire** : Possibilité d'attacher le scan du contrat signé (PDF/Image). L'accès au document est restreint selon le rôle et la zone géographique.
- **Open Data** : Possibilité d'importer des datasets externes (Kaggle) via le service dédié.

### 4.2 Tour
- Assistant de création de parcours étape par étape.
- Sélectionne les logements, activités et dates.
- Vérifie la cohérence des plannings et des disponibilités.
- **Smart Ranking** : Les partenaires sont triés par un algorithme IA (UCB1) qui alterne entre les succès passés et les nouveaux prestataires (Badges "Nouveau" ou "Suggéré").

### 4.3 Paramètres
- Configure les paramètres de l'application et de l'entreprise.
- Gère les devises, profils utilisateur, thèmes, templates et préférences.
- Active le mode discret pour masquer les colonnes sensibles.
- **Accès à l'aide** : C'est également ici que vous trouverez les boutons pour consulter ce guide ou l'exporter en PDF.

### 4.4 Dashboard
- Affiche les statistiques et les éléments de suivi métier.
- Regroupe les informations administratives et les alertes.

### 4.5 Onglet Base de Données (Profil `Company`)

Cet onglet, réservé aux profils `Company`, offre des outils puissants pour superviser l'état de la base de données et effectuer des opérations de maintenance.

#### Indicateurs de Santé
Des cartes statistiques vous donnent un aperçu rapide de l'état du système :
- **Santé du Système** : Affiche le moteur de base de données utilisé (SQLite/PostgreSQL) et la taille actuelle du fichier.
- **Volume de Données** : Indique le nombre d'enregistrements dans les tables principales (partenaires, prospects, etc.).

#### Actions de Maintenance
Une série de boutons vous permet d'effectuer des actions directes :
- **Optimiser le stockage (Vacuum)** : Réorganise le fichier de la base de données pour réduire sa taille et améliorer les performances.
- **Exporter en CSV** : Crée une copie de toutes les tables principales au format CSV dans le dossier `/exports`.
- **Importer CSV** : Ouvre une boîte de dialogue pour importer un fichier CSV et mettre à jour la liste des partenaires.
- **Générer Comptes Test** : Injecte un jeu de comptes utilisateurs de test pour les démonstrations ou la formation.

#### Console SQL (Lecture Seule)
Une console interactive vous permet d'inspecter les données brutes de votre application en exécutant des requêtes SQL.
- **Sécurité** : Pour des raisons de sécurité, seules les requêtes de lecture (`SELECT`) sont autorisées. Toute tentative de modification (`UPDATE`, `DELETE`, etc.) sera bloquée.
- **Historique** : La console mémorise automatiquement les 5 dernières requêtes que vous avez exécutées. Cliquez sur un bouton de l'historique pour réutiliser une requête instantanément.

Cet outil est particulièrement utile pour le diagnostic avancé ou pour extraire des informations très spécifiques qui ne sont pas disponibles via l'interface standard.

### 4.6 Onglet Personnel (Gestion des Employés)

Cet onglet vous permet de gérer les fiches de vos employés. En plus des informations de base, les profils `Company` et `Admin` ont accès à des fonctionnalités avancées pour la gestion des ressources humaines.

#### Gestion des Données Sensibles (Profils `Company` & `Admin`)

Pour des raisons de conformité et de sécurité, certaines informations personnelles des employés sont considérées comme sensibles.

- **Champs Protégés** : Les champs tels que le **Pays de résidence**, la **Date d'embauche**, la **Date de naissance** et le **Numéro de Sécurité Sociale** ne sont visibles et modifiables que par les managers autorisés. Le numéro de sécurité sociale est stocké avec un chiffrement fort.

- **Badge Interactif "Données sensibles"** :
  - Dans la liste du personnel, un badge vous indique quels employés ont des données sensibles enregistrées.
  - Sur la fiche détaillée d'un employé, ce badge est cliquable. Par défaut, les informations sont masquées. Cliquez sur le badge pour les **révéler**. Un nouveau clic les masquera à nouveau.

- **Journalisation d'Audit** : Chaque fois qu'un manager clique sur le badge pour consulter les données sensibles d'un employé, une entrée est **automatiquement créée dans le journal d'audit**. Cela garantit une traçabilité complète de qui a accédé à quelle information et à quel moment.

#### Gestion de la Rémunération (Profils `Company` & `Admin`)

La section "Rémunération" de la fiche employé a été conçue pour offrir flexibilité et contrôle.

- **Commission de Vente (%)** : Vous pouvez définir un pourcentage de commission sur les ventes pour chaque employé.

- **Taux Horaire Brut & Verrouillage** :
  - Le champ "Taux Horaire Brut" est accompagné de la devise correspondante au pays de l'employé.
  - **Verrouillage automatique** : Une fois ce champ rempli et sauvegardé, il se verrouille automatiquement pour éviter les modifications accidentelles.
  - **Déverrouillage** : Seuls les utilisateurs avec le profil `Company` peuvent déverrouiller ce champ en cliquant sur l'icône de cadenas <i class="fas fa-lock"></i>. Cette action est enregistrée dans le journal d'audit.

- **Aide à la Décision** :
  - **Bouton d'aide <i class="fas fa-question-circle"></i>** : À côté du taux horaire, ce bouton lance une recherche Google contextuelle pour "salaire minimum" en fonction du pays de l'employé et du secteur d'activité de votre entreprise (défini dans les Paramètres).
  - **Lien vers la source légale** : Sous le champ "Pays", un bouton vous redirige vers le site de l'autorité fiscale locale pour des informations détaillées.


## 5. Gestion des disponibilités et synchronisation

### Synchronisation des calendriers
- L'application peut connecter des services de calendrier externes.
- Les intégrations sont gérées par les modules `integrations/google_calendar.py`, `integrations/outlook_calendar.py` et `integrations/ics_service.py`.
- Les synchronisations sont déclenchées depuis l'interface.

### Détection des conflits
- Le système analyse les plages horaires et signale les chevauchements.
- Les conflits sont affichés visuellement pour aider à la décision.

## 6. Gestion des données

### Ajouter ou modifier un partenaire
- Utiliser le formulaire dédié pour renseigner les informations du partenaire.
- Vérifier les champs obligatoires : nom, type, contact, localité, tarifs.

### Tarification
- Le prix public et le prix TAT sont calculés selon la marge agence.
- Les conversions de devises sont gérées en temps réel dans les formulaires.
- Le système prend en charge l'arrondi intelligent pour les tarifs finaux.

### Tables supplémentaires
- `scripts/setup_prospects_db.py` : crée la table `prospects` pour le suivi commercial.
- `scripts/setup_tours_db.py` : crée la table `tours_valides` pour persister les parcours.

## 7. Sécurité et confidentialité

### Mode discret
- Permet de masquer les colonnes financières en présentation.
- Utile pour partager l'écran sans exposer les marges ou les coûts internes.

### Protection des Données et Géo-gating
- **Localisation Europe** : Si l'utilisateur est détecté en zone Europe, certaines fonctionnalités de visibilité (statuts employés, scans de contrats) sont automatiquement restreintes ou soumises à une journalisation renforcée pour respecter la confidentialité (RGPD).
- **Intégrité Documentaire** : Chaque contrat importé fait l'objet d'un calcul d'empreinte numérique (SHA256). Toute modification manuelle du fichier sur le disque sera détectée et signalée.

### Intégrité du fichier `.env`
- Le fichier `.env` est vérifié au démarrage pour détecter toute modification non autorisée.
- Si la vérification échoue, l'application affiche une alerte et bloque l'accès.

### Cycle de vie des comptes
- Les administrateurs peuvent créer des comptes avec mots de passe temporaires.
- L'application intercepte la connexion pour forcer la définition d'un mot de passe robuste (8+ car., 1 chiffre).

### Contrôle de la Journalisation des Employés (Profil `Company`)

En tant que manager (`Company`), vous disposez d'un outil de gouvernance puissant pour ajuster le niveau de journalisation des activités de vos employés. Cette fonctionnalité vous permet de trouver le juste équilibre entre la supervision nécessaire pour la sécurité et le support, et le respect de la confidentialité.

**Comment ça marche ?**
- **Interface** : Dans l'onglet "Personnel", une colonne "Niveau de Journalisation" vous permet de choisir pour chaque employé entre deux modes :
  - **Réduit (Défaut)** : Seules les actions critiques (connexion, suppression, modification de droits) sont enregistrées. C'est le mode standard qui respecte la confidentialité des opérations quotidiennes.
  - **Complet** : Toutes les actions, y compris les consultations de fiches ou la navigation, sont enregistrées. Ce mode est utile pour le support technique ou en cas de suspicion d'activité anormale.

**Règles importantes :**
- Les actions jugées **critiques** pour la sécurité sont **toujours enregistrées**, quel que soit le réglage.
- Si vous utilisez le **mode Sudo** pour vous connecter à la place d'un employé, toutes vos actions sont systématiquement journalisées avec le niveau de détail maximal pour garantir une traçabilité totale.

### Stockage et Consultation des Logs

Pour garantir la traçabilité, la sécurité et faciliter le débogage, TATBooker enregistre les informations à plusieurs niveaux. Tous les logs seront à terme consultables de manière unifiée depuis la console de l'application.

1.  **Journal d'Audit en Base de Données (Pour la Gouvernance)**
    *   **Quoi ?** Toutes les actions métier importantes des utilisateurs : connexions, modifications de données (partenaires, utilisateurs), changements de configuration, etc. C'est la source de vérité pour savoir "qui a fait quoi".
    *   **Où ?** Dans la base de données principale, au sein de la table `audit_trail`.
    *   **Pour qui ?** Les administrateurs et managers (`Admin`, `Company`) qui ont besoin de superviser l'activité.

2.  **Journal de Session Local (Pour le Diagnostic Complet)**
    *   **Quoi ?** Un fichier texte qui centralise **tous les événements** : les messages techniques du backend (erreurs, avertissements) ET, si l'option est activée, une copie de toutes les actions du journal d'audit.
    *   **Où ?** Dans le dossier `logs/` à la racine du projet, dans le fichier `session.log`.
    *   **Pour qui ?** Les techniciens pour un diagnostic complet, et les utilisateurs souhaitant une archive locale de leurs actions.
    *   **Activation** : Par défaut, ce journal local est activé pour tous les utilisateurs. Vous pouvez le désactiver dans **Paramètres > Général > "Journaliser les actions dans un fichier local"**.

3.  **Journal d'Urgence (Filet de sécurité)**
    *   **Quoi ?** Uniquement les erreurs critiques qui surviennent si l'application plante de manière inattendue.
    *   **Où ?** Dans le fichier `logs/emergency_crash.log`.
    *   **Pour qui ?** Uniquement pour l'analyse post-mortem par les développeurs.

4.  **Fichiers d'État de Session (Pour l'Expérience Utilisateur)**
    *   **Quoi ?** L'état de l'interface utilisateur (ex: onglet actif, filtres appliqués) pour permettre la restauration de session.
    *   **Où ?** Dans le dossier `data/sessions/`, avec un fichier JSON par utilisateur.
    *   **Pour qui ?** Le système lui-même, pour améliorer la fluidité de l'expérience utilisateur.

**En résumé :**
- **Pour un audit métier rapide via l'interface** : utilisez la fonction "Consulter l'historique des sessions".
- **Pour un diagnostic technique ou une archive complète** : consultez le fichier `logs/session.log`.

#### Comment consulter le Journal d'Audit ?

Il existe deux manières de consulter le journal d'audit (`audit_trail`) depuis l'interface :

**1. Vue "Historique des Sessions" (Méthode Standard)**
- **Pour qui ?** `Admin`, `Company`.
- **Où ?** Dans l'onglet **Paramètres**.
- **Comment ?** Cliquez sur le bouton **"Consulter l'historique des sessions"**. Une fenêtre s'ouvrira avec les dernières activités et un bouton **"Exporter en CSV"** pour un rapport complet.

**2. Vue "Worksheet" par Employé**
- **Pour qui ?** `Company`.
- **Où ?** Dans l'onglet **Personnel**, via le bouton <i class="fas fa-file-alt"></i> sur la ligne d'un employé.
- **Comment ?** Affiche l'historique d'un employé spécifique, avec les mêmes options d'export multi-format.

**2. Console de Diagnostic (Méthode Avancée)**
- **Pour qui ?** `Admin`, `Editor`.
- **Où ?** C'est un accès caché ("Easter Egg").
- **Comment ?**
  1. Cliquez **5 fois rapidement** sur le logo TATBooker dans l'en-tête.
  2. Dans la console qui apparaît, tapez une requête SQL comme :
     ```sql
     SELECT * FROM audit_trail ORDER BY timestamp DESC LIMIT 100;
     ```
  3. Cliquez sur "Exécuter" pour voir les résultats bruts.

> **Note** : Cette console de diagnostic est un outil de bas niveau. Pour une consultation simple et sécurisée des données, il est désormais recommandé d'utiliser la **Console SQL** de l'onglet **Base de Données**.


## 8. Personnalisation Avancée : Gestion des Templates

TATBooker vous permet de personnaliser entièrement l'apparence des documents que vous générez (devis, factures, etc.) grâce à un puissant système de templates.

Vous trouverez cette fonctionnalité dans **Paramètres > Gestion des Templates**.

### Le Principe : Héritage et Surcharge

Le système repose sur une idée simple :
1.  **Templates de Base** : L'application fournit des "squelettes" de documents (ex: `system/quote_base.html`).
2.  **Vos Templates Personnalisés** : Vous créez vos propres fichiers qui "héritent" de ces squelettes et ne modifient que les parties qui vous intéressent (le contenu, le logo, un message personnalisé).

Si vous ne créez aucun template personnalisé, l'application utilisera simplement ses templates de base.

### Gérer vos Templates

- **Importer Fichier** : Permet de téléverser un fichier de template (`.html`, `.md`, `.css`) depuis votre ordinateur vers le dossier `data/templates/` de l'application.
- **+ Nouveau Template** : Ouvre un éditeur en ligne pour créer un template directement dans l'application.

Une fois importés, vos templates apparaissent dans une liste. Pour chacun, vous pouvez :
- **Éditer** (<i class="fas fa-edit"></i>) : Ouvre le template dans l'éditeur en ligne.
- **Supprimer** (<i class="fas fa-trash-alt"></i>) : Supprime votre template personnalisé. L'application se rabattra alors sur le template système par défaut.

### L'Éditeur en Ligne

Lorsque vous créez ou éditez un template, une fenêtre modale s'ouvre avec un éditeur de texte.

- **Syntaxe Jinja2** : Vous pouvez utiliser la syntaxe du moteur de template Jinja2 pour insérer des variables (ex: `{{ quote.client_name }}`) ou définir des blocs.
- **Exemple de base** : Pour surcharger un devis, votre template pourrait commencer ainsi :
  ```jinja
  {% extends 'system/quote_base.html' %}
  {% block content %}
      <p>Ceci est le contenu personnalisé de votre devis.</p>
  {% endblock %}
  ```

## 9. Résolution de problèmes courants

### L'application ne démarre pas
- Vérifier que Python 3.10+ est installé.
- Vérifier que les dépendances sont installées : `pip install -r requirements.txt`.
- Exécuter `python scripts/setup_env.py` avant `main_webapp.py` si `.env` est absent.
- Consulter les messages d'erreur affichés dans le terminal.

### Les données n'apparaissent pas
- Vérifier la présence du fichier `tatbooker.db` dans la racine du projet.
- Relancer `python scripts/insert_fictitious_partners.py` pour charger des exemples.
- Vérifier que `database_manager.py` a bien initialisé les tables.

### Les images ou logos ne se chargent pas
- Vérifier les chemins de fichiers et les URL utilisés.
- L'interface utilise un chargement asynchrone pour réduire les blocages.

## 10. Support et documentation

- `README.md` : documentation d'installation et d'architecture.
- `roadmap.md` : suivi des développements et des priorités.
- `organisation du dossier.md` : description de la structure du projet.
- `fonctions_repertoire.md` : inventaire des fonctions Python et des modules.

---

*Guide utilisateur mis à jour le 29 juillet 2026 par Boris Vermaelen (TATDatas).*