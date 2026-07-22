import logging
from typing import Dict, Any, Tuple, Optional, List
from infra.webapp.controllers.base_controller import BaseController, require_permission
from core.détection_des_conflits import detecter_conflits

logger = logging.getLogger(__name__)

class TourController(BaseController):
    """
    Contrôleur spécialisé pour le workflow 'Make a Tour' et la facturation.
    Migré depuis AppController conformément à l'Objectif 68.
    """

    @require_permission("tour.view")
    def get_current_state(self) -> Dict[str, Any]:
        """Récupère l'état actuel du tour."""
        print("[DEBUG] TourController.get_current_state() appelé.")
        logger.info("Récupération de l'état du tour en cours via TourManager.")
        tour_mgr = self.get_service('tour')
        return tour_mgr.get_current_state() if tour_mgr else {}

    @require_permission("tour.manage")
    def process_selection(self, item_id: str) -> Dict[str, Any]:
        """Traite la sélection d'un élément dans le workflow."""
        print(f"[DEBUG] TourController.process_selection(id={item_id})")
        logger.info(f"Traitement de la sélection d'item : {item_id}")
        tour_mgr = self.get_service('tour')
        return tour_mgr.process_selection(item_id) if tour_mgr else {}

    @require_permission("tour.preview")
    def get_preview(self, tour_state: Dict[str, Any]) -> Dict[str, Any]:
        """Génère la prévisualisation financière du tour."""
        print("[DEBUG] TourController.get_preview() calculé.")
        logger.info("Génération de la prévisualisation financière (BillingService).")
        billing_svc = self.get_service('billing_service')
        return billing_svc.get_tour_preview(tour_state) if billing_svc else {}

    @require_permission("tour.finalize")
    def finalize_and_invoice(self, tour_state: Dict[str, Any], pdf_path: str) -> Tuple[bool, Optional[str]]:
        """Finalise le tour et génère la facture PDF."""
        print(f"[DEBUG] TourController.finalize_and_invoice() vers {pdf_path}")
        logger.info(f"Finalisation du tour et génération facture : {pdf_path}")
        billing_svc = self.get_service('billing_service')
        if not billing_svc:
            logger.error("Service de facturation manquant lors de la finalisation.")
            return False, "Service de facturation indisponible"

        success, result = billing_svc.finalize_tour_and_invoice(tour_state, pdf_path)
        if success:
            logger.info(f"Tour finalisé avec succès. Facture créée : {pdf_path}")
            self.record_activity("TOUR_FINALIZED", f"Tour facturé vers {pdf_path}", "BILLING")
        else:
            logger.error(f"Échec de la finalisation du tour : {result}")
        return success, result

    def check_conflicts(self, availabilities: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """Expose le moteur de détection de conflits."""
        logger.info(f"API Call: check_conflicts avec {len(availabilities)} éléments.")
        conflits_raw = detecter_conflits(availabilities)
        return [list(conflit) for conflit in conflits_raw]

    @require_permission("tour.negotiate")
    def request_negotiation(self, partner_id: int, current_price: float, mode: str, value: float) -> Dict[str, Any]:
        """Traite une demande de négociation tarifaire."""
        print(f"[DEBUG] TourController.request_negotiation() pour partenaire {partner_id}")
        logger.info(f"Requête de négociation : Partenaire={partner_id}, Prix={current_price}, Mode={mode}")
        from core.negotiation_service import NegotiationService
        user_id = self._ui.current_user_id if self._ui else 0
        proposal = NegotiationService.create_proposal(partner_id, user_id, current_price, mode, value)
        logger.info(f"Proposition de négociation générée avec le token : {proposal.get('token')}")
        self.record_activity("NEGOTIATION_INIT", f"Token {proposal.get('token')} généré", "BILLING")
        return proposal