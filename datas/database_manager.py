import sqlite3
import logging
import shutil
import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
import threading

logger = logging.getLogger(__name__)
db_lock = threading.RLock()

class DatabaseType(Enum):
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"

class DbConfig:
    """Classe de configuration pour la base de données."""
    def __init__(self, db_path=None, db_type=None):
        # Déterminer le chemin racine du projet de manière fiable 
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        self.db_type = db_type or (DatabaseType.SQLITE if not os.getenv("DB_HOST") else DatabaseType.POSTGRESQL)
        # Par défaut, on pointe sur init.db pour un démarrage sécurisé
        default_path = os.path.join(project_root, "assets", "db", "init.db")
        self.db_path = db_path or default_path
        self.db_host = os.getenv("DB_HOST")
        self.db_port = os.getenv("DB_PORT")
        self.db_name = os.getenv("DB_NAME", "tatbooker")
        self.db_user = os.getenv("DB_USER")
        self.db_password = os.getenv("DB_PASSWORD")

db_config = DbConfig()

class DatabaseFactory:
    """Gère l'instance du manager et le basculement de la base de données."""
    _manager_instance = None

    @staticmethod
    def switch_database(new_db_path: str, db_type: DatabaseType = DatabaseType.SQLITE):
        """Bascule la connexion de la base de données vers un nouveau fichier."""
        global db_config
        with db_lock:
            logger.warning(f"BASCULEMENT DE LA BASE DE DONNÉES vers '{new_db_path}'")
            
            if DatabaseFactory._manager_instance and hasattr(DatabaseFactory._manager_instance, 'close_all_connections'):
                DatabaseFactory._manager_instance.close_all_connections()

            DatabaseFactory._manager_instance = None
            db_config = DbConfig(db_path=new_db_path, db_type=db_type)

    @staticmethod
    def get_manager():
        """Retourne une instance singleton du gestionnaire de base de données approprié."""
        if DatabaseFactory._manager_instance is None:
            with db_lock:
                if DatabaseFactory._manager_instance is None:
                    if db_config.db_type == DatabaseType.POSTGRESQL:
                        DatabaseFactory._manager_instance = PostgreSQLManager()
                    else:
                        DatabaseFactory._manager_instance = SQLiteManager()
        return DatabaseFactory._manager_instance

