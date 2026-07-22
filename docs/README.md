# TATBooker

TATBooker est une solution de gestion centralisée pour la création, la validation et le suivi des disponibilités touristiques, conçue pour accompagner les équipes commerciales et opérationnelles dans la préparation de voyages et de réservations.

## Nouveautés de la version
Version actuelle : V3.00

- Stabilisation complète du démarrage : suppression des vestiges de l'ancienne architecture (`WebApi`), réécriture propre de `main_webapp.py` autour de `AppController` + `Bridge`.
- Authentification web fonctionnelle : correction du bridge pywebview 6.x (`js_api` dans `create_window`), méthodes directes `login`/`getCurrentUser`/`is_backend_ready` exposées sur le bridge.
- Tous les handlers enregistrés : `auth`, `settings`, `dashboard`, `partners`, `prospects`, `tour` — tous les onglets chargent leurs données correctement.
- Correction des settings : résolution du `user_id` par catégorie (`Company`/`Editor` → 0, `Employee` → session courante).
- Corrections runtime : `get_root_dir()`, `_fetch_json_from_url(url)`, `register_handler()`, `get_stats()` manquants ajoutés.

## Fonctionnalités clés
- Gestion des partenaires et de l'inventaire des disponibilités.
- Assistant de création de tour guidé, étape par étape.
- Contrôle des conflits de disponibilité via l'interface web.
- Authentification et gestion des rôles : Admin, Company, Editor, Employee.
- Calcul de prix dynamique avec marge agence et arrondi intelligent.
- Support multi-devises et conversion en temps réel.
- Audit trail des actions utilisateur.
- Validation des données métier et mode discret pour les prix sensibles.
- Gestion de configuration, prospects, facturation et tours sauvegardés.

## Architecture du projet
L'application est structurée par couches pour faciliter la maintenance et l'évolution :

- core : logique métier et calculs.
- datas : accès aux données avec support SQLite et PostgreSQL.
- infra : services système, authentification, sessions, fenêtres et orchestration UI.
- infra/webapp : handlers, session manager, window manager et UI delegate.
- integrations : connexions externes (Google, Outlook, ICS, images, etc.).
- webapp : interface utilisateur basée sur HTML/CSS/JS via Pywebview.
- scripts : utilitaires de configuration, maintenance et migration.

## Sécurité et gouvernance
- Protection des données sensibles avec logique RGPD et géo-gating.
- Intégrité documentaire et traçabilité via signatures et journalisation.
- Gestion granulaire des droits avec mécanismes RBAC et accès temporaires audités.
- Console de diagnostic et logs structurés pour le suivi des opérations.

## Prérequis
- Python 3.10 ou supérieur
- pip installé

## Installation
1. Cloner le dépôt :
   ```bash
   git clone <repo-url>
   cd TATBooker
   ```
2. Créer un environnement virtuel :
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
3. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
4. Configurer l'environnement :
   ```bash
   python scripts/setup_env.py
   ```

Ce script génère le fichier .env ainsi que la clé de chiffrement nécessaire au démarrage.

## Configuration de la base de données
### SQLite (par défaut)
- Base locale simple et prête à l'emploi.
- Fichier principal : tatbooker.db.

### PostgreSQL (optionnel)
Pour activer PostgreSQL, définir les variables suivantes dans .env :

```bash
DB_HOST=localhost
DB_PORT=5432
DB_USER=tatbooker_user
DB_PASSWORD=motdepasse
DB_NAME=tatbooker
```

La détection automatique bascule vers PostgreSQL si ces paramètres sont présents.

## Démarrage
Depuis la racine du projet :

```bash
python main_webapp.py
```

Au premier lancement, l'application initialise automatiquement la base SQLite et crée les structures nécessaires.

## Scripts utiles
- python scripts/setup_env.py : création du fichier .env et génération de la clé de chiffrement.
- python scripts/setup_prospects_db.py : création de la table prospects.
- python scripts/setup_tours_db.py : création de la table tours_valides.
- python scripts/reset_users.py : réinitialisation des comptes utilisateurs si ce script est disponible.

## Documentation
- [GUIDE_UTILISATEUR.md](GUIDE_UTILISATEUR.md)
- [roadmap.md](roadmap.md)
- [historique.md](historique.md)
- [.gitattributes](.gitattributes)

## Notes de livraison
- Le dépôt inclut désormais une configuration de diff GitHub via [.gitattributes](.gitattributes) pour améliorer la lisibilité des changements.
- La documentation a été alignée sur l'état actuel du projet pour faciliter les revues et les prochains commits.
