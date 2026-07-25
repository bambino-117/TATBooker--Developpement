"""
Database Manager pour TATBooker
Supporte SQLite et PostgreSQL via une abstraction modulaire.

Architecture :
- DatabaseConfig : Configuration centralisée
- BaseDatabaseManager : Interface abstraite
- SQLiteDatabaseManager : Implémentation SQLite
- PostgreSQLDatabaseManager : Implémentation PostgreSQL
- DatabaseFactory : Factory pattern pour instanciation
- Fonctions proxy : Rétro-compatibilité avec le code existant
"""

import sqlite3
import logging
import shutil
import os
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from enum import Enum

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Chemins absolus
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(ROOT_DIR, 'tatbooker.db')

# ============================================================================
# CONFIGURATION DE LA BASE DE DONNÉES
# ============================================================================

class DatabaseType(Enum):
    """Énumération des types de bases de données supportées."""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"


class DatabaseConfig:
    """Configuration centralisée pour la base de données."""
    def __init__(self):
        self.db_type = DatabaseType.SQLITE  # Par défaut
        self.sqlite_path = DB_NAME
        self.postgresql_host = os.getenv('DB_HOST')
        self.postgresql_port = int(os.getenv('DB_PORT', '5432'))
        self.postgresql_user = os.getenv('DB_USER')
        self.postgresql_password = os.getenv('DB_PASSWORD', '')
        self.postgresql_database = os.getenv('DB_NAME')
        
        # Déterminer le type de DB selon les variables d'environnement
        # PostgreSQL activé UNIQUEMENT si DB_HOST est explicitement défini
        if self.postgresql_host:
            try:
                import psycopg2
                self.db_type = DatabaseType.POSTGRESQL
                logger.info(f"[DB] PostgreSQL détecté : {self.postgresql_host}:{self.postgresql_port}/{self.postgresql_database}")
            except ImportError:
                logger.info("[DB] PostgreSQL non disponible, utilisation de SQLite par défaut")
                self.db_type = DatabaseType.SQLITE


db_config = DatabaseConfig()


# ============================================================================
# ABSTRACTION DE BASE
# ============================================================================

class BaseDatabaseManager(ABC):
    """Interface abstraite pour tous les gestionnaires de BD."""
    
    @abstractmethod
    def get_connection(self):
        """Retourne une connexion à la base de données."""
        pass
    
    @abstractmethod
    def execute_query(self, query: str, params: tuple = (), fetch: bool = False):
        """Exécute une requête SQL."""
        pass
    
    @abstractmethod
    def execute_script(self, sql_content: str) -> bool:
        """Exécute un script SQL complet."""
        pass
    
    @abstractmethod
    def get_last_insert_id(self) -> Optional[int]:
        """Retourne l'ID de la dernière ligne insérée."""
        pass
    
    @abstractmethod
    def table_exists(self, table_name: str) -> bool:
        """Vérifie si une table existe."""
        pass


# ============================================================================
# IMPLÉMENTATION SQLite
# ============================================================================