class SQLiteManager:
    """Gestionnaire pour la base de données SQLite."""
    def __init__(self):
        self._local = threading.local()

    def close_all_connections(self):
        """Ferme la connexion pour le thread courant."""
        if hasattr(self._local, 'connection') and self._local.connection:
            self._local.connection.close()
            self._local.connection = None
            logger.debug("Connexion SQLite fermée pour le thread courant.")

    def get_connection(self):
        """Établit et retourne une connexion à la base de données SQLite."""
        if not hasattr(self._local, 'connection') or self._local.connection is None:
            db_dir = os.path.dirname(db_config.db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
            logger.debug(f"Création d'une nouvelle connexion SQLite vers: {db_config.db_path}")
            self._local.connection = sqlite3.connect(db_config.db_path, check_same_thread=False)
            self._local.connection.row_factory = sqlite3.Row
        return self._local.connection

    def execute_query(self, query: str, params: tuple = (), fetch: bool = False) -> Any:
        """Exécute une requête SQL."""
        conn = self.get_connection()
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                if fetch:
                    return cursor.fetchall()
                return True
        except sqlite3.Error as e:
            logger.error(f"Erreur SQLite: {e} | Query: {query[:100]}...")
            raise

    def table_exists(self, table_name: str) -> bool:
        """Vérifie si une table existe."""
        res = self.execute_query("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,), fetch=True)
        return res is not None and len(res) > 0

class PostgreSQLManager:
    """Gestionnaire pour la base de données PostgreSQL."""
    def close_all_connections(self):
        logger.info("Fermeture des connexions PostgreSQL (si un pool est utilisé).")

    def get_connection(self):
        raise NotImplementedError("Le manager PostgreSQL n'est pas encore complètement implémenté.")

    def execute_query(self, query: str, params: tuple = (), fetch: bool = False) -> Any:
        raise NotImplementedError("Le manager PostgreSQL n'est pas encore complètement implémenté.")

    def table_exists(self, table_name: str) -> bool:
        raise NotImplementedError("Le manager PostgreSQL n'est pas encore complètement implémenté.")

def get_connection():
    return DatabaseFactory.get_manager().get_connection()

def execute_query(query: str, params: tuple = (), fetch: bool = False):
    return DatabaseFactory.get_manager().execute_query(query, params, fetch)

def table_exists(table_name: str) -> bool:
    return DatabaseFactory.get_manager().table_exists(table_name)

def check_system_integrity() -> tuple:
    """Vérifie l'intégrité des fichiers sensibles."""
    print("[INTEGRITY] Démarrage de la vérification des fichiers système...")
    import infra.activity_service as activity_service
    issues = []
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env_path = os.path.join(root_dir, '.env')
    if not os.path.exists(env_path):
        msg = "Fichier de configuration .env manquant."
        print(f"[SECURITY ALERT] {msg}")
        logger.warning(f"[SECURITY] {msg}")
        issues.append(msg)
    
    google_key = os.path.join(root_dir, 'service_account.json')
    if not os.path.exists(google_key):
        msg = "Clé Google API (service_account.json) absente. Synchro désactivée."
        print(f"[INFO] {msg}")
        logger.info(f"[INTEGRITY] {msg}")
    
    if not issues:
        print("[OK] Intégrité système validée.")
        logger.info("[SECURITY] Vérification d'intégrité réussie.")
    
    return len(issues) == 0, issues


def initialize_db():
    """Initialise la base de données et crée les tables."""
    import infra.login_service as login_service 
    
    print(f"[DB] Initialisation de la base de données : {db_config.db_type.value}")
    
    if db_config.db_type == DatabaseType.SQLITE and os.path.exists(db_config.db_path):
        try:
            root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            backup_dir = os.path.join(root_dir, "backups")
            os.makedirs(backup_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = os.path.join(backup_dir, f"tatbooker_auto_{timestamp}.db")
            shutil.copy2(db_config.db_path, backup_path)
            print(f"[RESILIENCE] Sauvegarde créée : {os.path.basename(backup_path)}")
            logger.info(f"[RESILIENCE] Sauvegarde auto : {os.path.basename(backup_path)}")
        except Exception as e:
            logger.error(f"[CRITICAL] Échec sauvegarde : {e}")

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # ========== TABLES PRINCIPALES ==========
        
        # Table Users
        if db_config.db_type == DatabaseType.SQLITE:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT CHECK(role IN ('Admin', 'Editor', 'Employee', 'Company')) DEFAULT 'Employee',
                    first_name TEXT DEFAULT '',
                    last_name TEXT DEFAULT '',
                    date_of_birth DATE DEFAULT NULL,
                    national_number TEXT DEFAULT '',
                    is_wage_locked INTEGER DEFAULT 0,
                    hourly_wage REAL DEFAULT 0.0,
                    sales_commission_pct REAL DEFAULT 0.0,
                    currency TEXT,
                    country_code TEXT,
                    email TEXT DEFAULT '',
                    hire_date DATE DEFAULT NULL,
                    phone_pro TEXT DEFAULT '',
                    permissions_json TEXT DEFAULT '{}',
                    current_status TEXT DEFAULT 'Absent',
                    creator_id INTEGER DEFAULT 0,
                    is_test_account INTEGER DEFAULT 0,
                    must_change_password INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP DEFAULT NULL,
                    fullname TEXT DEFAULT '',
                    position TEXT DEFAULT '',
                    employee_id TEXT UNIQUE DEFAULT NULL,
                    employee_id_created_at TIMESTAMP DEFAULT NULL
                )
            ''')
        else:  # PostgreSQL
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT CHECK(role IN ('Admin', 'Editor', 'Employee', 'Company')) DEFAULT 'Employee',
                    first_name TEXT DEFAULT '',
                    last_name TEXT DEFAULT '',
                    date_of_birth DATE DEFAULT NULL,
                    national_number TEXT DEFAULT '',
                    is_wage_locked INTEGER DEFAULT 0,
                    hourly_wage REAL DEFAULT 0.0,
                    sales_commission_pct REAL DEFAULT 0.0,
                    hire_date DATE DEFAULT NULL,
                    email TEXT DEFAULT '',
                    phone_pro TEXT DEFAULT '',
                    permissions_json TEXT DEFAULT '{}',
                    current_status TEXT DEFAULT 'Absent',
                    creator_id INTEGER DEFAULT 0,
                    is_test_account INTEGER DEFAULT 0,
                    must_change_password INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP DEFAULT NULL,
                    fullname TEXT DEFAULT '',
                    position TEXT DEFAULT '',
                    employee_id TEXT UNIQUE DEFAULT NULL,
                    employee_id_created_at TIMESTAMP DEFAULT NULL
                )
            ''')

        if not table_exists('partenaires'):
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS partenaires (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    type TEXT,
                    outil TEXT DEFAULT 'Manuel',
                    localisation TEXT,
                    adresse TEXT DEFAULT '',
                    quartier TEXT DEFAULT '',
                    map_link TEXT DEFAULT '',
                    description TEXT,
                    logo_url TEXT DEFAULT '',
                    volume_booke INTEGER DEFAULT 0,
                    note_moyenne REAL DEFAULT 3.0,
                    prix_public REAL,
                    prix_tat REAL,
                    hashtags TEXT DEFAULT '',
                    registration_number TEXT DEFAULT '',
                    contact_nom TEXT DEFAULT '',
                    contact_statut TEXT DEFAULT '',
                    contact_email TEXT,
                    contact_phone TEXT,
                    nom_gerant TEXT DEFAULT '',
                    numero_tva TEXT DEFAULT '',
                    iban TEXT DEFAULT '',
                    swift_bic TEXT DEFAULT '',
                    social_links TEXT DEFAULT '',
                    contrat_debut DATE DEFAULT NULL,
                    contrat_fin DATE DEFAULT NULL,
                    api_google_maps TEXT DEFAULT '',
                    api_outlook_calendar TEXT DEFAULT '',
                    api_google_calendar TEXT DEFAULT '',
                    is_favorite INTEGER DEFAULT 0,
                    ubo_nom TEXT DEFAULT NULL,
                    ubo_dob DATE DEFAULT NULL,
                    ubo_adresse TEXT DEFAULT NULL,
                    ubo_consent INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    converted_at TIMESTAMP DEFAULT NULL,
                    deleted_at TIMESTAMP DEFAULT NULL
                )
            ''')

        if not table_exists('prospects'):
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS prospects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    localite TEXT,
                    type TEXT,
                    contact_nom TEXT DEFAULT '',
                    email TEXT DEFAULT '',
                    telephone TEXT DEFAULT '',
                    notes TEXT DEFAULT '',
                    statut TEXT DEFAULT 'Lead',
                    dernier_contact DATE DEFAULT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

        # Table Disponibilités
        if db_config.db_type == DatabaseType.SQLITE:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS disponibilites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    partenaire_id INTEGER,
                    date_debut TIMESTAMP NOT NULL,
                    date_fin TIMESTAMP,
                    summary TEXT,
                    statut TEXT DEFAULT 'disponible',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (partenaire_id) REFERENCES partenaires(id)
                )
            ''')
        else:  # PostgreSQL
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS disponibilites (
                    id SERIAL PRIMARY KEY,
                    partenaire_id INTEGER,
                    date_debut TIMESTAMP NOT NULL,
                    date_fin TIMESTAMP,
                    summary TEXT,
                    statut TEXT DEFAULT 'disponible',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (partenaire_id) REFERENCES partenaires(id)
                )
            ''')
        
        # Tables système
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuration (
                categorie TEXT NOT NULL,
                user_id INTEGER NOT NULL DEFAULT 0,
                cle TEXT NOT NULL,
                valeur TEXT,
                PRIMARY KEY (categorie, user_id, cle)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_trail (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                category TEXT DEFAULT 'INFO',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                level TEXT DEFAULT 'INFO'
            )
        ''')
        
        # Table des tours validés
        if not table_exists('tours_valides'):
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tours_valides (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    locality TEXT,
                    housing_name TEXT,
                    housing_start TEXT,
                    housing_end TEXT,
                    activity_name TEXT,
                    activity_date TEXT,
                    is_booked INTEGER DEFAULT 0,
                    is_done INTEGER DEFAULT 0,
                    user_id INTEGER,
                    client_name TEXT,
                    final_html_content TEXT, -- Contenu HTML édité
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')

        result = execute_query("SELECT id FROM users WHERE username = ?", ("admin",), fetch=True)
        if not result:
            hashed_root = login_service._hash_password("root")
            logger.info("[SECURITY] Création du compte admin par défaut.")
            print("[SECURITY] Compte admin/root créé.")
            execute_query("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", hashed_root, "Admin"))
        
        print("[DB] Base de données initialisée avec succès.")
        logger.info("[DB] Initialisation réussie.")
        
    except Exception as e:
        print(f"[DB_ERROR] Erreur initialisation : {e}")
        logger.error(f"[DB_INIT] Erreur : {e}")

