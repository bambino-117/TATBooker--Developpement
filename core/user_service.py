import logging
import secrets
import string
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)


class UserService:
    """Service pour la gestion de la logique métier des utilisateurs."""

    def __init__(self, service_locator: Any):
        self._sl = service_locator
        logger.info("UserService initialized.")

    def _fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict]:
        results = db_mgr.execute_query(query, params, fetch=True)
        if results:
            row = results[0]
            return dict(row) if hasattr(row, 'keys') else dict(zip([d[0] for d in row.description], row)) if hasattr(row, 'description') else dict(row)
        return None

    def _fetch_all(self, query: str, params: tuple = ()) -> List[Dict]:
        results = db_mgr.execute_query(query, params, fetch=True)
        if not results:
            return []
        return [dict(r) if hasattr(r, 'keys') else r for r in results]

    def get_user_by_identifier(self, identifier: str) -> Optional[Dict[str, Any]]:
        """Récupère un utilisateur par son username ou employee_id."""
        user = self.get_user_by_username(identifier)
        if user:
            return user
        results = db_mgr.execute_query("SELECT * FROM users WHERE employee_id = ?", (identifier,), fetch=True)
        return dict(results[0]) if results else None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        results = db_mgr.execute_query("SELECT * FROM users WHERE username = ?", (username,), fetch=True)
        return dict(results[0]) if results else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        results = db_mgr.execute_query("SELECT * FROM users WHERE id = ?", (user_id,), fetch=True)
        return dict(results[0]) if results else None

    def verify_password(self, stored_hash: str, provided_password: str) -> bool:
        """Vérifie le mot de passe via bcrypt ou fallback login_service."""
        try:
            import bcrypt
            return bcrypt.checkpw(provided_password.encode(), stored_hash.encode())
        except Exception:
            try:
                import infra.login_service as login_svc
                return login_svc._hash_password(provided_password) == stored_hash
            except Exception:
                return False

    def update_last_login(self, user_id: int):
        db_mgr.execute_query("UPDATE users SET updated_at = ? WHERE id = ?", (datetime.now().isoformat(), user_id))

    def get_user_data_for_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Récupère les données essentielles pour la session frontend."""
        results = db_mgr.execute_query(
            "SELECT id, username, role, permissions_json FROM users WHERE id = ?", (user_id,), fetch=True
        )
        if not results:
            return None
        user_dict = dict(results[0])
        permissions = []
        if user_dict.get('permissions_json'):
            try:
                perms_data = json.loads(user_dict['permissions_json'])
                permissions = [
                    k for k, v in perms_data.items()
                    if (isinstance(v, bool) and v) or (isinstance(v, dict) and v.get('value'))
                ]
            except json.JSONDecodeError:
                logger.error(f"Impossible de parser permissions_json pour l'utilisateur {user_id}")
        return {
            'user_id': user_dict['id'],
            'username': user_dict['username'],
            'role': user_dict['role'],
            'permissions': permissions
        }

    def get_all_users(self) -> List[Dict[str, Any]]:
        results = db_mgr.execute_query(
            "SELECT id, username, role, email, updated_at, permissions_json, employee_id FROM users ORDER BY username",
            fetch=True
        )
        return [dict(r) for r in results] if results else []

    def get_users_without_employee_id(self) -> List[Dict[str, Any]]:
        results = db_mgr.execute_query(
            "SELECT id, username, role FROM users WHERE employee_id IS NULL OR employee_id = ''", fetch=True
        )
        return [dict(r) for r in results] if results else []

    def create_user(self, **kwargs) -> bool:
        username = kwargs.get('username')
        password = kwargs.get('password')
        if not username or not password:
            return False
        try:
            import bcrypt
            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        except ImportError:
            import infra.login_service as login_svc
            hashed = login_svc._hash_password(password)
        try:
            db_mgr.execute_query(
                "INSERT INTO users (username, password, role, email, permissions_json) VALUES (?, ?, ?, ?, ?)",
                (username, hashed, kwargs.get('role', 'Employee'), kwargs.get('email', ''), '{}')
            )
            return True
        except Exception as e:
            logger.error(f"Erreur création utilisateur {username}: {e}")
            return False

    def update_user(self, user_id: int, **kwargs) -> bool:
        fields = ['role', 'email']
        updates = {f: kwargs[f] for f in fields if f in kwargs}
        if not updates:
            return False
        set_clause = ", ".join([f"{k} = ?" for k in updates])
        values = list(updates.values()) + [user_id]
        currency = data.get('currency')
        try:
            db_mgr.execute_query(f"UPDATE users SET {set_clause} currency = ?, WHERE id = ?", tuple(values))
            return True
        except Exception as e:
            logger.error(f"Erreur mise à jour utilisateur {user_id}: {e}")
            return False

    def delete_user(self, user_id: int) -> bool:
        try:
            db_mgr.execute_query("DELETE FROM users WHERE id = ?", (user_id,))
            return True
        except Exception as e:
            logger.error(f"Erreur suppression utilisateur {user_id}: {e}")
            return False

    def reset_password(self, user_id: int) -> Optional[str]:
        temp_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
        try:
            import bcrypt
            hashed = bcrypt.hashpw(temp_password.encode(), bcrypt.gensalt()).decode()
        except ImportError:
            import infra.login_service as login_svc
            hashed = login_svc._hash_password(temp_password)
        try:
            db_mgr.execute_query(
                "UPDATE users SET password = ?, must_change_password = 1 WHERE id = ?", (hashed, user_id)
            )
            return temp_password
        except Exception as e:
            logger.error(f"Erreur reset password utilisateur {user_id}: {e}")
            return None

    def update_permissions(self, user_id: int, permissions: Dict) -> bool:
        try:
            db_mgr.execute_query(
                "UPDATE users SET permissions_json = ? WHERE id = ?", (json.dumps(permissions), user_id)
            )
            return True
        except Exception as e:
            logger.error(f"Erreur update permissions utilisateur {user_id}: {e}")
            return False

    def generate_and_set_employee_id(self, user_id: int) -> Optional[str]:
        results = db_mgr.execute_query("SELECT employee_id FROM users WHERE id = ?", (user_id,), fetch=True)
        if results and results[0][0]:
            logger.warning(f"L'utilisateur {user_id} a déjà un ID employé.")
            return None
        for _ in range(10):
            new_id = f"EMP-{''.join(secrets.choice(string.digits) for _ in range(6))}"
            existing = db_mgr.execute_query("SELECT id FROM users WHERE employee_id = ?", (new_id,), fetch=True)
            if not existing:
                db_mgr.execute_query("UPDATE users SET employee_id = ? WHERE id = ?", (new_id, user_id))
                return new_id
        logger.error("Impossible de générer un ID employé unique après 10 tentatives.")
        return None
