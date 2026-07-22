import logging
import os
import sys
import subprocess
import threading
from typing import Any

logger = logging.getLogger(__name__)

class TestRunnerService:
    """
    Service gérant l'exécution des tests unitaires et d'intégration.
    Isolé pour alléger l'orchestrateur.
    """
    def __init__(self, root_dir: str) -> None:
        self.root_dir = root_dir
        print(f"[DEBUG] test_runner_service: Initialisation (Root: {root_dir}).")

    def run_all_tests_async(self, ui: Any) -> None:
        """
        Lance la suite de tests dans un thread séparé et gère le feedback UI.
        """
        if not ui:
            return
        
        print("[DEBUG] test_runner_service: Lancement asynchrone des tests système.")
        def worker():
            ui.run_on_main_thread(ui._update_network_activity_count, 1)
            ui.run_on_main_thread(ui.set_status, "Lancement de la suite de tests unitaires...", "INFO")
            
            try:
                script_path = os.path.join(self.root_dir, "test_services_decoupling.py")
                print(f"[DEBUG] test_runner_service: Exécution du script {script_path}.")
                logger.info(f"Démarrage du sous-processus de test : {script_path}")
                
                # Exécution via subprocess pour garantir l'indépendance de la session
                result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("[DEBUG] test_runner_service: Tous les tests sont validés.")
                    ui.run_on_main_thread(ui.show_feedback, "Tests CI", "✅ Tous les tests sont validés.", "SUCCESS")
                else:
                    print(f"[ERROR] test_runner_service: Échec de certains tests (Code: {result.returncode}).")
                    logger.warning(f"Tests échoués. Return code: {result.returncode}")
                    ui.run_on_main_thread(ui.show_feedback, "Tests CI", "❌ Certains tests ont échoué.", "ERROR")
            except Exception as e:
                print(f"[ERROR] test_runner_service: Erreur fatale : {e}.")
                logger.error(f"Erreur fatale lors du lancement des tests : {e}")
                ui.run_on_main_thread(ui.show_feedback, "Système", "Erreur moteur de test.", "ERROR")
            finally:
                ui.run_on_main_thread(ui._update_network_activity_count, -1)

        threading.Thread(target=worker, daemon=True).start()