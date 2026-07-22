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

## 4. Console de Diagnostic (Easter Egg)
**Rôles autorisés :** Admin, Editor.
**Accès** : 5 clics rapides sur le logo TATBooker (Header).

### Fonctionnalités (Accès via un trigger à définir) :
- **Logs Temps Réel** : Visualisation du flux système pour identifier les erreurs SQL ou réseau.
- **Moteur Safe SQL** : Exécution de requêtes directes sur la base de données.

### Sécurité & Restrictions :
- **Lecture Seule** : Seules les requêtes `SELECT` sont autorisées. `DROP`, `DELETE`, `UPDATE` sont bloqués.
- **Auto-Limit** : Les résultats sont limités à 1000 lignes pour éviter les gels UI.
- **Timeout** : La session de diagnostic expire après 30 minutes d'inactivité (Configuré pour le confort de test).

---
*Document mis à jour le 31 mai 2026 - Version V2.93.*
