import datas.database_manager as db_mgr
import datas.settings_service as settings_service
import logging
import csv
import os
from datetime import datetime
import sys
import threading
from typing import Optional, List, Union, Tuple, Callable, Dict, Any

logger = logging.getLogger(__name__)

class LogLevel:
    """Niveaux de criticité pour les actions journalisées (audit trail)."""
    INFO = "INFO"
    CRITICAL = "CRITICAL"

def record_activity(user_id: int, action: str, details: str = "", category: str = "GENERAL", level: str = LogLevel.INFO) -> None:
    """
    Enregistre une action utilisateur dans la base d'audit, en respectant
    le niveau de journalisation configuré pour les employés.
    L'enregistrement est asynchrone pour ne pas bloquer l'UI.
    """
    def _async_record():
        # Utiliser le verrou global de la DB pour éviter les écritures pendant un basculement.
        with db_mgr.db_lock:
            # --- Logique de filtrage des logs ---
            # Vérifier si les tables existent avant de requêter (éviter crash au démarrage)
            try:
                if not db_mgr.table_exists("users") or not db_mgr.table_exists("audit_trail"):
                    logger.debug(f"[AUDIT] Tables non disponibles, skip")
                    return
            
                user_info = db_mgr.execute_query("SELECT role FROM users WHERE id = ?", (user_id,), fetch=True)
                user_role = user_info[0][0] if user_info else None
            except Exception as e:
                # Si la connexion à la DB échoue (ex: pendant un changement), on sort silencieusement.
                # C'est le comportement attendu pour une erreur "unable to open database file".
                logger.debug(f"[AUDIT] Impossible de vérifier l'utilisateur ou les tables, skip log: {e}")
                return

            should_log = False
            # 1. Les actions critiques sont toujours enregistrées.
            if level == LogLevel.CRITICAL:
                should_log = True
            # 2. Les actions des non-employés sont toujours enregistrées.
            elif user_role != "Employee":
                should_log = True
            # 3. Pour les employés, on vérifie leur paramètre de log.
            else:
                employee_log_level = settings_service.get_setting('Employee', 'log_level', user_id)
                if employee_log_level == 'Full':
                    should_log = True
            # --- Fin de la logique de filtrage ---

            if not should_log:
                logger.debug(f"[AUDIT] Ignoré (Reduced Log): User {user_id} ({level}) - {action}")
                return

            # Correction du nom de la table et des colonnes pour correspondre à 'audit_trail'
            query = "INSERT INTO audit_trail (user_id, action, details, category, level) VALUES (?, ?, ?, ?, ?)"
            try:
                # 1. Enregistrement en base de données
                db_mgr.execute_query(query, (user_id, action, details, category, level))

                # 2. Duplication optionnelle dans le fichier session.log
                should_log_to_file = settings_service.get_setting('Employee', 'log_to_local_file', user_id, default='True') == 'True'
                if should_log_to_file:
                    logger.info(f"[AUDIT] User {user_id} | {category} ({level}): {action} | {details}")

            except Exception as e:
                # On utilise logger ici au lieu de print pour éviter les récursions avec le redirecteur stdout
                logger.error(f"[AUDIT ERROR] Échec de l'enregistrement : {e}")

    # Lancement en thread daemon pour ne pas bloquer la fermeture de l'app ou l'UI
    threading.Thread(target=_async_record, daemon=True).start()

def get_session_report(user_id: Optional[int] = None) -> str:
    """Récupère et formate les activités pour le dashboard."""
    print(f"[DEBUG] activity_service: Extraction du rapport d'activité (Filtre User ID: {user_id})...")
    logger.info(f"Extraction du rapport d'activité pour user_id: {user_id}")
    query = """
            SELECT a.timestamp, u.username, a.action, a.details 
            FROM audit_trail a
            JOIN users u ON a.user_id = u.id
        """
    params = []
    if user_id:
        query += " WHERE a.user_id = ?"
        params.append(user_id)
    query += " ORDER BY a.timestamp DESC LIMIT 100"
    
    rows = db_mgr.execute_query(query, tuple(params), fetch=True) or []
    return "".join([f"[{r[0]}] {r[1]} -> {r[2]} ({r[3]})\n" for r in rows])

