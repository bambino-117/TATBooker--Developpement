import logging
import datas.database_manager as db_mgr
import hashlib
import json
import secrets
import string
from typing import Optional, Dict, Any, Tuple
import infra.permission_service as perms_svc
import infra.activity_service as activity_svc

logger = logging.getLogger(__name__)

def _hash_password(password: str) -> str:
    """Hache un mot de passe en utilisant SHA256."""
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate(identifier: str, password: str) -> Optional[Dict[str, Any]]:
    """
    Vérifie les identifiants en base de données.
    Retourne un dictionnaire compatible JSON (user_id, role, username) si succès.
    """
    try:
        logger.info(f"Tentative de connexion pour l'identifiant : {identifier}")
        hashed_password = _hash_password(password)
        
        # Utilisation de la table 'users' unifiée (V2.83)
        query = "SELECT id, role, username FROM users WHERE (username = ? OR employee_id = ?) AND password = ?"
        result = db_mgr.execute_query(query, (identifier, identifier, hashed_password), fetch=True)
        
        if result:
            user_data = result[0]
            # Normalisation de la casse du rôle récupéré en base (ex: admin -> Admin)
            role = user_data[1].capitalize() if user_data[1] else ""
            logger.info(f"Authentification réussie : {user_data[2]} (Rôle: {role})")
            # Retour avec la clé 'user_id' pour compatibilité directe avec WebApi.login
            return {
                "user_id": user_data[0],
                "role": role,
                "username": user_data[2],
                "success": True,
                "permissions": perms_svc.ROLE_PERMISSIONS.get(role, [])
            }
        
        logger.warning(f"Échec d'authentification pour : {identifier}")
        return None
    except Exception as e:
        logger.error(f"Erreur critique lors de l'authentification : {str(e)}", exc_info=True)
        return None

def update_password(user_id: int, current_password: str, new_password: str) -> Tuple[bool, str]:
    """Vérifie l'ancien mot de passe et met à jour le nouveau."""
    hashed_current = _hash_password(current_password)
    check_query = "SELECT id FROM users WHERE id = ? AND password = ?"
    user = db_mgr.execute_query(check_query, (user_id, hashed_current), fetch=True)
    if not user:
        logger.warning(f"[AUTH] Échec de mise à jour : Mot de passe actuel incorrect pour ID {user_id}.")
        return False, "Le mot de passe actuel est incorrect."
    
    # Mise à jour du mot de passe et réinitialisation du flag de changement forcé
    db_mgr.execute_query("UPDATE users SET password = ?, must_change_password = 0 WHERE id = ?", (_hash_password(new_password), user_id))
    logger.info(f"[AUTH] Mot de passe mis à jour avec succès pour l'utilisateur ID : {user_id}.")
    return True, "Mot de passe mis à jour avec succès."

