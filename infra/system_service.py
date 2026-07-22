import logging
import os
from datetime import datetime
from typing import Any, Optional, Union
import threading

import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
import datas.partner_service as ps_mgr
import core.validation_service as validation_mgr
from infra.security_service import SecurityService

logger = logging.getLogger(__name__)

class SystemService:
    def __init__(self, root_dir: str, ui: Optional[Any] = None) -> None:
        self.root_dir = root_dir
        self.ui = ui
        print(f"[DEBUG] system_service: Initialisation du SystemService (Root: {root_dir}).")

    def set_ui_delegate(self, ui: Any) -> None:
        print("[DEBUG] system_service: Injection du délégué UI.")
        self.ui = ui

    def get_root_dir(self) -> str:
        return self.root_dir

    def verify_environment_integrity(self) -> bool:
        """Vérifie l'intégrité des variables et fichiers d'environnement."""
        print("[DEBUG] system_service: Vérification de l'intégrité de l'environnement.")
        return SecurityService.verify_integrity(self.root_dir)

    def initialize_system_configs(self) -> None:
        """Initialise les réglages système et configure le logging local."""
        settings_mgr.ensure_default_settings()

        log_dir = os.path.join(self.root_dir, "logs")
        log_path = os.path.join(log_dir, "session.log")
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        print(f"[DEBUG] system_service: Configuration du logging vers {log_path}.")
        logging.basicConfig(
            filename=log_path,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    def check_certificate_validity(self) -> None:
        """Vérifie la validité du certificat de signature et alerte si nécessaire."""
        print("[DEBUG] system_service: Vérification de la validité du certificat.")
        cert_path = os.path.join(self.root_dir, 'certs', 'bobo_recrute.crt')
        
        # Délégation de la logique technique au SecurityService
        status = SecurityService.get_certificate_status(cert_path)
        
        if status.get("error"):
            print(f"[ERROR] system_service: Échec de la vérification du certificat : {status['error']}.")
            logger.error(f"Échec de la vérification du certificat : {status['error']}")
            return

        if status["is_expired"]:
            expiry_str = status["expiry_date"].strftime('%d/%m/%Y')
            print(f"[ERROR] system_service: Certificat expiré le {expiry_str}.")
            logger.error(f"CRITIQUE : Le certificat de signature a expiré le {expiry_str}")
            if self.ui:
                self.ui.show_feedback(
                    "Sécurité : Certificat Expiré",
                    f"Le certificat de signature a expiré le {expiry_str}.\n"
                    "L'application peut être bloquée par Windows. Veuillez le renouveler.",
                    "ERROR"
                )
        elif status["days_remaining"] < 30:
            print(f"[DEBUG] system_service: Le certificat expire dans {status['days_remaining']} jours.")
            logger.warning(f"Alerte : Le certificat de signature expire dans {status['days_remaining']} jours.")

    def perform_startup_checks(self) -> None:
        """Exécute les vérifications d'intégrité système et les tâches de maintenance."""
        print("[DEBUG] system_service: Lancement des vérifications de démarrage.")
        logger.info("Lancement des vérifications d'intégrité système...")
        is_ok, issues = db_mgr.check_system_integrity()
        if not is_ok and self.ui:
            for issue in issues:
                print(f"[DEBUG] system_service: Alerte intégrité détectée : {issue}.")
                self.ui.show_feedback("Alerte Système", issue, "WARNING")

        # Maintenance asynchrone pour ne pas bloquer l'UI au démarrage (Obj 55)
        def run_maintenance():
            try:
                print("[DEBUG] system_service: Démarrage de la purge automatique asynchrone.")
                logger.info("[SYSTEM] Démarrage de la purge automatique des partenaires supprimés (Rétention: 30j)...")
                ps_mgr.purge_deleted_partners(days=30)
                print("[DEBUG] system_service: Purge de maintenance terminée.")
                logger.info("[SYSTEM] Purge de maintenance terminée avec succès.")
            except Exception as e:
                print(f"[ERROR] system_service: Échec de la purge de maintenance : {e}.")
                logger.error(f"[SYSTEM] Échec lors de la purge de maintenance : {e}")

        threading.Thread(target=run_maintenance, daemon=True).start()

    def handle_emergency(self, context: str, error: Union[Exception, str]) -> None:
        """
        Gère les aspects techniques d'une erreur critique (logging d'urgence, fallback).
        Isolé ici pour éviter de charger l'AppController avec de la logique de résilience système.
        """
        import infra.fallback_server as fallback
        
        print(f"[ERROR] system_service: EMERGENCY | {context} : {error}.")
        logger.critical(f"EMERGENCY | {context} : {error}", exc_info=True)
        
        # 1. Emergency Logs (hors DB) au cas où SQLite est inaccessible ou corrompu
        try:
            log_dir = os.path.join(self.root_dir, "logs")
            if not os.path.exists(log_dir):
                os.makedirs(log_dir)
            with open(os.path.join(log_dir, "emergency_crash.log"), "a", encoding="utf-8") as f:
                f.write(f"[{datetime.now().isoformat()}] {context.upper()} | {error}\n")
        except:
            pass # On évite de lever une nouvelle erreur pendant le crash

        # 2. Tentative de lancement du serveur de secours (mode lecture seule)
        try:
            print("[DEBUG] system_service: Tentative de lancement du serveur de secours.")
            fallback.start_fallback()
        except Exception as fe:
            print(f"[ERROR] system_service: Échec du lancement du mode secours : {fe}.")
            logger.error(f"Échec du lancement du mode secours : {fe}")
