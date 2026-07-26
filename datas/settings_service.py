import datas.database_manager as db_mgr
import logging
import json

logger = logging.getLogger(__name__)

# Cache mémoire pour accélérer les lectures répétées au démarrage (Obj 42)
_settings_cache = {}

# Liste des paramètres par défaut (Catégorie, User_ID, Clé, Valeur)
DEFAULT_SETTINGS = [
    ('Company', 0, 'agency_name', 'Bobo Recrute'),
    ('Company', 0, 'agency_margin', '20'),
    ('Company', 0, 'currency_main', 'EUR'),
    ('Company', 0, 'currency_secondary', 'ZAR'),
    ('Company', 0, 'status_reduced_logs', 'True'),
    ('Company', 0, 'business_sector_list', '["Tourisme", "Événementiel", "Restauration"]'),
    ('Company', 0, 'business_sector_active', 'Tourisme'),
    ('Editor', 0, 'status_full_journal', 'True'),
    ('Employee', 1, 'ui_language', 'Français'),
    ('Employee', 1, 'discreet_mode', 'False'),
    ('Editor', 0, 'cities_list', 'Johannesburg, Cape Town'),
    ('Company', 0, 'pricing_round_tat', 'True'),
    ('Company', 0, 'currency_exchange_rate', '20.0'),
    ('Company', 0, 'pricing_round_precision', '10'),
    ('Company', 0, 'persist_active_theme', 'False'),
    ('UI_State', 0, 'settings_section_general_folded', 'False'),
    ('UI_State', 0, 'settings_section_company_folded', 'False'),
    ('UI_State', 0, 'settings_section_account_folded', 'False'),
    ('UI_State', 0, 'settings_section_maintenance_folded', 'False'),
    ('UI_State', 0, 'settings_section_staff_folded', 'False'),
    ('UI_State', 0, 'settings_section_session_folded', 'False'),
    ('Session', 0, 'session_restore_enabled', 'True'),
    ('Session', 0, 'session_state_path', 'data/sessions')
]

def get_setting(categorie, cle, user_id=0):
    """
    Récupère une valeur de configuration.
    Gère l'héritage Maître-Esclave (Obj 48/53).
    """
    # 1. Vérification du cache
    cache_key = (categorie, cle, user_id)
    if cache_key in _settings_cache:
        return _settings_cache[cache_key]

    # Cas spécifique pour la journalisation des employés (contrôle granulaire)
    if categorie == 'Employee' and cle == 'log_level':
        # 1. Chercher un paramètre spécifique à l'employé
        val_specifique = get_setting_direct(categorie, cle, user_id)
        if val_specifique is not None:
            return val_specifique
        # 2. Si non trouvé, on continue pour hériter du paramètre global de la compagnie

    # Par défaut, on utilise l'ID de l'utilisateur fourni
    effective_user_id = user_id

    # Logique de résolution de l'ID effectif
    # Vérifier d'abord si la table users existe (éviter crash au démarrage)
    try:
        res = db_mgr.execute_query("SELECT role, creator_id FROM users WHERE id = ?", (user_id,), fetch=True)
        if res:
            role, creator_id = res[0]
            # Les employés héritent des paramètres 'Company' de leur créateur (maître)
            if role == "Employee" and categorie == "Company":
                effective_user_id = creator_id or 0
                logger.debug(f"Héritage Settings : User {user_id} (Employee) lit '{cle}' depuis Master {effective_user_id}")
            # Les autres rôles lisent les paramètres globaux (user_id=0) pour les catégories non-spécifiques à l'utilisateur
            elif role in ("Admin", "Company", "Editor") and categorie in ("Company", "Editor", "UI_State"):
                effective_user_id = 0
    except Exception as e:
        # Si la table n'existe pas encore (démarrage), on continue avec user_id par défaut
        logger.debug(f"[SETTINGS] Table users non disponible au démarrage : {e}")
        pass

    val = get_setting_direct(categorie, cle, effective_user_id)
    
    # 2. Mise en cache
    _settings_cache[cache_key] = val
    
    logger.debug(f"Settings Get : {categorie}.{cle} (User {user_id}, Effective {effective_user_id}) -> {val}")
    return val

def get_setting_direct(categorie, cle, user_id):
    """Récupère une valeur de configuration sans logique d'héritage (utilisé en interne)."""
    query = "SELECT valeur FROM configuration WHERE categorie = ? AND cle = ? AND user_id = ?"
    try:
        result = db_mgr.execute_query(query, (categorie, cle, user_id), fetch=True)
        val = result[0][0] if result else None
        return val
    except Exception as e:
        # Si la table n'existe pas encore (démarrage), retourner None
        logger.debug(f"[SETTINGS] Table configuration non disponible : {e}")
        return None

