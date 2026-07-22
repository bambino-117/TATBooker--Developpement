import logging
from typing import Any
import datas.partner_service as ps_mgr
import datas.prospect_service as prospect_mgr

logger = logging.getLogger(__name__)

class UIService:
    """
    Service gérant les orchestrations complexes de l'interface utilisateur.
    Centralise les transitions d'onglets et les interactions inter-modules (Carte, CRM, Tour).
    """
    def __init__(self, service_locator: Any) -> None:
        self.service_locator = service_locator
        print("[DEBUG] ui_service: Initialisation du UIService.")

    def handle_map_selection(self, ui: Any, partner_name: str) -> None:
        """Gère la sélection d'un partenaire sur la carte et bascule vers le Tour."""
        if not ui: return
        
        print(f"[DEBUG] ui_service: Sélection sur la carte -> {partner_name}.")
        partner_data = ps_mgr.get_partner_details(partner_name)
        if partner_data:
            logger.info(f"UIService: Sélection carte -> Tour pour {partner_name}")
            self.service_locator.get('tour').stage_partner_from_map(partner_data)
            ui.run_on_main_thread(ui.switch_to_tab, 'TourTab')
            ui.run_on_main_thread(ui.show_feedback, "Carte -> Tour", f"'{partner_name}' pré-sélectionné.", "INFO")
        else:
            print(f"[DEBUG] ui_service: Le partenaire '{partner_name}' n'est pas au catalogue.")
            ui.run_on_main_thread(ui.show_feedback, "Erreur", f"Le partenaire '{partner_name}' n'est pas en catalogue.", "WARNING")

    def handle_map_import(self, ui: Any, partner_name: str) -> None:
        """Importe un point de carte vers le pipeline CRM."""
        if not ui: return
        print(f"[DEBUG] ui_service: Importation depuis la carte vers CRM -> {partner_name}.")
        try:
            # Correction Obj 55 : Alignement avec la signature réelle de prospect_service.add_prospect
            prospect_mgr.add_prospect(
                nom=partner_name,
                localite="Inconnue (Carte)",
                p_type="Hébergement", # Valeur par défaut pour l'import
                contact="Découverte spatiale",
                notes="Importé depuis l'onglet Carte."
            )
            print(f"[DEBUG] ui_service: '{partner_name}' ajouté au pipeline CRM.")
            ui.run_on_main_thread(ui.show_feedback, "Discovery", f"'{partner_name}' ajouté au pipeline CRM.", "SUCCESS")
            # Rafraîchissement via le SyncService
            self.service_locator.get('sync_service').refresh_app_data(ui)
        except Exception as e:
            logger.error(f"UIService: Erreur import discovery : {e}")
            print(f"[ERROR] ui_service: Échec de l'import discovery : {e}.")
            ui.run_on_main_thread(ui.show_feedback, "Erreur Discovery", str(e), "ERROR")

    def navigate_to_tab(self, ui: Any, tab_name: str) -> None:
        """Bascule l'interface vers un onglet spécifique de manière thread-safe."""
        if ui:
            print(f"[DEBUG] ui_service: Navigation thread-safe vers '{tab_name}'.")
            ui.run_on_main_thread(ui.switch_to_tab, tab_name)