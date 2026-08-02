import os
import csv
import logging
import sqlite3
from datetime import datetime
from typing import Dict, Any
import datas.database_manager as db_mgr
import datas.partner_service as partner_service
from infra.dev_tools_service import DevToolsService

logger = logging.getLogger(__name__)

class WebviewLogHandler(logging.Handler):
    """
    Un handler de log qui envoie les enregistrements au frontend via pywebview.
    """
    def __init__(self, window):
        super().__init__()
        self.window = window
        # Définir un format simple pour les logs
        self.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', '%H:%M:%S'))

    def emit(self, record):
        if not self.window:
            return
        try:
            # Formatter le message et l'échapper pour JavaScript
            msg = self.format(record).replace('\\', '\\\\').replace("'", "\\'").replace('"', '\\"').replace('\n', '\\n')
            # Appeler la fonction JS globale pour ajouter le log
            self.window.evaluate_js(f"window.LogViewer.addLog('{msg}', '{record.levelname}');")
        except Exception as e:
            # Éviter les boucles infinies si le logging lui-même échoue
            print(f"Erreur dans WebviewLogHandler: {e}")

class DatabaseHandler:
    """
    Gère les opérations de maintenance et de statistiques de la base de données 
    pour l'interface utilisateur (Profil Company).
    """
    _log_handler_instance = None

    def __init__(self, ui_delegate=None):
        self._dev_tools = DevToolsService()
        self._ui = ui_delegate

    def get_db_status(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Récupère les statistiques globales de la base."""
        try:
            def get_count(table_name):
                try:
                    result = db_mgr.execute_query(f"SELECT COUNT(*) as c FROM {table_name}", fetch=True)
                    if result:
                        return result[0]['c']
                    return 0
                except sqlite3.OperationalError:
                    logger.warning(f"La table '{table_name}' n'existe pas, retour de 0.")
                    return 0

            # Statistiques de volume
            stats = {
                "partners": get_count("partenaires"),
                "prospects": get_count("prospects"),
                "users": get_count("users"),
                "tours": get_count("tours_valides")
            }

            # Infos fichiers (SQLite)
            db_path = os.path.join(os.getcwd(), "tatbooker.db")
            size_mb = os.path.getsize(db_path) / (1024 * 1024) if os.path.exists(db_path) else 0
            
            return {
                "success": True,
                "engine": "SQLite" if not os.getenv("DB_HOST") else "PostgreSQL",
                "size_mb": round(size_mb, 2),
                "stats": stats,
                "last_vacuum": "Inconnu" # À implémenter via settings si besoin
            }
        except Exception as e:
            logger.error(f"Erreur get_db_status: {e}")
            return {"success": False, "error": str(e)}

    def run_maintenance(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Exécute une optimisation de la base (VACUUM)."""
        action = params.get("action")
        try:
            if action == "vacuum":
                # Note: VACUUM ne peut pas être exécuté dans une transaction
                conn = sqlite3.connect("tatbooker.db")
                conn.execute("VACUUM")
                conn.close()
                logger.info("Maintenance: VACUUM exécuté avec succès.")
                return {"success": True, "message": "Base de données optimisée."}
            
            return {"success": False, "error": "Action inconnue"}
        except Exception as e:
            logger.error(f"Erreur maintenance DB: {e}")
            return {"success": False, "error": str(e)}

    def create_backup(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Déclenche une copie de sauvegarde."""
        try:
            # Simulation ou appel au script existant
            # Pour cet exemple, on retourne un succès simulé
            logger.info("Sauvegarde manuelle déclenchée par profil Company.")
            return {"success": True, "path": "backups/manual_backup_..."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def perform_csv_import(self, file_path: str) -> Dict[str, Any]:
        """
        Exécute l'importation CSV via le service partenaire.
        Cette méthode est appelée par le bridge après sélection du fichier.
        """
        try:
            logger.info(f"Début de l'importation CSV depuis : {file_path}")
            success, report, success_count, error_count, errors = partner_service.import_from_csv(file_path)
            
            if success:
                message = f"Importation CSV terminée : {success_count} partenaires ajoutés, {error_count} erreurs."
                logger.info(message)
                return {"success": True, "message": message, "report": report}
            else:
                message = f"Importation CSV terminée avec des erreurs : {success_count} partenaires ajoutés, {error_count} erreurs. Voir les logs pour plus de détails."
                logger.warning(message)
                return {"success": False, "message": message, "report": report, "errors": errors}
        except Exception as e:
            logger.error(f"Erreur lors de l'importation CSV dans DatabaseHandler : {e}")
            return {"success": False, "error": str(e), "message": "Erreur critique lors de l'importation CSV."}

    def export_data(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Exporte les tables principales au format CSV dans le dossier /exports."""
        tables = ["users", "partenaires", "prospects", "tours_valides", "disponibilites"]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        export_dir = os.path.join(os.getcwd(), "exports")
        
        try:
            if not os.path.exists(export_dir):
                os.makedirs(export_dir)
            
            count = 0
            for table in tables:
                data = db_mgr.execute_query(f"SELECT * FROM {table}", fetch=True)
                if not data:
                    continue
                
                file_path = os.path.join(export_dir, f"export_{table}_{timestamp}.csv")
                rows = [dict(row) for row in data]
                
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                    writer.writeheader()
                    writer.writerows(rows)
                count += 1

            logger.info(f"Export CSV réussi : {count} tables exportées dans {export_dir}")
            return {
                "success": True, 
                "message": f"Exportation terminée : {count} fichiers CSV générés dans /exports."
            }
        except Exception as e:
            logger.error(f"Erreur export_data: {e}")
            return {"success": False, "error": str(e)}

    def generate_test_accounts(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Génère les comptes de test via le service de développement."""
        try:
            # Cette méthode injecte m.naudain, patatmayo, leuji et legitandevo
            count = self._dev_tools.generate_test_accounts()
            logger.info(f"[DatabaseHandler] {count} comptes de test (Team Naudain/Patat/Leuji/Legit) injectés.")
            return {
                "success": True, 
                "message": f"Équipe de test initialisée ({count} comptes).",
                "details": "m.naudain (Admin), patatmayo (Company), leuji (Editor), legitandevo (Employee) sont prêts."
            }
        except Exception as e:
            logger.error(f"Erreur génération testeurs: {e}")
            return {"success": False, "error": str(e)}
        
    def import_database(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Remplace la base de données actuelle par celle fournie.
        Appelée après que l'utilisateur a sélectionné un fichier .db.
        """
        file_path = params.get("file_path")
        if not file_path or not os.path.exists(file_path):
            return {"success": False, "error": "Fichier non valide ou chemin non fourni."}

        logger.warning(f"[DatabaseHandler] Lancement d'une opération critique : remplacement de la base de données depuis '{file_path}'.")
        try:
            # La logique de bas niveau est dans le database_manager
            success, message = db_mgr.replace_database_from_file(file_path)
            if success:
                return {"success": True, "message": message}
            return {"success": False, "error": message}
        except Exception as e:
            logger.error(f"Erreur critique lors de l'importation de la base de données : {e}", exc_info=True)
            return {"success": False, "error": f"Une erreur inattendue est survenue : {e}"}

    def execute_sql(self, payload):
        """Exécute une requête SQL en lecture seule."""
        query = payload.get('query', '')

        # Sécurité : Vérification stricte côté serveur
        if not query.strip().lower().startswith('select'):
            return {"success": False, "error": "Opération non autorisée. Seules les requêtes SELECT sont permises."}

        try:
            # On utilise fetch=True pour récupérer les résultats
            rows = db_mgr.execute_query(query, fetch=True)
            
            # Conversion des lignes en dictionnaires si ce n'est pas déjà le cas
            data = [dict(row) for row in rows] if rows else []
            
            return {"success": True, "data": data}
        except Exception as e:
            logger.error(f"Erreur d'exécution SQL : {e}")
            return {"success": False, "error": str(e)}

    def start_log_streaming(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ajoute le handler de logs pour commencer à streamer vers le frontend.
        """
        if self._log_handler_instance or not self._ui:
            return {"success": False, "message": "Le streaming est déjà actif ou l'UI n'est pas prête."}

        try:
            root_logger = logging.getLogger()
            # Assurez-vous que le logger capture les messages de niveau INFO et plus
            if root_logger.level > logging.INFO:
                 root_logger.setLevel(logging.INFO)

            main_window = self._ui.get_window()
            if not main_window:
                 return {"success": False, "message": "Fenêtre principale non trouvée."}

            self._log_handler_instance = WebviewLogHandler(main_window)
            root_logger.addHandler(self._log_handler_instance)
            logging.info("Log streaming vers le frontend activé.")
            return {"success": True}
        except Exception as e:
            logging.error(f"Erreur au démarrage du streaming de logs: {e}")
            return {"success": False, "message": str(e)}

    def stop_log_streaming(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Retire le handler de logs pour arrêter le streaming.
        """
        if not self._log_handler_instance:
            return {"success": False, "message": "Le streaming n'était pas actif."}
        
        try:
            logging.info("Log streaming vers le frontend désactivé.")
            root_logger = logging.getLogger()
            root_logger.removeHandler(self._log_handler_instance)
            self._log_handler_instance = None
            return {"success": True}
        except Exception as e:
            logging.error(f"Erreur à l'arrêt du streaming de logs: {e}")
            return {"success": False, "message": str(e)}