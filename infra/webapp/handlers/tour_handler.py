import logging
from typing import List, Dict, Any, Optional, Tuple

import core.pricing_service as pricing_service
logger = logging.getLogger(__name__)

class TourHandler:
    """
    Handler spécialisé pour la gestion du Tour Builder (Planning, Devis, Facturation).
    Phase 7 de l'Objectif 64.
    """
    def __init__(self, session_manager, ui_delegate, availability_service, controller=None):
        self._session = session_manager
        self._ui = ui_delegate
        self._availability_service = availability_service
        self._controller = controller
        print("[TourHandler] Initialisé.")
        logger.debug("[TourHandler] Instance créée.")

    def check_conflicts(self, events: List[Dict[str, Any]]) -> List[Any]:
        """Vérifie les conflits de planning via le service de disponibilité."""
        print(f"[TourHandler] check_conflicts appelé pour {len(events)} événements.")
        logger.info(f"[TourHandler] Vérification de conflits pour {len(events)} segments.")
        if self._availability_service:
            return self._availability_service.check_conflicts(events)
        return []

    def get_preview(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Génère un aperçu PDF du tour (Base64)."""
        client_name = data.get('client_name', 'Inconnu')
        print(f"[TourHandler] get_preview appelé pour {client_name}.")
        logger.info(f"[TourHandler] Génération aperçu devis pour {client_name}.")
        
        if self._controller:
            # Délégation au BillingService via AppController
            return self._controller.get_tour_preview(data)
        
        logger.warning("[TourHandler] Contrôleur absent pour get_preview.")
        return {"success": False, "message": "Contrôleur non initialisé"}

    def get_quote_preview(self, tour_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Appelée depuis JS pour prévisualiser les calculs d'un devis.
        Ne génère pas de document, retourne juste les chiffres.
        """
        try:
            # Validation simple des données d'entrée
            if not isinstance(tour_data, dict) or int(tour_data.get('pax', 0)) <= 0:
                return {'success': False, 'error': 'Données du tour invalides ou nombre de participants manquant.'}

            logger.info(f"[TourHandler] Calcul de la prévisualisation du devis pour {tour_data.get('pax')} personnes.")
            print(f"[TourHandler] get_quote_preview appelé avec: {tour_data}")

            # Appel de la logique de calcul pure dans le core
            calculation_details = pricing_service.calculate_quote_details(tour_data)

            return {'success': True, 'data': calculation_details}

        except Exception as e:
            logger.error(f"Erreur durant le calcul de la prévisualisation : {e}", exc_info=True)
            return {'success': False, 'error': f'Une erreur interne est survenue lors du calcul : {e}'}

    def finalize(self, data: Dict[str, Any], file_path: str) -> Tuple[bool, str]:
        """Finalise le tour et génère la facture finale."""
        print(f"[TourHandler] finalize appelé. Cible : {file_path}")
        logger.info(f"[TourHandler] Finalisation du tour et sauvegarde facture : {file_path}")
        
        # Le contenu HTML modifié est dans le dictionnaire 'data'
        html_content = data.get('html_content')

        if self._controller:
            # Délégation au BillingService via AppController
            success, msg = self._controller.finalize_tour_and_invoice(data, file_path, html_content=html_content)
            if success: # La notification est maintenant gérée par le TourManager.js
                print(f"[TourHandler] Tour finalisé avec succès.")
            else:
                print(f"[TourHandler] ÉCHEC finalisation : {msg}")
            return success, msg
            
        return False, "Contrôleur non disponible."

    def get_state(self) -> Dict[str, Any]:
        """Récupère l'état actuel de la session de création de tour (Stub)."""
        print("[TourHandler] get_state appelé.")
        logger.debug("[TourHandler] get_state stub appelé.")
        # Cette méthode sera enrichie dans l'Objectif 66 (Multi-session)
        return {
            "step": 0, 
            "locality": "", 
            "housing": None, 
            "activity": None, 
            "startDate": "", 
            "endDate": "", 
            "activityDate": ""
        }

    def update_selection(self, item_id: str) -> Dict[str, Any]:
        """Enregistre une sélection et progresse dans le workflow (Stub)."""
        print(f"[TourHandler] update_selection: {item_id}")
        logger.info(f"[TourHandler] Mise à jour sélection tour : {item_id}")
        # Logique à migrer depuis TourManager ultérieurement
        return {"status": "success", "message": f"Item {item_id} sélectionné."}

    def request_negotiation(self, partner_id: int, current_price: float, discount_percent: float) -> Dict[str, Any]:
        """Initie une demande de négociation de prix (Point 34)."""
        print(f"[TourHandler] request_negotiation pour ID {partner_id}: -{discount_percent}%")
        
        if self._session.role not in ['Admin', 'Company', 'Employee']:
            print("[TourHandler] ACCÈS REFUSÉ pour négociation.")
            return {"status": "error", "message": "Permissions insuffisantes."}
            
        # Logique de calcul (reprise de l'ancien bridge)
        new_total = current_price * (1 - (discount_percent / 100))
        logger.info(f"[TourHandler] Nouveau total calculé : {new_total} ZAR")
        
        return {"status": "success", "new_total": new_total, "token": "NEG-PENDING"}