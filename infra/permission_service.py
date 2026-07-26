import logging
import json
from datetime import datetime
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

# Définition des constantes d'actions
ACCESS_JOURNAL = "ACCESS_JOURNAL"
EXPORT_CATALOG = "export_catalog"
EXPORT_SETTINGS = "export_settings"
RESTORE_BACKUP = "RESTORE_BACKUP"
DELETE_PARTNER = "delete_partner"
BULK_CHANGE_TYPE = "bulk_change_type"
MODIFY_PARTNER = "modify_partner"
VIEW_TAT_PRICES = "view_tat_prices"
BLOCK_UI_RESOURCES = "block_ui_resources"
ADD_COMMENT_ONLY = "add_comment_only"
RUN_SYSTEM_TESTS = "run_system_tests"
MANAGE_TEAM = "manage_team"
ACCESS_DEV_TOOLS = "access_dev_tools"
ACCESS_PARTNERS = "ACCESS_PARTNERS"
ACCESS_DATABASE_TAB = "access_database_tab"
ACCESS_PROSPECTS = "ACCESS_PROSPECTS"
ACCESS_STAFF = "ACCESS_STAFF"
ACCESS_SETTINGS = "ACCESS_SETTINGS"
MANAGE_WAGES = "manage_wages"

# Matrice des permissions par rôle
ROLE_PERMISSIONS = {
    "Admin": [
        "*",
        ACCESS_DATABASE_TAB
    ],
    "Editor": [
        ACCESS_JOURNAL, 
        EXPORT_CATALOG,
        ACCESS_PARTNERS,
        ACCESS_PROSPECTS, 
        MODIFY_PARTNER,
        DELETE_PARTNER,
        BULK_CHANGE_TYPE,
        VIEW_TAT_PRICES,
        RUN_SYSTEM_TESTS,
        ACCESS_STAFF,
        ACCESS_SETTINGS
    ],
    "Company": [
        RESTORE_BACKUP, 
        VIEW_TAT_PRICES, 
        EXPORT_CATALOG,
        RUN_SYSTEM_TESTS,
        ACCESS_PARTNERS,
        ACCESS_PROSPECTS,
        MODIFY_PARTNER,
        BULK_CHANGE_TYPE,
        DELETE_PARTNER,
        EXPORT_SETTINGS,
        MANAGE_TEAM,
        ACCESS_STAFF, 
        ACCESS_DATABASE_TAB, 
        ACCESS_SETTINGS,
        MANAGE_WAGES
    ],
    "Employee": [
        BLOCK_UI_RESOURCES,
        ADD_COMMENT_ONLY,
        ACCESS_PARTNERS,
        ACCESS_PROSPECTS,
        VIEW_TAT_PRICES
    ]
}

def is_allowed(role, action, user_id=None):
    """
    Vérifie si un rôle ou un utilisateur spécifique a la permission d'exécuter une action.
    Gère la hiérarchie RBAC et les permissions granulaires JSON (Obj 48).
    """
    if not role: return False
    
    print(f"[DEBUG] permission_service: Vérification : Rôle='{role}', Action='{action}', UserID='{user_id}'.")
    logger.debug(f"Vérification d'accès : Rôle='{role}', Action='{action}', UserID='{user_id}'")
    
    # 1. Vérification par rôle (RBAC Standard)
    permissions = ROLE_PERMISSIONS.get(role.capitalize() if role else "", [])
    if "*" in permissions: 
        print(f"[DEBUG] permission_service: Accès accordé par rôle (Admin) : {action}.")
        return True
    
    if action in permissions:
        print(f"[DEBUG] permission_service: Accès accordé par rôle : {action}.")
        return True

    # 2. Vérification Granulaire (Permissions spécifiques par utilisateur)
    if user_id:
        print(f"[DEBUG] permission_service: Vérification des permissions granulaires pour UserID='{user_id}'...")
        user_perms = get_user_granular_permissions(user_id)
        perm_data = user_perms.get(action)
        
        if isinstance(perm_data, dict):
            # Gestion des accès à durée limitée (Obj 48)
            expires_at_str = perm_data.get("expires_at")
            if expires_at_str:
                try:
                    expires_at = datetime.fromisoformat(expires_at_str)
                    if datetime.now() > expires_at:
                        print(f"[DEBUG] permission_service: Permission '{action}' expirée pour l'utilisateur {user_id}.")
                        logger.info(f"Permission '{action}' expirée pour l'utilisateur {user_id}")
                        return False
                except ValueError:
                    print(f"[ERROR] permission_service: Format de date invalide pour la permission '{action}'.")
                    logger.error(f"Format de date invalide pour la permission '{action}'")
                    return False
            
            allowed = perm_data.get("value", False)
            if allowed:
                print(f"[DEBUG] permission_service: Accès accordé par permission granulaire : {action}.")
            return allowed
            
        allowed = bool(perm_data)
        if allowed:
            print(f"[DEBUG] permission_service: Accès accordé par permission granulaire : {action}.")
        return allowed

    print(f"[DEBUG] permission_service: Accès refusé pour : {action}.")
    logger.warning(f"Accès refusé pour : {action}")
    return False

def get_user_granular_permissions(user_id):
    """Récupère le dictionnaire de permissions depuis la base de données (Obj 29/48)."""
    print(f"[DEBUG] permission_service: Récupération des permissions granulaires pour UserID {user_id}.")
    res = db_mgr.execute_query("SELECT permissions_json FROM users WHERE id = ?", (user_id,), fetch=True)
    if res and res[0][0]:
        try:
            logger.debug(f"Permissions JSON trouvées pour {user_id}.")
            return json.loads(res[0][0])
        except json.JSONDecodeError:
            return {}
    return {}

def can_monitor_status(role):
    """
    Détermine si le rôle peut voir les statuts détaillés des autres membres (Géo-Gating Obj 48).
    Privilège Hiérarchique : Admin et Editor bypassent le géo-gating.
    """
    if role and role.capitalize() in ["Admin", "Editor"]:
        return True
    import core.validation_service as val_svc
    return not val_svc.is_in_europe()

def should_restrict_ui(role):
    """Indique si l'interface doit bloquer les interactions sensibles."""
    return is_allowed(role, BLOCK_UI_RESOURCES)

def can_view_tat_prices(role):
    """Vérifie si l'utilisateur peut voir les prix nets."""
    return is_allowed(role, VIEW_TAT_PRICES)

def get_filtered_log_level(role):
    """Retourne le niveau de log minimal visible par le rôle."""
    r = role.capitalize() if role else ""
    if r in ["Admin", "Editor"]: return "DEBUG"
    if r == "Company": return "INFO"
    return "WARNING"
