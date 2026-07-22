import importlib.metadata
import os

def verify_requirements():
    """Vérifie la présence des packages listés dans requirements.txt."""
    req_path = os.path.join(os.path.dirname(__file__), '..', 'requirements.txt')
    
    if not os.path.exists(req_path):
        print(f"\033[91m[ERREUR] Fichier introuvable : {req_path}\033[0m")
        return

    with open(req_path, "r") as f:
        packages = [line.strip().split('==')[0].split('>=')[0] 
                    for line in f if line.strip() and not line.startswith('#')]

    print(f"\033[94m--- Diagnostic des dépendances TATBooker ---\033[0m")
    print(f"{'Package':<30} | {'Status':<10}")
    print("-" * 45)

    all_installed = True
    for pkg in packages:
        try:
            importlib.metadata.version(pkg)
            print(f"{pkg:<30} | \033[92m✅ OK\033[0m")
        except importlib.metadata.PackageNotFoundError:
            print(f"{pkg:<30} | \033[91m❌ MANQUANT\033[0m")
            all_installed = False

    if not all_installed:
        print("\n\033[1mNote: Exécutez 'pip install -r requirements.txt' pour corriger.\033[0m")

if __name__ == "__main__":
    verify_requirements()