def save_setting(categorie, cle, valeur, user_id=0):
    """Enregistre ou met à jour un paramètre (Upsert)."""
    # Lazy import pour casser la dépendance circulaire
    import infra.activity_service as activity_srv

    logger.info(f"[CONFIG] Mise à jour de {cle} ({categorie}) -> {valeur} (User {user_id})")
    
    # Invalidation du cache pour forcer la relecture
    global _settings_cache
    _settings_cache.pop((categorie, cle, user_id), None)
    
    # Audit Trail : Enregistrement de la modification de configuration
    activity_srv.record_activity(0, f"Configuration modifiée : {cle} = {valeur} (Cat: {categorie})")
    
    query = """
        INSERT INTO configuration (categorie, user_id, cle, valeur)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(categorie, user_id, cle) DO UPDATE SET valeur = excluded.valeur
    """
    db_mgr.execute_query(query, (categorie, user_id, cle, valeur))

def get_all_by_category(categorie, user_id=0):
    """Récupère l'ensemble des paramètres d'une catégorie sous forme de dictionnaire."""
    query = "SELECT cle, valeur FROM configuration WHERE categorie = ? AND user_id = ?"
    rows = db_mgr.execute_query(query, (categorie, user_id), fetch=True)
    return {row[0]: row[1] for row in rows} if rows else {}

def ensure_default_settings():
    """Vérifie et insère les paramètres par défaut s'ils sont absents."""
    logger.info("[CONFIG] Vérification et injection des paramètres par défaut.")
    
    # Vérifier d'abord si la table existe
    if not db_mgr.table_exists("configuration"):
        logger.debug("[CONFIG] Table configuration non disponible, skip")
        return
    
    # Utilisation de ON CONFLICT pour compatibilité SQLite/PostgreSQL
    query = """
        INSERT INTO configuration (categorie, user_id, cle, valeur) 
        VALUES (?, ?, ?, ?) 
        ON CONFLICT DO NOTHING
    """
    for setting in DEFAULT_SETTINGS:
        try:
            db_mgr.execute_query(query, setting)
        except Exception as e:
            logger.debug(f"[CONFIG] Erreur insertion paramètre {setting}: {e}")

def initialize_default_user():
    """Crée un utilisateur par défaut et initialise les réglages de base."""
    logger.info("[CONFIG] Initialisation de l'utilisateur de test.")
    
    # Vérifier d'abord si la table existe
    if not db_mgr.table_exists("users"):
        logger.debug("[CONFIG] Table users non disponible, skip")
        return
    
    query = "INSERT INTO users (id, username, role) VALUES (1, 'User_Test', 'Admin') ON CONFLICT DO NOTHING"
    try:
        db_mgr.execute_query(query)
    except Exception as e:
        logger.debug(f"[CONFIG] Erreur insertion utilisateur test: {e}")
    
    # On s'assure que les clés de configuration minimales existent en base
    ensure_default_settings()

def reset_category_to_defaults(categorie, user_id=0):
    """Réinitialise tous les paramètres d'une catégorie aux valeurs définies dans DEFAULT_SETTINGS."""
    # Lazy import pour casser la dépendance circulaire
    import infra.activity_service as activity_srv

    logger.warning(f"[CONFIG] Réinitialisation d'usine : {categorie} (User {user_id})")
    
    activity_srv.record_activity(user_id, f"Réinitialisation d'usine effectuée pour la catégorie : {categorie}")
    
    for cat, _, cle, val in DEFAULT_SETTINGS:
        if cat == categorie:
            save_setting(cat, cle, val, user_id=user_id)

def export_settings_to_json(file_path):
    """Exporte l'intégralité de la table configuration en JSON pour sauvegarde."""
    # Lazy import pour casser la dépendance circulaire
    import infra.activity_service as activity_srv

    logger.info(f"[CONFIG] Exportation des paramètres vers {file_path}")
    query = "SELECT categorie, user_id, cle, valeur FROM configuration"
    rows = db_mgr.execute_query(query, fetch=True) or []
    
    # Structuration des données pour le JSON
    data = [{"categorie": r[0], "user_id": r[1], "cle": r[2], "valeur": r[3]} for r in rows]
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        error_msg = f"Échec de l'exportation des paramètres : {e}"
        logger.error(error_msg)
        activity_srv.record_activity(0, error_msg)
        return False
