import logging
import json
from datetime import datetime
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

# Définition des constantes d'actions 
ACCESS_JOURNAL = "access_journal"
EXPORT_CATALOG = "export_catalog"
EXPORT_SETTINGS = "export_settings"
RESTORE_BACKUP = "restore_backup"
DELETE_PARTNER = "delete_partner"
MODIFY_PARTNER = "modify_partner"
VIEW_TAT_PRICES = "view_tat_prices"
BLOCK_UI_RESOURCES = "block_ui_resources"
ADD_COMMENT_ONLY = "add_comment_only"
RUN_SYSTEM_TESTS = "run_system_tests"
MANAGE_TEAM = "manage_team"
ACCESS_DEV_TOOLS = "access_dev_tools"
ACCESS_PARTNERS = "access_partners"
ACCESS_PROSPECTS = "access_prospects"

# Matrice des permissions par rôle
ROLE_PERMISSIONS = {
    "Admin": ["*"],
    "Editor": [
        ACCESS_JOURNAL, 
        EXPORT_CATALOG,
        ACCESS_PARTNERS,
        ACCESS_PROSPECTS, 
        MODIFY_PARTNER, 
        DELETE_PARTNER, 
        VIEW_TAT_PRICES,
        RUN_SYSTEM_TESTS
    ],
    "Company": [
        RESTORE_BACKUP, 
        VIEW_TAT_PRICES, 
        EXPORT_CATALOG,
        RUN_SYSTEM_TESTS,
        ACCESS_PARTNERS,
        ACCESS_PROSPECTS,
        MODIFY_PARTNER,
        DELETE_PARTNER,
        EXPORT_SETTINGS,
        MANAGE_TEAM
    ],
    "Employee": [
        BLOCK_UI_RESOURCES,
        ADD_COMMENT_ONLY
    ]
}

def is_allowed(role, action, user_id=None):
    """
    Vérifie si un rôle ou un utilisateur spécifique a la permission d'exécuter une action.
    Gère la hiérarchie RBAC et les permissions granulaires JSON (Obj 48).
    """
    print(f"[PERMS] Vérification d'accès : Rôle='{role}', Action='{action}', UserID='{user_id}'")
    logger.debug(f"Vérification d'accès : Rôle='{role}', Action='{action}', UserID='{user_id}'")
    if not role: return False
    
    # 1. Vérification par rôle (RBAC Standard)
    permissions = ROLE_PERMISSIONS.get(role, [])
    if "*" in permissions:
        print(f"[PERMS] Accès accordé par rôle (Admin) : {action}")
        logger.info(f"Accès accordé par rôle (Admin) : {action}")
        return True
    
    if action in permissions:
        print(f"[PERMS] Accès accordé par rôle : {action}")
        logger.info(f"Accès accordé par rôle : {action}")
        return True

    # 2. Vérification Granulaire (Permissions spécifiques par utilisateur)
    if user_id:
        print(f"[PERMS] Vérification des permissions granulaires pour UserID='{user_id}'...")
        user_perms = get_user_granular_permissions(user_id)
        perm_data = user_perms.get(action)
        
        if isinstance(perm_data, dict):
            # Gestion des accès à durée limitée (Obj 48)
            expires_at_str = perm_data.get("expires_at")
            if expires_at_str:
                try:
                    expires_at = datetime.fromisoformat(expires_at_str)
                    if datetime.now() > expires_at:
                        logger.info(f"Permission '{action}' expirée pour l'utilisateur {user_id}")
                        print(f"[PERMS] Permission '{action}' expirée pour l'utilisateur {user_id}.")
                        return False
                except ValueError:
                    logger.error(f"Format de date invalide pour la permission '{action}'")
                    return False
            if perm_data.get("value", False):
                print(f"[PERMS] Accès accordé par permission granulaire : {action}")
                logger.info(f"Accès accordé par permission granulaire : {action}")
                return True
            
        if bool(perm_data):
            print(f"[PERMS] Accès accordé par permission granulaire : {action}")
            logger.info(f"Accès accordé par permission granulaire : {action}")
            return True

    print(f"[PERMS] Accès refusé pour : {action}")
    logger.warning(f"Accès refusé pour : {action}")
    return False

def get_user_granular_permissions(user_id):
    """Récupère le dictionnaire de permissions depuis la base de données (Obj 29/48)."""
    print(f"[PERMS] Récupération des permissions granulaires pour l'utilisateur ID : {user_id}")
    res = db_mgr.execute_query("SELECT permissions_json FROM users WHERE id = ?", (user_id,), fetch=True)
    if res and res[0][0]:
        try:
            logger.debug(f"Permissions JSON trouvées pour {user_id}.")
            return json.loads(res[0][0])
        except json.JSONDecodeError:
            print(f"[ERROR] Permissions JSON invalides pour l'utilisateur ID : {user_id}")
            return {}
    print(f"[PERMS] Aucune permission granulaire trouvée pour l'utilisateur ID : {user_id}")
    return {}

def can_monitor_status(role):
    """
    Détermine si le rôle peut voir les statuts détaillés des autres membres (Géo-Gating Obj 48).
    Privilège Hiérarchique : Admin et Editor bypassent le géo-gating.
    """
    print(f"[PERMS] Vérification 'can_monitor_status' pour le rôle : {role}")
    if role in ["Admin", "Editor"]:
        logger.info(f"Rôle '{role}' autorisé à monitorer les statuts.")
        return True
    import core.validation_service as val_svc
    result = not val_svc.is_in_europe()
    logger.info(f"Rôle '{role}' peut monitorer les statuts : {result} (Geo-Gating).")
    return result

def should_restrict_ui(role):
    """Indique si l'interface doit bloquer les interactions sensibles."""
    print(f"[PERMS] Vérification 'should_restrict_ui' pour le rôle : {role}")
    return is_allowed(role, BLOCK_UI_RESOURCES)

def can_view_tat_prices(role):
    """Vérifie si l'utilisateur peut voir les prix nets."""
    print(f"[PERMS] Vérification 'can_view_tat_prices' pour le rôle : {role}")
    return is_allowed(role, VIEW_TAT_PRICES)

def get_filtered_log_level(role):
    """Retourne le niveau de log minimal visible par le rôle."""
    print(f"[PERMS] Récupération du niveau de log filtré pour le rôle : {role}")
    if role in ["Admin", "Editor"]: return "DEBUG"
    if role == "Company": return "INFO"
    return "WARNING"
