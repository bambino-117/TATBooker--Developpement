import logging
from typing import List, Dict, Any
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

class CalendarHandler:
    """
    Handler pour les fonctionnalités liées au calendrier des tours.
    """
    def __init__(self, service_locator):
        self._service_locator = service_locator
        logger.debug("[CalendarHandler] Instance créée.")

    def get_booked_tours(self) -> List[Dict[str, Any]]:
        """
        Récupère tous les tours réservés via le TourService.
        """
        tour_service = self._service_locator.get('tour_service')
        if not tour_service:
            logger.error("TourService non trouvé dans le ServiceLocator.")
            return []
        return tour_service.get_all_finalized_tours()

    def update_tour_status(self, tour_id: int, new_status: str) -> Dict[str, Any]:
        """
        Met à jour le statut d'un tour spécifique.
        """
        logger.info(f"Mise à jour du statut pour le tour ID {tour_id} vers '{new_status}'")
        allowed_statuses = ['Confirmé', 'Annulé', 'Provisoire']
        if new_status not in allowed_statuses:
            logger.warning(f"Tentative de mise à jour avec un statut non autorisé : {new_status}")
            return {"success": False, "message": "Statut non autorisé."}
        
        try:
            query = "UPDATE tours_valides SET status = ? WHERE id = ?"
            db_mgr.execute_query(query, (new_status, tour_id))
            return {"success": True, "message": "Statut mis à jour."}
        except Exception as e:
            logger.error(f"Échec de la mise à jour du statut pour le tour {tour_id}: {e}", exc_info=True)
            return {"success": False, "message": "Erreur de base de données."}