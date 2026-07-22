import logging
import secrets
import string
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from datas.database_manager import DatabaseManager
from core.services.security_service import SecurityService

logger = logging.getLogger(__name__)

class UserService:
    """
    Service pour la gestion de la logique métier des utilisateurs.
    """
    def __init__(self, db_manager: DatabaseManager, security_service: SecurityService):
        self._db = db_manager
        self._security = security_service
        logger.info("UserService initialized.")

    def get_user_by_identifier(self, identifier: str) -> Optional[Dict[str, Any]]:
        """
        Récupère un utilisateur par son nom d'utilisateur ou son ID employé.

        Args:
            identifier: Le nom d'utilisateur ou l'ID employé.

        Returns:
            Un dictionnaire représentant l'utilisateur, ou None si non trouvé.
        """
        logger.debug(f"Recherche de l'utilisateur par identifiant : {identifier}")
        # 1. Essayer par nom d'utilisateur
        user = self.get_user_by_username(identifier)
        if user:
            logger.debug(f"Utilisateur trouvé par nom d'utilisateur : {identifier}")
            return user

        # 2. Si non trouvé, essayer par ID employé
        logger.debug(f"Utilisateur non trouvé par username, tentative par employee_id : {identifier}")
        query = "SELECT * FROM users WHERE employee_id = %s"
        user_data = self._db.fetch_one(query, (identifier,))
        if user_data:
            logger.debug(f"Utilisateur trouvé par employee_id : {identifier}")
            return dict(user_data)
        
        logger.debug(f"Aucun utilisateur trouvé pour l'identifiant : {identifier}")
        return None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Récupère un utilisateur par son nom d'utilisateur."""
        query = "SELECT * FROM users WHERE username = %s"
        user_data = self._db.fetch_one(query, (username,))
        return dict(user_data) if user_data else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Récupère un utilisateur par son ID."""
        query = "SELECT * FROM users WHERE id = %s"
        user_data = self._db.fetch_one(query, (user_id,))
        return dict(user_data) if user_data else None

    def verify_password(self, stored_hash: str, provided_password: str) -> bool:
        """Vérifie si un mot de passe correspond au hash stocké."""
        return self._security.verify_password(provided_password, stored_hash)

    def update_last_login(self, user_id: int):
        """Met à jour la date de dernière connexion pour un utilisateur."""
        query = "UPDATE users SET last_login = %s WHERE id = %s"
        now = datetime.now().isoformat()
        self._db.execute_query(query, (now, user_id))
        logger.info(f"Mise à jour de last_login pour l'utilisateur ID: {user_id}")

    def get_user_data_for_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Récupère les données essentielles d'un utilisateur pour la session frontend."""
        user = self._db.fetch_one("SELECT id, username, role, permissions_json FROM users WHERE id = %s", (user_id,))
        if not user:
            return None
        
        user_dict = dict(user)
        permissions = []
        if user_dict.get('permissions_json'):
            try:
                perms_data = json.loads(user_dict['permissions_json'])
                # Gère les permissions simples (true) et complexes ({'value': true, ...})
                permissions = [key for key, value in perms_data.items() if (isinstance(value, bool) and value) or (isinstance(value, dict) and value.get('value'))]
            except json.JSONDecodeError:
                logger.error(f"Impossible de parser permissions_json pour l'utilisateur {user_id}")

        return {
            'user_id': user_dict['id'],
            'username': user_dict['username'],
            'role': user_dict['role'],
            'permissions': permissions
        }

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Récupère tous les utilisateurs de la base de données."""
        users_data = self._db.fetch_all("SELECT id, username, role, email, last_login, permissions_json, employee_id, fullname, phone, position, employee_id_created_at FROM users ORDER BY username")
        return [dict(u) for u in users_data] if users_data else []

    def get_users_without_employee_id(self) -> List[Dict[str, Any]]:
        """Récupère les utilisateurs qui n'ont pas d'ID employé."""
        query = "SELECT id, username, fullname FROM users WHERE employee_id IS NULL OR employee_id = '' ORDER BY username"
        users_data = self._db.fetch_all(query)
        return [dict(u) for u in users_data] if users_data else []

    def create_user(self, **kwargs) -> bool:
        """Crée un nouvel utilisateur."""
        username = kwargs.get('username')
        password = kwargs.get('password')
        if not username or not password:
            return False
        
        password_hash = self._security.hash_password(password)
        query = """
            INSERT INTO users (username, password_hash, role, email, fullname, phone, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        now = datetime.now().isoformat()
        try:
            self._db.execute_query(query, (
                username, password_hash, kwargs.get('role', 'Employee'),
                kwargs.get('email'), kwargs.get('fullname'), kwargs.get('phone'), now
            ))
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la création de l'utilisateur {username}: {e}")
            return False

    def update_user(self, user_id: int, **kwargs) -> bool:
        """Met à jour un utilisateur existant."""
        fields = ['role', 'email', 'fullname', 'phone', 'position']
        updates = {f: kwargs[f] for f in fields if f in kwargs}
        
        if not updates:
            return False

        set_clause = ", ".join([f"{key} = %s" for key in updates.keys()])
        values = list(updates.values()) + [user_id]
        
        query = f"UPDATE users SET {set_clause} WHERE id = %s"
        
        try:
            self._db.execute_query(query, tuple(values))
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour de l'utilisateur {user_id}: {e}")
            return False

    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur."""
        try:
            self._db.execute_query("DELETE FROM users WHERE id = %s", (user_id,))
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la suppression de l'utilisateur {user_id}: {e}")
            return False

    def reset_password(self, user_id: int) -> Optional[str]:
        """Génère un mot de passe temporaire et le stocke."""
        temp_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for i in range(10))
        password_hash = self._security.hash_password(temp_password)
        
        query = "UPDATE users SET password_hash = %s, force_password_change = 1 WHERE id = %s"
        try:
            self._db.execute_query(query, (password_hash, user_id))
            return temp_password
        except Exception as e:
            logger.error(f"Erreur lors de la réinitialisation du mot de passe pour l'utilisateur {user_id}: {e}")
            return None

    def update_permissions(self, user_id: int, permissions: Dict) -> bool:
        """Met à jour le champ permissions_json."""
        try:
            permissions_str = json.dumps(permissions)
            self._db.execute_query("UPDATE users SET permissions_json = %s WHERE id = %s", (permissions_str, user_id))
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour des permissions pour l'utilisateur {user_id}: {e}")
            return False

    def generate_and_set_employee_id(self, user_id: int) -> Optional[str]:
        """Génère un ID employé unique et l'assigne à un utilisateur."""
        user = self._db.fetch_one("SELECT employee_id FROM users WHERE id = %s", (user_id,))
        if user and user['employee_id']:
            logger.warning(f"L'utilisateur {user_id} a déjà un ID employé.")
            return None

        for _ in range(10): # 10 tentatives pour trouver un ID unique
            new_id = f"EMP-{''.join(secrets.choice(string.digits) for _ in range(6))}"
            now = datetime.now().isoformat()
            if not self._db.fetch_one("SELECT id FROM users WHERE employee_id = %s", (new_id,)):
                self._db.execute_query("UPDATE users SET employee_id = %s, employee_id_created_at = %s WHERE id = %s", (new_id, now, user_id))
                return new_id
        
        logger.error("Impossible de générer un ID employé unique après 10 tentatives.")
        return None