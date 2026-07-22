import os
import time
import logging
import sqlite3
from infra.activity_service import record_activity
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

class DebugConsoleService:
    """Gère la sécurité et le cycle de vie de la console de diagnostic."""
    
    def __init__(self):
        self.last_activity = 0
        self.SESSION_TIMEOUT = 1800  # Étendu à 30 minutes pour le confort de test (Obj. 42)
        print("[DEBUG] debug_console_service: Initialisation de la console de diagnostic.")

    def verify_and_open(self, user_id: int, user_role: str) -> bool:
        """
        Applique le protocole de sécurité avant d'autoriser l'ouverture.
        """
        print(f"[DEBUG] debug_console_service: Demande d'ouverture (User: {user_id}, Role: {user_role}).")
        # 1. Vérification du rôle
        if user_role not in ['Admin', 'Editor']:
            print(f"[ERROR] debug_console_service: Accès refusé pour {user_id} ({user_role}).")
            logger.warning(f"Accès debug refusé : {user_id} ({user_role})")
            return False
        
        # 2. Vérification si une session est déjà active et valide
        if self.last_activity > 0 and not self.is_session_expired():
            logger.info(f"Session debug déjà active pour l'utilisateur {user_id}")
            self.last_activity = time.time()
            return True

        # 3. Log OBLIGATOIRE avec sévérité haute
        record_activity(
            user_id=user_id,
            action="SYS_DEBUG_CONSOLE_OPEN",
            details="Ouverture sécurisée de la console de diagnostic (Sévérité: HIGH)"
        )
        
        # 5. Initialisation de la session
        self.last_activity = time.time()
        print(f"[DEBUG] debug_console_service: Autorisation accordée pour {user_id}.")
        logger.info(f"Autorisation accordée pour la console de debug (User: {user_id})")
        return True

    def is_session_expired(self) -> bool:
        """Vérifie si la session actuelle a dépassé le timeout d'inactivité."""
        if self.last_activity == 0:
            return True
        expired = (time.time() - self.last_activity) > self.SESSION_TIMEOUT
        if expired:
            logger.warning("Session de diagnostic expirée pour inactivité.")
        return expired

    def execute_safe_query(self, user_id: int, query: str) -> list:
        """
        Valide, journalise et exécute une requête SQL en mode lecture seule.
        """
        print(f"[DEBUG] debug_console_service: Exécution SQL par {user_id}: {query[:50]}...")
        # 0. Vérification du timeout
        if self.is_session_expired():
            record_activity(user_id, "SYS_DEBUG_TIMEOUT", "Tentative d'exécution sur session expirée")
            raise PermissionError("Session expirée. Veuillez rouvrir la console.")

        self.last_activity = time.time()  # Reset du timer à chaque action
        clean_query = query.strip()

        # 1. Vérification strict : Uniquement SELECT
        if not clean_query.upper().startswith("SELECT"):
            print(f"[ERROR] debug_console_service: Tentative d'exécution non SELECT par {user_id}.")
            raise ValueError("Sécurité : Seules les requêtes SELECT sont autorisées.")

        # 2. Liste noire de mots-clés dangereux
        forbidden = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "GRANT", "REPLACE"]
        if any(word in clean_query.upper() for word in forbidden):
            print(f"[ERROR] debug_console_service: Mot-clé interdit détecté dans la requête de {user_id}.")
            raise ValueError("Sécurité : Mot-clé interdit détecté dans la requête.")

        # 3. Enforcement de la limite (max 1000 lignes)
        if "LIMIT" not in clean_query.upper():
            clean_query += " LIMIT 1000"

        # 4. Log OBLIGATOIRE avant exécution (Audit Trail)
        record_activity(user_id, "SYS_DEBUG_SQL", f"Query: {clean_query}")
        logger.info(f"[DEBUG_SQL] User {user_id} -> {clean_query}")

        # 5. Exécution en mode Read-Only (URI mode)
        try:
            # Vérification de la source de données (Obj 25)
            from datas.database_manager import db_config, DatabaseType
            if db_config.db_type == DatabaseType.POSTGRESQL:
                logger.warning("[DEBUG_SQL] L'application utilise PostgreSQL, mais cette console interroge uniquement le fichier SQLite local.")

            if not os.path.exists(db_mgr.DB_NAME):
                print(f"[ERROR] debug_console_service: Base SQLite introuvable à {db_mgr.DB_NAME}.")
                raise FileNotFoundError(f"Base de données SQLite introuvable : {db_mgr.DB_NAME}")

            # On utilise une connexion temporaire en mode lecture seule pour la sécurité
            db_uri = f"file:{db_mgr.DB_NAME}?mode=ro"
            conn = sqlite3.connect(db_uri, uri=True)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(clean_query)
            results = cursor.fetchall()
            conn.close()
            
            print(f"[DEBUG] debug_console_service: {len(results)} résultats retournés.")
            return [dict(row) for row in results]
        except Exception as e:
            print(f"[ERROR] debug_console_service: Échec de l'exécution SQL : {e}.")
            logger.error(f"Erreur lors de l'exécution SQL Debug : {e}")
            raise e

    def get_admin_guide_content(self) -> str:
        """Lit et retourne le contenu du guide d'administration depuis le dossier assets."""
        try:
            print("[DEBUG] debug_console_service: Lecture du guide d'administration.")
            # Détermination du chemin vers /assets/Manuel de maintenance & diagnostic.md
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            guide_path = os.path.join(base_dir, "assets", "Manuel de maintenance & diagnostic.md")
            
            if os.path.exists(guide_path):
                with open(guide_path, "r", encoding="utf-8") as f:
                    return f.read()
            print(f"[ERROR] debug_console_service: Guide introuvable à {guide_path}.")
            return "⚠️ Erreur : Le fichier source 'assets/Manuel de maintenance & diagnostic.md' est introuvable."
        except Exception as e:
            print(f"[ERROR] debug_console_service: Erreur lors de la lecture du guide : {e}.")
            return f"❌ Erreur lors de la lecture du guide : {e}"