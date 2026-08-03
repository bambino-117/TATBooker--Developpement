import logging
import os
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class SystemHandler:
    """
    Gère les actions système générales comme l'ouverture de fichiers
    ou la manipulation de documents.
    """

    def __init__(self, service_locator: Any, **kwargs):
        self.service_locator = service_locator
        self.root_dir = self.service_locator.get('system_service').get_root_dir()
        logger.debug("[SystemHandler] Instance créée.")

    def open_user_guide(self) -> Dict[str, Any]:
        """
        Ouvre le fichier GUIDE_UTILISATEUR.md avec l'application par défaut du système.
        """
        guide_path = os.path.join(self.root_dir, 'docs', 'GUIDE_UTILISATEUR.md')
        logger.info(f"Tentative d'ouverture du guide utilisateur : {guide_path}")
        try:
            if os.path.exists(guide_path):
                os.startfile(guide_path)
                return {"success": True, "message": "Le guide utilisateur a été ouvert."}
            else:
                logger.error(f"Le fichier du guide utilisateur est introuvable : {guide_path}")
                return {"success": False, "message": "Fichier du guide introuvable."}
        except Exception as e:
            logger.error(f"Erreur lors de l'ouverture du guide : {e}", exc_info=True)
            return {"success": False, "message": str(e)}

    def export_user_guide_pdf(self) -> Dict[str, Any]:
        """
        Convertit le GUIDE_UTILISATEUR.md en PDF et retourne le contenu binaire.
        """
        try:
            import markdown2
            from weasyprint import HTML
        except ImportError as e:
            logger.critical(f"Dépendance manquante pour l'export PDF : {e}. Veuillez installer 'markdown2' et 'weasyprint'.")
            return {"success": False, "message": f"Dépendance manquante pour l'export PDF: {e.name}."}

        guide_path = os.path.join(self.root_dir, 'docs', 'GUIDE_UTILISATEUR.md')
        logger.info(f"Début de la conversion du guide en PDF : {guide_path}")
        try:
            with open(guide_path, 'r', encoding='utf-8-sig') as f: # Utiliser utf-8-sig pour gérer le BOM
                md_content = f.read()
            
            # Convertir Markdown en HTML
            html_content = markdown2.markdown(md_content, extras=["tables", "fenced-code-blocks"])
            
            # Convertir HTML en PDF en mémoire
            pdf_bytes = HTML(string=html_content).write_pdf()
            return {"success": True, "content": pdf_bytes}
        except Exception as e:
            logger.error(f"Erreur lors de la conversion du guide en PDF : {e}", exc_info=True)
            return {"success": False, "message": str(e)}