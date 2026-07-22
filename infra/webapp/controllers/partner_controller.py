import logging
from typing import List, Dict, Any
from infra.webapp.controllers.base_controller import BaseController, require_permission
import infra.permission_service as permission_service

logger = logging.getLogger(__name__)

class PartnerController(BaseController):
    """
    Contrôleur spécialisé pour la gestion des partenaires et les actions groupées.
    Migré depuis AppController conformément à l'Objectif 68.
    """

    def get_all(self) -> List[Dict[str, Any]]:
        """Récupère tous les partenaires."""
        print("[DEBUG] PartnerController.get_all() appelé.")
        logger.info("Récupération de tous les partenaires via ps_mgr.")
        import datas.partner_service as ps_mgr
        return ps_mgr.get_all_partners()

    @require_permission(permission_service.DELETE_PARTNER)
    def bulk_delete(self, partner_names: List[str]) -> None:
        """Gère la suppression groupée."""
        print(f"[DEBUG] PartnerController.bulk_delete() pour {len(partner_names)} éléments.")
        logger.info(f"Début de la suppression groupée pour : {partner_names}")
        if not partner_names or not self._ui: 
            print("[WARN] Paramètres invalides pour bulk_delete.")
            return
        pa_svc = self.get_service('partner_action_service')
        if pa_svc:
            success = pa_svc.delete_partners(partner_names, self._ui.current_user_id)
            self._ui_orchestrator.handle_bulk_delete_ui_feedback(partner_names, success)
            if success:
                logger.info("Suppression groupée réussie.")
                self.record_activity("BULK_DELETE", f"{len(partner_names)} partenaires supprimés.", "DATA")
            else:
                print("[ERROR] Échec de la suppression groupée.")
                logger.error("Échec de la suppression groupée via PartnerActionService.")

    @require_permission(permission_service.DELETE_PARTNER)
    def undo_bulk_delete(self, partner_names: List[str]) -> None:
        """Annule une suppression groupée (Undo)."""
        print(f"[DEBUG] PartnerController.undo_bulk_delete() pour {len(partner_names)} éléments.")
        logger.info(f"Restauration des partenaires : {partner_names}")
        if not partner_names or not self._ui: return
        pa_svc = self.get_service('partner_action_service')
        if pa_svc:
            success = pa_svc.restore_partners(partner_names, self._ui.current_user_id)
            self._ui_orchestrator.undo_bulk_delete_ui_feedback(partner_names, success)
            if success:
                logger.info("Restauration réussie.")
                self.record_activity("UNDO_BULK_DELETE", f"{len(partner_names)} partenaires restaurés.", "DATA")
            else:
                logger.error("Échec de la restauration des partenaires.")

    def bulk_export(self, partner_names: List[str]) -> None:
        """Exporte une sélection de partenaires vers JSON."""
        print(f"[DEBUG] PartnerController.bulk_export() pour {len(partner_names)} éléments.")
        logger.info(f"Demande d'exportation groupée pour {len(partner_names)} partenaires.")
        if not partner_names or not self._ui: return
        path = self._ui_orchestrator._ask_save_as_file(
            "Exporter la sélection",
            "export_partenaires.json",
            [("JSON", "*.json")]
        )
        if path:
            print(f"[DEBUG] Chemin d'exportation choisi : {path}")
            pa_svc = self.get_service('partner_action_service')
            if pa_svc:
                success = pa_svc.export_partners_to_json(partner_names, path, self._ui.current_user_id)
                self._ui_orchestrator.handle_bulk_export_ui_feedback(partner_names, success)
                if success:
                    logger.info(f"Exportation réussie vers {path}")
                    self.record_activity("BULK_EXPORT", f"{len(partner_names)} partenaires exportés vers {path}", "DATA")
                else:
                    logger.error("Échec de l'exportation JSON.")

    @require_permission(permission_service.BULK_CHANGE_TYPE)
    def bulk_type_change(self, partner_names: List[str], new_type: str) -> None:
        """Gère le changement de type groupé."""
        print(f"[DEBUG] PartnerController.bulk_type_change() vers {new_type}.")
        logger.info(f"Changement de type groupé vers '{new_type}' pour : {partner_names}")
        if not partner_names or not self._ui: return
        pa_svc = self.get_service('partner_action_service')
        if pa_svc:
            success = pa_svc.bulk_update_partners_type(partner_names, new_type, self._ui.current_user_id)
            self._ui_orchestrator.handle_bulk_type_change_ui_feedback(partner_names, success)
            if success:
                logger.info(f"Mise à jour du type réussie ({new_type}).")
                self.record_activity("BULK_TYPE_CHANGE", f"{len(partner_names)} partenaires changés en {new_type}", "DATA")
            else:
                logger.error("Échec du changement de type groupé.")

    def multi_search(self, partner_name: str) -> None:
        """Ouvre une recherche combinée Google + Bing."""
        print(f"[DEBUG] PartnerController.multi_search() pour '{partner_name}'.")
        logger.info(f"Lancement de la recherche multi-moteur pour : {partner_name}")
        self._ui_orchestrator.handle_multi_search(partner_name)

    def map_selection(self, partner_name: str) -> None:
        """Affiche le partenaire sur la carte via UI Service."""
        print(f"[DEBUG] PartnerController.map_selection() pour '{partner_name}'.")
        logger.info(f"Action Map Selection demandée pour : {partner_name}")
        ui_svc = self.get_service('ui_service')
        if ui_svc: ui_svc.handle_map_selection(self._ui, partner_name)

    def map_import(self, partner_name: str) -> None:
        """Importe les coordonnées géographiques depuis la carte."""
        print(f"[DEBUG] PartnerController.map_import() pour '{partner_name}'.")
        logger.info(f"Action Map Import demandée pour : {partner_name}")
        ui_svc = self.get_service('ui_service')
        if ui_svc: ui_svc.handle_map_import(self._ui, partner_name)