class SQLiteDatabaseManager(BaseDatabaseManager):
    """Gestionnaire de base de données SQLite."""
    
    def __init__(self):
        self.db_path = db_config.sqlite_path
        logger.info(f"[DB] Gestionnaire SQLite initialisé : {self.db_path}")
    
    def get_connection(self):
        """Retourne une connexion à SQLite."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(self, query: str, params: tuple = (), fetch: bool = False):
        """Exécute une requête SQL."""
        conn = self.get_connection()
        cursor = conn.cursor()
        result = True
        try:
            cursor.execute(query, params)
            if fetch:
                result = cursor.fetchall()
            conn.commit()
        except Exception as e:
            logger.error(f"[SQLite ERROR] Query: {query[:100]}... | Error: {e}")
            raise e
        finally:
            conn.close()
        return result
    
    def execute_script(self, sql_content: str) -> bool:
        """Exécute un script SQL complet."""
        try:
            conn = self.get_connection()
            conn.executescript(sql_content)
            conn.commit()
            conn.close()
            return True
        except sqlite3.Error as e:
            logger.error(f"[SQLite Script ERROR] {e}")
            return False
    
    def get_last_insert_id(self) -> Optional[int]:
        """Retourne l'ID de la dernière ligne insérée."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            res = cursor.execute("SELECT last_insert_rowid()").fetchone()
            return res[0] if res else None
        except Exception as e:
            logger.error(f"[SQLite Error] get_last_insert_id: {e}")
            return None
        finally:
            conn.close()
    
    def table_exists(self, table_name: str) -> bool:
        """Vérifie si une table existe."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
            return cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"[SQLite Error] table_exists: {e}")
            return False
        finally:
            conn.close()


# ============================================================================
# IMPLÉMENTATION PostgreSQL
# ============================================================================

class PostgreSQLDatabaseManager(BaseDatabaseManager):
    """Gestionnaire de base de données PostgreSQL."""
    
    def __init__(self):
        try:
            import psycopg2
            from psycopg2.extras import RealDictCursor
            self.psycopg2 = psycopg2
            self.RealDictCursor = RealDictCursor
            self.host = db_config.postgresql_host
            self.port = db_config.postgresql_port
            self.user = db_config.postgresql_user
            self.password = db_config.postgresql_password
            self.database = db_config.postgresql_database
            logger.info(f"[DB] Gestionnaire PostgreSQL initialisé : {self.host}:{self.port}/{self.database}")
        except ImportError:
            logger.error("[DB] psycopg2 non installé. Installez avec: pip install psycopg2-binary")
            raise
    
    def get_connection(self):
        """Retourne une connexion à PostgreSQL."""
        try:
            conn = self.psycopg2.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                cursor_factory=self.RealDictCursor
            )
            return conn
        except Exception as e:
            logger.error(f"[PostgreSQL Connection Error] {e}")
            raise
    
    def execute_query(self, query: str, params: tuple = (), fetch: bool = False):
        """Exécute une requête SQL."""
        conn = self.get_connection()
        cursor = conn.cursor()
        result = True
        try:
            query = self._adapt_sqlite_to_postgresql(query)
            cursor.execute(query, params)
            
            if fetch:
                result = cursor.fetchall()
            
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"[PostgreSQL ERROR] Query: {query[:100]}... | Error: {e}")
            raise e
        finally:
            cursor.close()
            conn.close()
        return result
    
    def execute_script(self, sql_content: str) -> bool:
        """Exécute un script SQL complet."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            sql_content = self._adapt_sqlite_to_postgresql(sql_content)
            cursor.execute(sql_content)
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"[PostgreSQL Script ERROR] {e}")
            return False
    
    def get_last_insert_id(self) -> Optional[int]:
        """Retourne l'ID de la dernière ligne insérée (utiliser RETURNING id)."""
        logger.warning("[PostgreSQL] Utilisez RETURNING id dans les requêtes INSERT")
        return None
    
    def table_exists(self, table_name: str) -> bool:
        """Vérifie si une table existe."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables 
                    WHERE table_name = %s
                )
            """, (table_name,))
            return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"[PostgreSQL Error] table_exists: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def _adapt_sqlite_to_postgresql(query: str) -> str:
        """Convertit la syntaxe SQLite en PostgreSQL."""
        import re
        # Remplacer tous les placeholders ? par %s pour PostgreSQL
        query = query.replace('?', '%s')
        # AUTOINCREMENT -> SERIAL
        query = query.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
        # PRAGMA ignore (non supportée en PostgreSQL)
        query = re.sub(r'PRAGMA\s+\w+[;]?', '', query, flags=re.IGNORECASE)
        return query


# ============================================================================
# FACTORY PATTERN
# ============================================================================

