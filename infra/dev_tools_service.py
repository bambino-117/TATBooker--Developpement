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
        Génère les comptes de test "persona" (Admin, Company, Editor, Employee).
        Retourne le nombre de comptes créés.
        """
        test_users = [
            {"user": "admin", "pass": "root", "role": "Admin"},
            {"user": "legitandevo", "pass": "zduk!", "role": "Employee"},
            {"user": "leuji", "pass": "celeuhess", "role": "Editor"},
            {"user": "patatmayo", "pass": "malokoxis", "role": "Company"},
            {"user": "m.naudain", "pass": "koneparaoul", "role": "Admin"}
        ]
        
        logger.info(f"[DEV_TOOLS] Génération de {len(test_users)} comptes de test persona...")
        try:
            for t in test_users:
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
                logger.debug(f"[DEV_TOOLS] Compte persona créé/mis à jour : {t['user']} ({t['role']})")
            
            logger.info(f"DevToolsService : {len(test_users)} comptes de test persona générés.")
            return len(test_users)
        except Exception as e:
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