#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de préparation du commit - Nettoyage sécurisé du dépôt
TATBooker - Boris Vermaelen
"""
import subprocess
import sys
import io

# Fix Windows console encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def run_git(cmd):
    """Exécute une commande git et retourne le résultat."""
    result = subprocess.run(cmd, shell=False, capture_output=True, text=True)
    return result.stdout.strip(), result.returncode

def main():
    print("[NETTOYAGE] Preparation du commit TATBooker\n")
    
    # 1. Créer une branche de sauvegarde
    print("[BACKUP] Creation d'une branche de sauvegarde...")
    run_git("git branch backup-avant-nettoyage")
    print("[OK] Branche 'backup-avant-nettoyage' creee\n")
    
    # 2. Mettre à jour .gitignore pour les nouveaux patterns
    print("[CONFIG] Mise a jour du .gitignore...")
    gitignore_additions = """
# --- Historique & Dépendances IDE ---
.history/
.dependencygraph/

# --- Fichiers temporaires racine ---
*.js
!webapp/**/*.js
!scripts/**/*.js
offline.js
core.js
index.js
session_manager.py
staff_controller.py
"""
    
    with open(".gitignore", "a", encoding="utf-8") as f:
        f.write(gitignore_additions)
    print("[OK] .gitignore mis a jour\n")
    
    # 3. Ajouter tous les fichiers modifiés et suppressions
    print("[ADD] Ajout des modifications et suppressions...")
    run_git("git add -u")
    print("[OK] Modifications et suppressions stagees\n")
    
    # 4. Ajouter sélectivement les nouveaux fichiers importants
    print("[ADD] Ajout des nouveaux services...")
    nouveaux_services = [
        "core/analytics_service.py",
        "core/availability_service.py",
        "core/billing_service.py",
        "core/encryption_service.py",
        "core/geo_logic_service.py",
        "core/sync_service.py",
        "core/user_format_service.py",
        "core/user_management_service.py",
        "core/user_service.py",
        "datas/data_management_service.py",
        "datas/partner_action_service.py",
        "infra/application_initializer.py",
        "infra/dev_tools_service.py",
        "infra/service_locator.py",
        "infra/system_service.py",
        "infra/test_runner_service.py",
        "infra/ui_delegate_interface.py",
        "infra/ui_orchestrator.py",
        "infra/ui_service.py",
        "infra/webapp/",
        "scripts/fix_encoding.py",
        "scripts/setup_test_accounts.py",
        "webapp/api/",
        "webapp/assets/splash.png",
        "webapp/js/components/MaintenancePage.js",
        "webapp/js/components/maintenanceTab.js",
        "webapp/js/components/staffTab.js",
        "webapp/js/managers/",
        "webapp/js/utils.js",
        "webapp/main_app.js",
        "webapp/splash.css",
        "webapp/splash.html",
        "webapp/splash.js",
        "historique.md"
    ]
    
    for service in nouveaux_services:
        run_git(f"git add {service}")
    print("[OK] Nouveaux services ajoutes\n")
    
    # 5. Afficher le statut final
    print("[STATUS] Statut final du staging:")
    status, _ = run_git("git status --short")
    print(status)
    
    print("\n[OK] Preparation terminee !")
    print("\n[NEXT] Prochaines etapes:")
    print("   1. Verifiez le statut : git status")
    print("   2. Commitez : git commit -m 'Refonte architecture webapp + nettoyage'")
    print("   3. En cas de probleme : git checkout backup-avant-nettoyage")

if __name__ == "__main__":
    main()