def create_employee(username: str, first_name: str, last_name: str, date_of_birth: str, 
                   national_number: str, phone_pro: str, role: str, perms_dict: dict, 
                   creator_id: int = 0) -> Tuple[bool, str, str]:
    """
    Crée un nouvel utilisateur avec mot de passe à usage unique et informations complètes.
    
    Args:
        username: Nom d'utilisateur (prénom.nom)
        first_name: Prénom
        last_name: Nom de famille
        date_of_birth: Date de naissance (YYYY-MM-DD)
        national_number: Numéro national (préformaté selon le pays)
        phone_pro: Téléphone professionnel (préformaté selon le pays)
        role: Rôle de l'utilisateur
        perms_dict: Dictionnaire des permissions
        creator_id: ID de l'utilisateur créateur
    
    Returns:
        tuple: (success: bool, message: str, temp_password: str)
    """
    try:
        logger.info(f"[USER_MGMT] Création d'un nouvel employé : {first_name} {last_name} ({username}, Rôle: {role})")
        
        # Génération d'un mot de passe temporaire robuste (Obj 35)
        alphabet = string.ascii_letters + string.digits + "!@#$%"
        temp_password = ''.join(secrets.choice(alphabet) for i in range(12))
        hashed_password = _hash_password(temp_password)
        logger.debug(f"[USER_MGMT] Mot de passe temporaire généré.")
        
        # Génération de l'email professionnel
        company_name = "tatbooker"  # À récupérer depuis settings si nécessaire
        email = f"{username}@{company_name}.com"
        
        perms_json = json.dumps(perms_dict)
        
        query = """
            INSERT INTO users (
                username, password, role, first_name, last_name, date_of_birth,
                national_number, email, phone_pro, permissions_json, 
                must_change_password, creator_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
        """
        
        db_mgr.execute_query(query, (
            username, hashed_password, role, first_name, last_name, date_of_birth,
            national_number, email, phone_pro, perms_json, creator_id
        ))
        logger.info(f"[USER_MGMT] Utilisateur {username} inséré en base de données.")
        
        # Simulation d'envoi d'email (Log console pour le dev)
        logger.info(f"--- EMAIL SIMULATION ---")
        logger.info(f"To: {email}")
        logger.info(f"Subject: Vos accès TATBooker")
        logger.info(f"Nom complet: {first_name} {last_name}")
        logger.info(f"Username: {username}")
        logger.info(f"Password (single-use): {temp_password}")
        logger.info(f"Date de naissance: {date_of_birth}")
        logger.info(f"Numéro national: {national_number}")
        logger.info(f"Téléphone pro: {phone_pro}")

        # Enregistrement dans l'Audit Trail (Obj 48)
        activity_svc.record_activity(
            user_id=creator_id,
            action="USER_CREATED_WITH_PERMS",
            details=f"Création de {first_name} {last_name} ({username}, {role}) avec permissions: {perms_json}",
            category="SECURITY"
        )
        
        return True, f"Utilisateur {username} créé avec succès", temp_password
        
    except Exception as e:
        logger.error(f"[USER_MGMT] Échec de la création de l'utilisateur {username} : {e}", exc_info=True)
        return False, f"Erreur : {str(e)}", ""

def update_user_status(user_id: int, status: str) -> bool:
    """
    Met à jour le statut de présence de l'utilisateur (Obj 48).
    Statuts valides : 'En travail', 'En pause', 'Absent'.
    """
    try:
        query = "UPDATE users SET current_status = ? WHERE id = ?"
        db_mgr.execute_query(query, (status, user_id))
        logger.info(f"Statut utilisateur {user_id} mis à jour : {status}")
        return True
    except Exception as e:
        logger.error(f"Erreur mise à jour statut : {e}")
        return False

def update_user_permissions(user_id: int, perms_dict: dict, operator_id: int) -> bool:
    """
    Modifie les permissions granulaires d'un utilisateur et trace l'action (Obj 48).
    """
    try:
        perms_json = json.dumps(perms_dict)
        query = "UPDATE users SET permissions_json = ? WHERE id = ?"
        db_mgr.execute_query(query, (perms_json, user_id))
        logger.info(f"[USER_MGMT] Permissions mises à jour pour User ID {user_id}.")
        
        # Audit Trail obligatoire pour la sécurité
        activity_svc.record_activity(
            user_id=operator_id,
            action="UPDATE_USER_PERMISSIONS",
            details=f"Modification des droits pour User ID {user_id}: {perms_json}",
            category="SECURITY"
        )
        return True
    except Exception as e:
        logger.error(f"Erreur lors de la modification des permissions : {e}")
        return False

def get_superior_username(username: str) -> str:
    """
    Récupère le nom d'utilisateur du supérieur hiérarchique (créateur du compte).
    Si aucun créateur n'est défini, retourne l'administrateur par défaut.
    """
    try:
        # Vérifier d'abord si l'utilisateur existe
        user_exists_query = "SELECT id FROM users WHERE username = ?"
        user_res = db_mgr.execute_query(user_exists_query, (username,), fetch=True)
        if not user_res:
            logger.warning(f"Tentative de récupération du supérieur pour un utilisateur inexistant : {username}")
            # Retourne un nom générique pour éviter de confirmer l'existence d'un compte
            return "Administrateur" 
            
        # On cherche le username du créateur via une jointure sur la table users
        query = """
            SELECT creator.username 
            FROM users u
            LEFT JOIN users creator ON u.creator_id = creator.id
            WHERE u.username = ?
        """
        res = db_mgr.execute_query(query, (username,), fetch=True)
        if res and res[0][0]:
            return res[0][0]
        
        # Fallback sur l'administrateur principal
        return "admin"
    except Exception as e:
        logger.error(f"Erreur lors de la recherche du supérieur pour {username} : {e}")
        return "Administrateur"
