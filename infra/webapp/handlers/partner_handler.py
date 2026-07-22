import logging
import os
from typing import List, Dict, Any, Optional
import datas.partner_service as ps_mgr
from core.file_service import FileService

logger = logging.getLogger(__name__)

class PartnerHandler:
    """
    Handler spécialisé pour la gestion des partenaires (CRUD, Favoris, Contrats).
    Phase 5 de l'Objectif 64.
    """
    def __init__(self, session_manager, ui_delegate, availability_service, file_service: FileService):
        self.session = session_manager
        self.ui = ui_delegate
        self.availability_service = availability_service
        self._file_service = file_service
        print("[PartnerHandler] Initialisé.")
        logger.debug("[PartnerHandler] Instance créée.")

    def get_partner_types(self) -> List[str]:
        """Récupère la liste unique des types de partenaires."""
        print("[PartnerHandler] get_partner_types appelé.")
        logger.info("[PartnerHandler] Récupération des types de partenaires.")
        return ps_mgr.get_all_partner_types()

    def get_partners(self) -> List[Dict[str, Any]]:
        """Récupère la liste des partenaires et formate les drapeaux favoris."""
        print("[PartnerHandler] get_partners appelé.")
        logger.info("[PartnerHandler] Récupération de la liste des partenaires via ps_mgr.")
        raw_partners = ps_mgr.get_all_partners()
        partners = []
        for p in raw_partners:
            p_dict = dict(p)
            # Mappage pour le frontend (is_favorite -> isFavorite)
            p_dict['isFavorite'] = bool(p_dict.get('is_favorite', 0))
            partners.append(p_dict)
        return partners

    def save_partner(self, data: Dict[str, Any]) -> bool:
        """Sauvegarde ou met à jour un partenaire selon le rôle utilisateur."""
        p_name = data.get('nom', 'Inconnu')
        print(f"[PartnerHandler] save_partner appelé pour {p_name}.")
        logger.info(f"[PartnerHandler] Persistance du partenaire : {p_name}")
        try:
            result, action, msg = ps_mgr.process_save_by_role(
                data, 
                self.session.role, 
                data.get('editing_name')
            )
            if result is None:
                print(f"[PartnerHandler] ERREUR sauvegarde {p_name}: {msg}")
                logger.error(f"[PartnerHandler] Échec sauvegarde : {msg}")
                self.ui.show_toast(f"Erreur: {msg}", "error")
                return False
            
            print(f"[PartnerHandler] Sauvegarde réussie ({action}) pour {p_name}")
            self.ui.show_toast(f"Partenaire {p_name} {action} avec succès.", "success")
            return result
        except Exception as e:
            print(f"[PartnerHandler] EXCEPTION sauvegarde {p_name}: {e}")
            logger.error(f"[PartnerHandler] save_partner error: {e}")
            return False

    def toggle_favorite(self, partner_id: int, is_favorite: bool) -> bool:
        """Bascule l'état favori d'un partenaire."""
        print(f"[PartnerHandler] toggle_favorite: ID {partner_id} -> {is_favorite}")
        logger.info(f"[PartnerHandler] Mise à jour favori pour ID {partner_id}")
        try:
            result = ps_mgr.toggle_favorite_partner(partner_id, is_favorite)
            if result:
                print(f"[PartnerHandler] Favori mis à jour pour ID {partner_id}")
            return result
        except Exception as e:
            logger.error(f"[PartnerHandler] toggle_favorite error: {e}")
            return False

    def import_contract(self, partner_id: int) -> Dict[str, Any]:
        """Gère le dialogue d'importation de contrat."""
        print(f"[PartnerHandler] import_contract appelé pour ID {partner_id}")
        logger.info(f"[PartnerHandler] Ouverture dialogue de fichier pour contrat (ID {partner_id})")
        path = self.ui.ask_open_file(
            "Sélectionner le contrat scané", 
            [("Documents", "*.pdf;*.jpg;*.png;*.jpeg")]
        )
        if path:
            print(f"[PartnerHandler] Fichier sélectionné: {path}")
            # Note: La logique de copie physique vers /data/contracts/ sera implémentée en phase Obj 51
            return {"success": True, "path": path, "filename": os.path.basename(path)}
        
        print("[PartnerHandler] Import annulé ou aucun fichier sélectionné.")
        return {"success": False}

    def get_availabilities(self, partner_id: int, start_date: str, end_date: str) -> Dict[str, Any]:
        """Récupère les disponibilités via le service dédié."""
        print(f"[PartnerHandler] get_availabilities pour ID {partner_id}")
        logger.info(f"[PartnerHandler] Requête disponibilité : {partner_id} ({start_date} -> {end_date})")
        if self.availability_service:
            return self.availability_service.get_partner_availabilities(partner_id, start_date, end_date)
        return {"success": False, "message": "Service de disponibilité non configuré"}

    def import_image_file(self, partner_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Gère l'importation d'une image pour un partenaire.
        Appelé par ApiService.importImageFile depuis le frontend.
        """
        print(f"[PartnerHandler] Demande d'import d'image pour le partenaire ID: {partner_id}")
        
        result = self._file_service.select_and_copy_image(partner_id)

        if result:
            web_path, filename = result
            print(f"[PartnerHandler] Image importée avec succès. Chemin web: {web_path}")
            return {"success": True, "path": web_path, "filename": filename}
        else:
            print("[PartnerHandler] Importation d'image annulée ou échouée.")
            self.ui.show_toast("Importation d'image annulée.", "info")
            return {"success": False, "error": "Importation annulée ou erreur de copie."}