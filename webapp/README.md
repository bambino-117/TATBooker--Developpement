# Webapp TATBooker

Ce dossier contient la nouvelle interface web destinée à être chargée dans une fenêtre `pywebview`.

## Structure

- `index.html` : point d'entrée de l'interface.
- `styles.css` : styles modernes pour une apparence sombre et transparente.
- `app.js` : logique frontend minimale.
- `js/managers/` : Gestionnaires d'onglets (Session, Auth, Partners, etc.).
- `js/services/` : Utilitaires système et notifications.
- `js/components/` : Templates HTML et composants UI.
- `js/store/` : État global de l'application.
- `api/` : Pont de communication Python-JS.

## Objectif

Migrer l'interface TATBooker vers une architecture HTML/CSS/JS avec un conteneur Python léger.

## Remarques

- Aucun code Python UI de `resources/refonte visuelle/` ne doit être conservé.
- Cette interface est prévue pour être servie localement via la fenêtre `pywebview`.
