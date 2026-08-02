# 🛠️ Manuel de Maintenance & Diagnostic TATBooker

Ce guide est destiné aux administrateurs (Admin/Company) et techniciens (Editor).

## 1. Mode SUDO (Support Utilisateur)
**Rôles autorisés :** Admin, Company.
Le mode **Sudo** (Impersonnalisation) permet de piloter l'application avec l'identité d'un autre collaborateur sans connaître son mot de passe.
- **Usage** : Idéal pour le support technique, la vérification des permissions ou la reproduction de bugs spécifiques.
- **Activation** : Rendez-vous sur l'onglet **Dashboard**, faites un clic droit sur un employé dans le tableau "Performance" et sélectionnez "👤 Prendre le contrôle".
- **Sécurité** : 
    - Un bandeau visuel permanent indique la session "Sudo".
    - Toutes les actions sont tracées dans l'Audit Trail sous le flag `SUDO_START/END`.
    - Le retour à la session Admin se fait via le bouton de déconnexion ou de restauration de profil.

## 2. Maintenance des Tarifs (Recalcul Massif)
**Rôles autorisés :** Admin, Company.
Situé dans l'onglet **Paramètres > Company**, cet outil permet de mettre à jour l'intégralité du catalogue en fonction de la marge agence actuelle.
- **Garde-fou** : Le système bloque tout recalcul si la marge agence est inférieure à **5%**, afin de garantir la viabilité économique.
- **Audit** : Chaque recalcul massif génère une entrée d'audit spécifique pour tracer l'évolution des prix nets.

## 3. Contrôles d'Intégrité Critique
Au démarrage, le système vérifie la présence de fichiers clés :
- `.env` : Secrets et clés API.
- `logs/audit_dependencies.log` : Journal des dépendances système.
- `service_account.json` : Accès aux services Google.
En cas d'absence du log d'audit, une alerte `INTEGRITY_ALERT` est levée.

## 4. Outils de Diagnostic et d'Inspection

### Onglet "Base de Données" (Outil Central)
**Rôles autorisés :** `Company`.
**Accès** : Onglet **Base de Données**.

Cet onglet centralise les outils de maintenance et de diagnostic :
- **Console SQL** : Pour inspecter les données en lecture seule, avec un historique des requêtes.
- **Console de Logs en Temps Réel** : Pour visualiser le flux d'activité du système, identifier les erreurs et suivre les opérations en direct.
- **Actions de Maintenance** : Pour optimiser la base, exporter/importer des données et générer des comptes de test.

---
*Document mis à jour le 31 mai 2026 - Version V2.93.*
