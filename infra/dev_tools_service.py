import logging
import hashlib
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

class DevToolsService:
    """
    Service dédié aux outils de développement (génération/purge de comptes de test).
    """
    def __init__(self) -> None:
        print("[DEBUG] dev_tools_service: Initialisation des outils de développement.")

    def generate_test_accounts(self) -> int:
        """
        Génère des comptes de test en base de données.
        Retourne le nombre de comptes créés.
        """
        testeurs = [
            {"user": "test_admin_1", "pass": "Admin!2026", "role": "Admin"},
            {"user": "test_admin_2", "pass": "Alpha?99", "role": "Admin"}
        ]
        print(f"[DEBUG] dev_tools_service: Génération de {len(testeurs)} comptes de test...")
        logger.info(f"[DEV_TOOLS] Génération de {len(testeurs)} comptes de test...")
        try:
            for t in testeurs:
                hashed = hashlib.sha256(t["pass"].encode()).hexdigest()
                # Utilisation de ON CONFLICT pour compatibilité SQLite/PostgreSQL (Obj 25)
                # Note: La colonne is_test_account est requise dans le schéma
                db_mgr.execute_query("""
                    INSERT INTO users (username, password, role, must_change_password, is_test_account)
                    VALUES (?, ?, ?, 0, 1)
                    ON CONFLICT(username) DO UPDATE SET 
                        password=excluded.password, 
                        role=excluded.role,
                        is_test_account=1
                """, (t["user"], hashed, t["role"]))
                logger.debug(f"[DEV_TOOLS] Utilisateur test créé/mis à jour : {t['user']} ({t['role']})")
            
            print(f"[DEBUG] dev_tools_service: {len(testeurs)} comptes créés.")
            logger.info(f"DevToolsService : {len(testeurs)} comptes de test générés.")
            return len(testeurs)
        except Exception as e:
            print(f"[ERROR] dev_tools_service: Échec de la génération : {e}.")
            logger.error(f"DevToolsService : Erreur génération testeurs : {e}")
            raise e

    def purge_test_accounts(self) -> bool:
        """Supprime tous les comptes marqués comme comptes de test."""
        print("[DEBUG] dev_tools_service: Purge des comptes de test en cours...")
        logger.info("[DEV_TOOLS] Purge des comptes de test en cours...")
        try:
            db_mgr.execute_query("DELETE FROM users WHERE is_test_account = 1")
            print("[DEBUG] dev_tools_service: Purge terminée.")
            logger.info("DevToolsService : Tous les comptes de test ont été supprimés.")
            return True
        except Exception as e:
            print(f"[ERROR] dev_tools_service: Échec de la purge : {e}.")
            logger.error(f"DevToolsService : Erreur purge testeurs : {e}")
            raise e