class DatabaseFactory:
    """Factory pour créer le gestionnaire de BD approprié."""
    _instance = None
    
    @staticmethod
    def get_manager() -> BaseDatabaseManager:
        """Retourne une instance singleton du gestionnaire de BD."""
        if DatabaseFactory._instance is None:
            if db_config.db_type == DatabaseType.POSTGRESQL:
                DatabaseFactory._instance = PostgreSQLDatabaseManager()
            else:
                DatabaseFactory._instance = SQLiteDatabaseManager()
        return DatabaseFactory._instance
    
    @staticmethod
    def reset():
        """Réinitialise l'instance singleton (utile pour les tests)."""
        DatabaseFactory._instance = None


# Instancier le gestionnaire global
_db_manager = DatabaseFactory.get_manager()


# ============================================================================
# FONCTIONS PROXY POUR RÉTRO-COMPATIBILITÉ
# ============================================================================

def get_connection():
    """Retourne une connexion à la base de données."""
    return _db_manager.get_connection()


def execute_query(query: str, params: tuple = (), fetch: bool = False):
    """Exécute une requête SQL."""
    return _db_manager.execute_query(query, params, fetch)


def get_last_insert_rowid() -> Optional[int]:
    """Retourne l'ID de la dernière ligne insérée."""
    return _db_manager.get_last_insert_id()


def table_exists(table_name: str) -> bool:
    """Vérifie si une table existe."""
    return _db_manager.table_exists(table_name)


def run_sql_script(file_path: str) -> bool:
    """Exécute un fichier .sql complet."""
    if not os.path.exists(file_path):
        logger.error(f"Fichier SQL introuvable : {file_path}")
        return False
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        success = _db_manager.execute_script(sql_content)
        if success:
            logger.info(f"Script SQL exécuté : {os.path.basename(file_path)}")
            print(f"[DB] Script SQL '{os.path.basename(file_path)}' exécuté.")
        return success
    except Exception as e:
        logger.error(f"Erreur exécution script {file_path} : {e}")
        return False


# ============================================================================
# FONCTIONS D'INITIALISATION ET VÉRIFICATION
# ============================================================================

