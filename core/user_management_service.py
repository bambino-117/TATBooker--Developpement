import logging
import json
import secrets
import string
from typing import Dict, Any, List, Optional, Tuple

import datas.database_manager as db_mgr
import infra.activity_service as activity_mgr
import core.validation_service as validation_service
from core.encryption_service import EncryptionService
import infra.login_service as login_svc

logger = logging.getLogger(__name__)

class UserManagementService:
    """
    Service centralisé pour la gestion des utilisateurs.
    Gère les opérations CRUD, validation email/password, audit et licences.
    """
    def __init__(self, service_locator: Any) -> None:
        self.service_locator = service_locator
        print("[DEBUG] user_management_service: Initialisation du service de gestion des utilisateurs.")

    def get_users_list(self) -> List[Dict[str, Any]]:
        """Récupère la liste des utilisateurs pour alimenter l'onglet Staff."""
        print("[DEBUG] user_management_service: Récupération de la liste des utilisateurs.")
        try:
            query = "SELECT id, username, role, email, permissions_json FROM users ORDER BY username ASC"
            results = db_mgr.execute_query(query, fetch=True)
            users_list = []
            for row in results:
                user_dict = dict(row)
                user_dict['last_login'] = activity_mgr.get_last_login_date(user_dict['id'])
                users_list.append(user_dict)
            return users_list
        except Exception as e:
            print(f"[ERROR] user_management_service: Échec de récupération de la liste : {e}")
            logger.error(f"Erreur lors de la récupération de la liste des utilisateurs : {e}")
            return []

    def update_user_permissions(self, user_id: int, perms_dict: dict, operator_id: int) -> bool:
        """Met à jour les permissions granulaires d'un utilisateur."""
        print(f"[DEBUG] user_management_service: Mise à jour des permissions pour l'utilisateur ID {user_id}.")
        logger.info(f"Mise à jour permissions pour User ID {user_id} par Opérateur {operator_id}")
        try:
            return login_svc.update_user_permissions(user_id, perms_dict, operator_id)
        except Exception as e:
            logger.error(f"Erreur update_user_permissions : {e}")
            return False

    def delete_user(self, user_id: int, operator_id: int) -> Tuple[bool, str]:
        """Supprime un utilisateur après vérification."""
        print(f"[DEBUG] user_management_service: Demande de suppression de l'utilisateur ID {user_id}.")
        logger.info(f"Demande de suppression de l'utilisateur ID: {user_id}")
        try:
            check_query = "SELECT username FROM users WHERE id = ?"
            res = db_mgr.execute_query(check_query, (user_id,), fetch=True)
            if not res or res[0][0] == 'admin':
                print(f"[ERROR] user_management_service: Suppression interdite (Root ou Inexistant).")
                logger.warning(f"Tentative de suppression interdite du compte root ou utilisateur inexistant (ID: {user_id})")
                return False, "Impossible de supprimer le compte admin ou utilisateur inexistant."

            query = "DELETE FROM users WHERE id = ?"
            db_mgr.execute_query(query, (user_id,))
            
            activity_mgr.record_activity(
                operator_id,
                "USER_DELETED",
                f"Suppression de l'utilisateur ID {user_id}",
                category="SECURITY"
            )
            print(f"[DEBUG] user_management_service: Utilisateur ID {user_id} supprimé.")
            return True, "Utilisateur supprimé avec succès."
        except Exception as e:
            logger.error(f"Erreur lors de la suppression de l'utilisateur {user_id} : {e}")
            print(f"[ERROR] user_management_service: Échec de la suppression : {e}")
            return False, str(e)

    def add_user(self, username: str, password: str, role: str, email: str, operator_id: int) -> Tuple[bool, str]:
        """Ajoute un nouvel utilisateur avec validation complète."""
        logger.info(f"[USER_MGMT] Tentative de création d'utilisateur : {username} (Rôle: {role}, Email: {email})")
        
        try:
            # Validation email
            if email and not validation_service.is_valid_email(email):
                print(f"[ERROR] user_management_service: Format d'email invalide pour '{username}'.")
                logger.warning(f"[USER_MGMT] Échec de création : Format d'email invalide pour {username}.")
                return False, "Format d'email invalide."

            # Vérification quota licence
            license_service = self.service_locator.get('license_service')
            if not license_service.can_add_user(role):
                print(f"[ERROR] user_management_service: Quota atteint pour le rôle {role}.")
                return False, f"Quota de sièges atteint pour le rôle {role}."

            # Validation mot de passe
            if len(password) < 8 or not any(char.isdigit() for char in password):
                print(f"[ERROR] user_management_service: Mot de passe trop faible pour '{username}'.")
                logger.warning(f"[USER_MGMT] Échec de création : Mot de passe trop faible pour {username}.")
                return False, "Le mot de passe doit faire 8 car. minimum et contenir un chiffre."

            # Hachage et insertion
            hashed = login_svc._hash_password(password)
            logger.debug(f"[USER_MGMT] Mot de passe haché pour {username}")
            
            initial_perms = json.dumps({})
            query = "INSERT INTO users (username, password, role, email, permissions_json) VALUES (?, ?, ?, ?, ?)"
            db_mgr.execute_query(query, (username, hashed, role, email, initial_perms))
            
            # Audit et licence
            activity_mgr.record_activity(
                operator_id,
                "USER_CREATED",
                f"Création de l'utilisateur {username}",
                category="SECURITY"
            )
            license_service.increment_seat_count(role)

            logger.info(f"[USER_MGMT] Utilisateur {username} créé avec succès.")
            return True, f"Utilisateur {username} créé avec succès."
            
        except Exception as e:
            logger.error(f"Échec de la création de l'utilisateur {username} : {e}", exc_info=True)
            if "UNIQUE constraint failed: users.username" in str(e):
                print(f"[ERROR] user_management_service: Conflit de nom d'utilisateur ('{username}' existe déjà).")
                return False, "Ce nom d'utilisateur existe déjà."
            print(f"[ERROR] user_management_service: Erreur lors de la création : {e}")
            return False, str(e)

    def update_user(self, user_id: int, data_to_update: Dict[str, Any], operator_id: int) -> Tuple[bool, str]:
        """Met à jour le rôle et l'email d'un utilisateur existant."""
        print(f"[DEBUG] user_management_service: Mise à jour de l'utilisateur ID {user_id}.")
        try:
            operator_res = db_mgr.execute_query("SELECT role FROM users WHERE id = ?", (operator_id,), fetch=True)
            operator_role = operator_res[0]['role'] if operator_res else None

            user_to_update_res = db_mgr.execute_query("SELECT username FROM users WHERE id = ?", (user_id,), fetch=True)
            if not user_to_update_res:
                return False, "Utilisateur non trouvé."

            if user_to_update_res[0]['username'] == 'admin' and data_to_update.get('role') != 'Admin':
                print(f"[ERROR] user_management_service: Tentative de déclassement du compte root.")
                logger.warning(f"Tentative interdite de modification du rôle Admin pour le compte root (ID: {user_id})")
                return False, "Impossible de modifier le rôle du compte admin."

            # Filtrer les champs autorisés
            allowed_fields = ['role', 'email', 'fullname', 'phone', 'position', 'hourly_wage', 'sales_commission_pct']
            sensitive_fields = ['country_code', 'currency', 'hire_date', 'date_of_birth', 'national_number']

            if operator_role in ['Admin', 'Company']:
                allowed_fields.extend(sensitive_fields)

            updates = {k: v for k, v in data_to_update.items() if k in allowed_fields}
            if not updates:
                return False, "Aucune donnée valide à mettre à jour."

            # Chiffrer le numéro national si présent
            if 'national_number' in updates and updates['national_number']:
                logger.debug(f"Chiffrement du numéro national pour l'utilisateur ID {user_id}")
                updates['national_number'] = EncryptionService.encrypt(updates['national_number'])
            
            # Verrouiller le salaire si une nouvelle valeur est fournie
            if 'hourly_wage' in updates and updates['hourly_wage'] is not None:
                logger.debug(f"Verrouillage du salaire pour l'utilisateur ID {user_id}")
                updates['is_wage_locked'] = 1

            set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
            values = list(updates.values()) + [user_id]
            query = f"UPDATE users SET {set_clause} WHERE id = ?"
            db_mgr.execute_query(query, tuple(values))
            
            activity_mgr.record_activity(
                operator_id,
                "USER_UPDATED",
                f"Mise à jour utilisateur ID {user_id} avec les données: {list(updates.keys())}",
                category="SECURITY"
            )
            print(f"[DEBUG] user_management_service: Mise à jour réussie pour l'utilisateur ID {user_id}.")
            return True, "Utilisateur mis à jour avec succès."
        except Exception as e:
            print(f"[ERROR] user_management_service: Échec de la mise à jour : {e}")
            logger.error(f"Erreur lors de la mise à jour de l'utilisateur {user_id} : {e}")
            return False, str(e)

    def unlock_wage(self, user_id: int, operator_id: int) -> bool:
        """Déverrouille le champ de rémunération pour un utilisateur."""
        from infra.permission_service import is_allowed, MANAGE_WAGES

        operator_res = db_mgr.execute_query("SELECT role FROM users WHERE id = ?", (operator_id,), fetch=True)
        operator_role = operator_res[0]['role'] if operator_res else None

        if not is_allowed(operator_role, MANAGE_WAGES, operator_id):
            logger.warning(f"Tentative non autorisée de déverrouillage de salaire par l'opérateur {operator_id}.")
            return False

        try:
            query = "UPDATE users SET is_wage_locked = 0 WHERE id = ?"
            db_mgr.execute_query(query, (user_id,))
            activity_mgr.record_activity(operator_id, "WAGE_UNLOCKED", f"Déverrouillage du salaire pour l'utilisateur ID {user_id}", category="SECURITY")
            logger.info(f"Champ de rémunération déverrouillé pour l'utilisateur {user_id} par l'opérateur {operator_id}.")
            return True
        except Exception as e:
            logger.error(f"Erreur lors du déverrouillage du salaire pour {user_id}: {e}")
            return False

    def reset_user_password(self, user_id: int, operator_id: int) -> Tuple[Optional[str], str]:
        """Génère un nouveau mot de passe temporaire pour un utilisateur."""
        print(f"[DEBUG] user_management_service: Demande de réinitialisation de mot de passe pour l'ID {user_id}.")
        logger.info(f"Demande de réinitialisation de mot de passe pour l'utilisateur ID: {user_id}")
        try:
            check_query = "SELECT username FROM users WHERE id = ?"
            res = db_mgr.execute_query(check_query, (user_id,), fetch=True)
            if not res or res[0][0] == 'admin':
                print(f"[ERROR] user_management_service: Réinitialisation impossible pour le compte root.")
                return None, "Impossible de réinitialiser le mot de passe du compte admin."

            alphabet = string.ascii_letters + string.digits
            temp_password = ''.join(secrets.choice(alphabet) for i in range(10))
            hashed = login_svc._hash_password(temp_password)
            
            query = "UPDATE users SET password = ?, must_change_password = 1 WHERE id = ?"
            db_mgr.execute_query(query, (hashed, user_id))
            
            activity_mgr.record_activity(
                operator_id,
                "USER_PASSWORD_RESET",
                f"Réinitialisation du mot de passe pour l'utilisateur ID {user_id}",
                category="SECURITY"
            )
            print(f"[DEBUG] user_management_service: Mot de passe réinitialisé pour l'utilisateur ID {user_id}.")
            return temp_password, "Mot de passe réinitialisé avec succès."
        except Exception as e:
            print(f"[ERROR] user_management_service: Échec du reset : {e}")
            logger.error(f"Erreur lors de la réinitialisation du mot de passe pour {user_id} : {e}")
            return None, str(e)

    def request_forgot_password(self, username: str) -> Dict[str, Any]:
        """
        Gère la demande de 'Mot de passe oublié'.
        Identifie le supérieur et consigne la demande dans l'audit trail.
        """
        print(f"[DEBUG] user_management_service: Demande de récupération de mot de passe pour '{username}'.")
        logger.info(f"Demande de récupération de mot de passe pour : {username}")
        superior_name = login_svc.get_superior_username(username)
        
        activity_mgr.record_activity(
            0, 
            "FORGOT_PASSWORD_REQUEST", 
            f"L'utilisateur '{username}' sollicite un nouveau mot de passe auprès de '{superior_name}'",
            category="SECURITY"
        )
        
        return {"success": True, "superior": superior_name}
