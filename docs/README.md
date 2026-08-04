# TATBooker - Solution de Gestion pour Agences de Voyage

![TATBooker Logo](webapp/assets/logo_tat_coloured.png)

TATBooker est une application de bureau multi-plateforme conçue pour les tour-opérateurs et les agences de voyage. Elle centralise la gestion des partenaires, la création de circuits, la planification, la facturation et la collaboration d'équipe dans une interface unique et moderne.

L'application est construite sur une architecture hybride robuste :
- **Backend** : Python
- **Frontend** : HTML, CSS, JavaScript
- **Pont** : `pywebview` pour une expérience de bureau native.

---

## 📑 Table des Matières

1.  Fonctionnalités Clés
2.  Installation
3.  Lancement de l'Application
4.  Architecture du Projet
5.  Documentation
6.  Roadmap

---

## ✨ Fonctionnalités Clés

- **Gestion CRM Complète** : Suivi des partenaires et prospects, gestion des contrats et des statuts.
- **Assistant de Création de Tours** : Interface multi-sessions pour construire plusieurs devis simultanément avec sauvegarde automatique.
- **Calendrier Interactif** : Planification visuelle des tours avec gestion des statuts et codes couleur.
- **Écosystème P2P** : Messagerie instantanée et transfert de fichiers entre utilisateurs sur le même réseau local.
- **Facturation & Personnalisation** : Génération de devis/factures PDF avec un système de templates personnalisables par l'utilisateur.
- **Gestion d'Équipe Avancée** : Rôles (`Admin`, `Company`, `Editor`, `Employee`), permissions granulaires et journal d'audit complet.
- **Mise à Jour Automatique** : Système intégré pour vérifier et appliquer les nouvelles versions de l'application.
- **Outils de Diagnostic** : Console SQL en lecture seule, gestionnaires de logs et outils de maintenance de la base de données.
- **Architecture Robuste** : Démarrage en mode sans échec, gestion des dépendances paresseuse et intégrité des configurations.

---

## 🚀 Installation

Suivez ces étapes pour mettre en place votre environnement de développement.

### 1. Prérequis

- **Python 3.10** ou une version plus récente.
- **pip** (généralement inclus avec Python).
- **Git** pour cloner le dépôt.

### 2. Cloner le Dépôt

```bash
git clone https://github.com/bambino-117/TATBooker---Developpement.git
cd TATBooker---Developpement
```

### 3. Installer les Dépendances

Il est recommandé d'utiliser un environnement virtuel.

```bash
# Créer un environnement virtuel (optionnel mais recommandé)
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les paquets requis
pip install -r requirements.txt
```

### 4. Configurer l'Environnement

Ce script génère le fichier `.env` et la clé de chiffrement `secret.key`.

```bash
python scripts/setup_env.py
```

### 5. (Optionnel) Initialiser les Comptes de Test

Pour peupler la base de données avec des comptes utilisateurs prédéfinis pour les tests (`admin`, `patatmayo`, `legitandevo`, etc.).

```bash
python scripts/setup_test_accounts.py
```

---

## 🏁 Lancement de l'Application

Une fois l'installation terminée, lancez l'application avec la commande suivante :

```bash
python main_webapp.py
```

Au premier lancement, la base de données `tatbooker.db` sera créée et un compte `admin` (`root`) sera initialisé si aucun n'existe.

---

## 🏗️ Architecture du Projet

- **`/core`** : Contient la logique métier pure de l'application, indépendante de l'infrastructure.
- **`/infra`** : Gère les aspects techniques : contrôleurs, handlers d'API, gestionnaires de fenêtres, services système.
- **`/datas`** : Couche d'accès aux données, responsable de la communication avec la base de données.
- **`/webapp`** : Contient tous les fichiers du frontend (HTML, CSS, JavaScript).
  - `js/components/` : Composants UI pour chaque onglet (Dashboard, Partners, etc.).
  - `js/managers/` : Gestionnaires d'état et de logique pour le frontend.
- **`main_webapp.py`** : Point d'entrée de l'application qui initialise `pywebview` et le pont API.

---

## 📚 Documentation

Pour un guide détaillé sur l'utilisation de toutes les fonctionnalités, veuillez consulter le **GUIDE_UTILISATEUR.md**.

---

## 🗺️ Roadmap

Le suivi des développements, des objectifs futurs et des priorités est disponible dans le fichier **2roadmap.md**.