def get_formatted_session_logs(user_id: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    Récupère les journaux d'audit et les formate en une liste de dictionnaires
    pour l'affichage dans l'interface (Worksheets / Historique).
    """
    query = """
        SELECT a.timestamp, u.username, a.action, a.details, a.category, a.level
        FROM audit_trail a
        JOIN users u ON a.user_id = u.id
    """
    params = []
    if user_id:
        query += " WHERE a.user_id = ?"
        params.append(user_id)
    
    query += " ORDER BY a.timestamp DESC LIMIT 500"
    
    try:
        rows = db_mgr.execute_query(query, tuple(params), fetch=True) or []
        logs = []
        for row in rows:
            logs.append({
                "date": datetime.fromisoformat(row['timestamp']).strftime('%Y-%m-%d'),
                "time": datetime.fromisoformat(row['timestamp']).strftime('%H:%M:%S'),
                "username": row['username'],
                "action": row['action'],
                "details": row['details'],
            })
        return logs
    except Exception as e:
        logger.error(f"Erreur get_formatted_session_logs pour user_id {user_id}: {e}", exc_info=True)
        return []

def export_activities_to_csv(file_path: Optional[str] = None) -> Optional[str]:
    """Exporte l'historique d'audit en format CSV."""
    if not file_path:
        file_path = f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    print(f"[DEBUG] activity_service: Exportation du journal d'audit vers {file_path}...")
    logger.info(f"Début de l'exportation CSV vers {file_path}")
    query = """
        SELECT a.timestamp, u.username, a.action, a.details 
        FROM audit_trail a
        JOIN users u ON a.user_id = u.id
        ORDER BY a.timestamp DESC
    """
    try:
        rows = db_mgr.execute_query(query, fetch=True) or []
        with open(file_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Date/Heure", "Utilisateur", "Action", "Détails"])
            writer.writerows(rows)
        print(f"[DEBUG] activity_service: {len(rows)} lignes exportées avec succès.")
        logger.info(f"Audit exporté vers {file_path} ({len(rows)} lignes).")
        return file_path
    except Exception as e:
        print(f"[ERROR] activity_service: Échec de l'export CSV : {e}")
        logger.error(f"CSV Export Error: {e}")
        return None

def filter_logs(log_history: List[str], filter_level: str) -> List[str]:
    """Filtre une liste de logs selon le niveau spécifié."""
    if filter_level == "TOUT": return log_history
    return [log for log in log_history if f" - {filter_level} - " in log or f"[{filter_level}]" in log]

def export_logs_to_file(file_path: str, log_history: List[str], filter_level: str) -> Tuple[bool, str]:
    """Filtre et écrit les logs dans un fichier physique."""
    try:
        print(f"[DEBUG] activity_service: Exportation des logs (Niveau: {filter_level}) vers {file_path}...")
        filtered = filter_logs(log_history, filter_level)
        if not filtered: 
            print(f"[DEBUG] activity_service: Aucun log correspondant au filtre {filter_level}.")
            return False, "Aucun log correspondant."
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.writelines(filtered)
        print(f"[DEBUG] activity_service: {len(filtered)} entrées de log exportées vers {file_path}.")
        return True, f"Journal exporté : {os.path.basename(file_path)}"
    except Exception as e:
        print(f"[ERROR] activity_service: Échec de l'export des logs : {e}")
        logger.error(f"Log Export Error: {e}")
        return False, str(e)

def get_last_login_date(user_id: int) -> Optional[str]:
    """
        Récupère la date de la dernière connexion réussie pour un utilisateur.
        Retourne la date au format ISO 8601 (YYYY-MM-DD HH:MM:SS) ou None.
        """
    query = """
        SELECT timestamp FROM audit_trail
        WHERE user_id = ? AND action = 'LOGIN'
        ORDER BY timestamp DESC
        LIMIT 1
    """
    try:
        result = db_mgr.execute_query(query, (user_id,), fetch=True)
        if result and result[0][0]:
            return result[0][0]
        return None
    except Exception as e:
        logger.error(f"Erreur lors de la récupération de la dernière connexion pour user_id {user_id}: {e}")
        return None

def setup_logging_to_ui(status_callback: Callable) -> None:
    """
    Redirige stdout et les flux logging vers un callback UI (Objectif 34).
    """
    logger.info("[INFRA] Activation de la redirection des logs vers l'UI...")
    # 1. Capture de stdout
    class StdoutRedirector:
        def __init__(self, callback): self.callback = callback
        def write(self, s):
            if s.strip(): self.callback(s.strip())
        def flush(self): pass

    sys.stdout = StdoutRedirector(status_callback)

    # 2. Capture des logs
    class UIHandler(logging.Handler):
        def __init__(self, ui_callback):
            super().__init__()
            self.ui_callback = ui_callback

        def emit(self, record):
            try:
                msg = self.format(record)
                level_map = {
                    logging.DEBUG: "INFO", logging.INFO: "INFO",
                    logging.WARNING: "WARNING", logging.ERROR: "ERROR",
                    logging.CRITICAL: "ERROR"
                }
                ui_level = level_map.get(record.levelno, "INFO")
                self.ui_callback(msg, level=ui_level)
            except Exception:
                self.handleError(record)

    ui_handler = UIHandler(status_callback)
    ui_handler.setFormatter(logging.Formatter('%(asctime)s - [%(levelname)s] - %(message)s', datefmt='%H:%M:%S'))
    logging.getLogger().addHandler(ui_handler)
    logger.info("[INFRA] Handlers de logs UI opérationnels.")