def sanitize_input(text):
    if not text or not isinstance(text, str):
        return text
    return text.strip().replace("'", "''")


def list_backups():
    """Liste les sauvegardes disponibles."""
    backup_dir = "backups"
    if not os.path.exists(backup_dir):
        return []
    files = [f for f in os.listdir(backup_dir) if f.endswith(".db")]
    return sorted(files, reverse=True)


def restore_backup(backup_path):
    """Restaure une sauvegarde."""
    try:
        if db_config.db_type == DatabaseType.SQLITE:
            shutil.copy2(backup_path, db_config.db_path)
            logger.info(f"[RESILIENCE] Restauration depuis {os.path.basename(backup_path)}")
            return True
        else:
            logger.warning("[DB] Restauration PostgreSQL manuelle requise")
            return False
    except Exception as e:
        logger.error(f"[CRITICAL] Échec restauration : {e}")
        return False


def get_database_info() -> Dict[str, str]:
    """Retourne les informations de la base de données actuelle."""
    return {
        "type": db_config.db_type.value,
        "sqlite_path": db_config.sqlite_path if db_config.db_type == DatabaseType.SQLITE else "N/A",
        "postgresql_host": db_config.postgresql_host if db_config.db_type == DatabaseType.POSTGRESQL else "N/A",
        "postgresql_port": str(db_config.postgresql_port) if db_config.db_type == DatabaseType.POSTGRESQL else "N/A",
        "postgresql_database": db_config.postgresql_database if db_config.db_type == DatabaseType.POSTGRESQL else "N/A"
    }
