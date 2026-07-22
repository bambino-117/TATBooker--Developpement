import subprocess
import sys
import os
import io

# Ajout du chemin racine pour permettre l'importation des services de l'application
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Correction de l'encodage pour la console Windows afin d'afficher les emojis
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import infra.activity_service as activity_srv

def run_tests():
    """
    Découvre et exécute tous les tests unitaires (fichiers test_*.py) du projet.
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    test_pattern = "test_*.py"
    
    print(f"Lancement de la découverte des tests (pattern: '{test_pattern}') depuis : {project_root}")
    
    # Utiliser la fonctionnalité 'discover' de unittest pour trouver et exécuter tous les tests.
    # -s : start directory (le répertoire racine du projet)
    # -p : pattern (le motif des noms de fichiers de test)
    # capture_output=True permet de récupérer le bilan (unittest écrit ses résultats sur stderr)
    
    # Forcer l'UTF-8 pour tous les sous-processus Python afin d'éviter les UnicodeDecodeError
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    
    # La commande est scindée en une liste pour éviter `shell=True` et les risques d'injection.
    command = [
        sys.executable, 
        "-m", "unittest", 
        "discover", 
        "-s", project_root, 
        "-p", test_pattern]
    
    result = subprocess.run(command, capture_output=True, text=True, env=env)
    
    # Intégration des résultats dans le journal d'audit
    status = "SUCCESS" if result.returncode == 0 else "FAILED"
    test_report = result.stderr.strip() if result.stderr else "Aucun détail produit par unittest."
    
    activity_srv.record_activity(
        user_id=1,  # Identifiant Admin par défaut pour les tâches système
        action="UNIT_TESTS_EXECUTION",
        details=f"Status: {status} | Summary: {test_report}"
    )

    if result.returncode == 0:
        print(result.stdout)
        print("\n✅ Tous les tests ont réussi !")
    else:
        print(result.stderr)
        print(f"\n❌ Des tests ont échoué. Code de sortie : {result.returncode}")

if __name__ == "__main__":
    run_tests()