def check_system_integrity() -> tuple:
    """Vérifie l'intégrité des fichiers sensibles."""
    print("[INTEGRITY] Démarrage de la vérification des fichiers système...")
    import infra.activity_service as activity_service
    issues = []
    
    env_path = os.path.join(ROOT_DIR, '.env')
    if not os.path.exists(env_path):
        msg = "Fichier de configuration .env manquant."
        print(f"[SECURITY ALERT] {msg}")
        logger.warning(f"[SECURITY] {msg}")
        issues.append(msg)
    
    google_key = os.path.join(ROOT_DIR, 'service_account.json')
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
    # Lazy import pour casser la dépendance circulaire au démarrage
    # (settings -> activity -> db -> login -> settings)
    import infra.login_service as login_service 
    
    print(f"[DB] Initialisation de la base de données : {db_config.db_type.value}")
    
    # Sauvegarde automatique pour SQLite
    if db_config.db_type == DatabaseType.SQLITE and os.path.exists(DB_NAME):
        try:
            backup_dir = os.path.join(ROOT_DIR, "backups")
            os.makedirs(backup_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = os.path.join(backup_dir, f"tatbooker_auto_{timestamp}.db")
            shutil.copy2(DB_NAME, backup_path)
            print(f"[RESILIENCE] Sauvegarde créée : {os.path.basename(backup_path)}")
            logger.info(f"[RESILIENCE] Sauvegarde auto : {os.path.basename(backup_path)}")
        except Exception as e:
            logger.error(f"[CRITICAL] Échec sauvegarde : {e}")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # ========== TABLES PRINCIPALES ==========
        
        # Table Users
        if db_config.db_type == DatabaseType.SQLITE:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT CHECK(role IN ('Admin', 'Editor', 'Employee', 'Company')) DEFAULT 'Employee',
                    first_name TEXT DEFAULT '',
                    last_name TEXT DEFAULT '',
                    date_of_birth DATE DEFAULT NULL,
                    national_number TEXT DEFAULT '',
                    email TEXT DEFAULT '',
                    phone_pro TEXT DEFAULT '',
                    permissions_json TEXT DEFAULT '{}',
                    current_status TEXT DEFAULT 'Absent',
                    creator_id INTEGER DEFAULT 0,
                    is_test_account INTEGER DEFAULT 0,
                    must_change_password INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    employee_id TEXT DEFAULT NULL,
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
                    email TEXT DEFAULT '',
                    phone_pro TEXT DEFAULT '',
                    permissions_json TEXT DEFAULT '{}',
                    current_status TEXT DEFAULT 'Absent',
                    creator_id INTEGER DEFAULT 0,
                    is_test_account INTEGER DEFAULT 0,
                    must_change_password INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    employee_id TEXT DEFAULT NULL,
                    employee_id_created_at TIMESTAMP DEFAULT NULL
                )
            ''')
        
        # Table Partenaires
        if db_config.db_type == DatabaseType.SQLITE:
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
        else:  # PostgreSQL
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS partenaires (
                    id SERIAL PRIMARY KEY,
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
        
        # Table Prospects (centralisée ici depuis le script setup_prospects_db.py)
        if db_config.db_type == DatabaseType.SQLITE:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS prospects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    localite TEXT,
                    type TEXT,
                    contact_nom TEXT,
                    email TEXT,
                    telephone TEXT,
                    notes TEXT,
                    statut TEXT DEFAULT 'Lead',
                    dernier_contact DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        else: # PostgreSQL
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS prospects (
                    id SERIAL PRIMARY KEY,
                    nom TEXT NOT NULL, localite TEXT, type TEXT, contact_nom TEXT, email TEXT, telephone TEXT, notes TEXT, statut TEXT DEFAULT 'Lead', dernier_contact DATE, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
            ''')

        # Table Disponibilités
        if db_config.db_type == DatabaseType.SQLITE:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS disponibilites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    partenaire_id INTEGER,
                    date_debut TIMESTAMP NOT NULL,
                    date_fin TIMESTAMP NOT NULL,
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
                    date_fin TIMESTAMP NOT NULL,
                    summary TEXT,
                    statut TEXT DEFAULT 'disponible',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (partenaire_id) REFERENCES partenaires(id)
                )
            ''')
        
        # Table Configuration
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuration (
                categorie TEXT NOT NULL,
                user_id INTEGER NOT NULL DEFAULT 0,
                cle TEXT NOT NULL,
                valeur TEXT,
                PRIMARY KEY (categorie, user_id, cle)
            )
        ''')
        
        # Table Audit Trail
        if db_config.db_type == DatabaseType.SQLITE:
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
        else:  # PostgreSQL
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_trail (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER,
                    action TEXT NOT NULL,
                    details TEXT,
                    category TEXT DEFAULT 'INFO',
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    level TEXT DEFAULT 'INFO'
                )
            ''')
        
        # Vérifier et créer le compte admin si absent
        result = execute_query("SELECT id FROM users WHERE username = ?", ("admin",), fetch=True)
        if not result:
            hashed_root = login_service._hash_password("root")
            logger.info("[SECURITY] Création du compte admin par défaut.")
            print("[SECURITY] Compte admin/root créé.")
            execute_query("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                         ("admin", hashed_root, "Admin"))
        
        conn.commit()
        print("[DB] Base de données initialisée avec succès.")
        logger.info("[DB] Initialisation réussie.")
        
    except Exception as e:
        print(f"[DB_ERROR] Erreur initialisation : {e}")
        logger.error(f"[DB_INIT] Erreur : {e}")
        conn.rollback()
    finally:
        conn.close()


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def sanitize_input(text):
    """Nettoie l'entrée utilisateur."""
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
            shutil.copy2(backup_path, DB_NAME)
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
