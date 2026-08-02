import logging
from typing import Dict, Any, Tuple, Optional

import datas.database_manager as db_mgr
import infra.activity_service as activity_mgr

logger = logging.getLogger(__name__)

class TourService:
    """
    Service métier pour la gestion des tours (création, sauvegarde, etc.).
    """
    def __init__(self):
        logger.info("TourService initialisé.")

    def save_finalized_tour(self, tour_data: Dict[str, Any]) -> Tuple[bool, Optional[int]]:
        """
        Sauvegarde un tour finalisé dans la table tours_valides.
        Le 'total_price' doit être le prix final calculé par pricing_service.
        Retourne un tuple (succès, ID du tour).
        """
        try:
            user_id = tour_data.get('user_id', 0)
            # Le prix total est maintenant fourni directement, après calcul par le service de pricing.
            total_price = tour_data.get('total_price', 0.0)
            logger.info(f"Sauvegarde du tour finalisé pour l'utilisateur ID {user_id} avec un prix de {total_price}...")

            query = """
                INSERT INTO tours_valides (
                    locality, housing_name, housing_start, housing_end, activity_name, activity_date, 
                    user_id, client_name, final_html_content, status, total_price
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            params = (
                tour_data.get('locality'), tour_data.get('housing', {}).get('nom'),
                tour_data.get('start_date'), tour_data.get('end_date'),
                tour_data.get('activity', {}).get('nom'), tour_data.get('activity_date'),
                user_id, tour_data.get('client_name'), tour_data.get('html_content'),
                tour_data.get('status', 'Confirmé'), total_price
            )
            
            db_mgr.execute_query(query, params)
            last_id = db_mgr.execute_query("SELECT last_insert_rowid()", fetch=True)[0][0]
            return True, last_id
        except Exception as e:
            logger.error(f"Échec de la sauvegarde du tour finalisé : {e}", exc_info=True)
            return False, None

    def get_all_finalized_tours(self) -> List[Dict[str, Any]]:
        """
        Récupère tous les tours finalisés de la base de données.
        """
        try:
            logger.info("Récupération de tous les tours finalisés...")
            query = """
                SELECT id, locality, housing_name, housing_start, housing_end, activity_name, activity_date, 
                       client_name, created_at, status, total_price
                FROM tours_valides
                ORDER BY housing_start DESC
            """
            # Utilisation de dict_factory pour obtenir des dictionnaires
            tours = db_mgr.execute_query(query, fetch='all', dict_factory=True)
            logger.info(f"{len(tours)} tours récupérés.")
            return tours
        except Exception as e:
            logger.error(f"Échec de la récupération des tours finalisés : {e}", exc_info=True)
            return []