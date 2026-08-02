import logging
from typing import Dict, Any, Tuple, Optional, List

import datas.database_manager as db_mgr
import infra.activity_service as activity_mgr

logger = logging.getLogger(__name__)

class TourManager:
    """Compatibilité pour l’ancienne API de gestion des tours.

    Certains points d’entrée de l’application attendent encore une instance
    `TourManager` exposée depuis ce module. Pour éviter un crash au démarrage,
    on fournit une façade minimale qui délègue vers le service métier.
    """

    def __init__(self):
        self._tour_service = TourService()
        self._state = {
            "step": 0,
            "locality": "",
            "housing": None,
            "activity": None,
            "startDate": "",
            "endDate": "",
            "activityDate": "",
            "selected_item_id": None,
            "partner": None,
        }

    def get_current_state(self) -> Dict[str, Any]:
        return dict(self._state)

    def process_selection(self, item_id: str) -> Dict[str, Any]:
        self._state["selected_item_id"] = item_id
        self._state["step"] = max(self._state.get("step", 0), 1)
        return {"status": "success", "item_id": item_id, "state": self.get_current_state()}

    def stage_partner_from_map(self, partner_data: Dict[str, Any]) -> Dict[str, Any]:
        self._state["partner"] = partner_data or {}
        self._state["step"] = 1
        return self.get_current_state()

    def save_finalized_tour(self, tour_data: Dict[str, Any]):
        return self._tour_service.save_finalized_tour(tour_data)

    def get_all_finalized_tours(self) -> List[Dict[str, Any]]:
        return self._tour_service.get_all_finalized_tours()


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