def get_last_sensitive_data_viewer(target_user_id: int) -> dict | None:

def delete_audit_trail_entry(log_id: int) -> bool:
    """
    Supprime une entrée spécifique de la table audit_trail par son ID.
    """
    query = "DELETE FROM audit_trail WHERE id = ?"
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (log_id,))
            return cursor.rowcount > 0 # Retourne True si au moins une ligne a été supprimée
    except Exception as e:
        logger.error(f"Erreur lors de la suppression de l'entrée d'audit ID {log_id}: {e}", exc_info=True)
        return False
    """
    Récupère le dernier utilisateur ayant consulté les données sensibles d'un employé cible.

    Args:
        target_user_id: L'ID de l'employé dont les données ont été consultées.

    Returns:
        Un dictionnaire avec 'username' et 'timestamp' ou None si aucune consultation n'a été trouvée.
    """
    # L'action 'sensitive_data_view' est enregistrée avec des détails JSON.
    # La structure attendue dans 'details' est: {'target_user_id': <id>}
    # SQLite supporte json_extract depuis la version 3.9.0 (2015).
    query = """
        SELECT u.username, a.timestamp
        FROM audit_trail a
        JOIN users u ON a.user_id = u.id
        WHERE a.action = 'sensitive_data_view'
          AND CAST(json_extract(a.details, '$.target_user_id') AS INTEGER) = ?
        ORDER BY a.timestamp DESC
        LIMIT 1
    """
    try:
        # Note: La syntaxe json_extract est pour SQLite. Pour PostgreSQL, ce serait
        # (a.details->>'target_user_id')::int
        result = execute_query(query, (target_user_id,), fetch='one')
        if result:
            return {"username": result[0], "timestamp": result[1]}
    except Exception as e:
        # En cas d'erreur (ex: vieille version de SQLite), on utilise un fallback moins performant.
        print(f"Erreur avec json_extract, utilisation du fallback LIKE: {e}")
        query_fallback = """
            SELECT u.username, a.timestamp
            FROM audit_trail a
            JOIN users u ON a.user_id = u.id
            WHERE a.action = 'sensitive_data_view' AND a.details LIKE ?
            ORDER BY a.timestamp DESC
            LIMIT 1
        """
        like_pattern = f'%"target_user_id": {target_user_id}%'
        result = execute_query(query_fallback, (like_pattern,), fetch='one')
        if result:
            return {"username": result[0], "timestamp": result[1]}

    return None
