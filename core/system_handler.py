import logging
import os
import base64
from typing import Any, Dict, List, Optional

import markdown2
from weasyprint import HTML

logger = logging.getLogger(__name__)

class SystemHandler:
    """
    Gère les actions système générales comme l'ouverture de fichiers
    ou la manipulation de documents.
    """

    def __init__(self, service_locator: Any, **kwargs):
        self.service_locator = service_locator
        self.root_dir = self.service_locator.get('system_service').get_root_dir()
        # Le dossier des templates utilisateur est maintenant le seul géré par ce handler
        self.user_templates_dir = os.path.join(self.root_dir, 'data', 'templates')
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
        guide_path = os.path.join(self.root_dir, 'docs', 'GUIDE_UTILISATEUR.md')
        logger.info(f"Début de la conversion du guide en PDF : {guide_path}")
        try:
            with open(guide_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # Convertir Markdown en HTML
            html_content = markdown2.markdown(md_content, extras=["tables", "fenced-code-blocks"])
            
            # Convertir HTML en PDF en mémoire
            pdf_bytes = HTML(string=html_content).write_pdf()
            return {"success": True, "content": pdf_bytes}
        except Exception as e:
            logger.error(f"Erreur lors de la conversion du guide en PDF : {e}", exc_info=True)
            return {"success": False, "message": str(e)}

    def get_template_content(self, payload: Dict[str, str]) -> Dict[str, Any]:
        """Lit et retourne le contenu d'un template utilisateur."""
        filename = payload.get('filename', '')
        if not filename:
            return {"success": False, "message": "Nom de fichier manquant."}

        safe_path = self._get_safe_template_path(filename)
        if not safe_path:
            return {"success": False, "message": "Chemin de fichier invalide."}

        try:
            with open(safe_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return {"success": True, "content": content}
        except FileNotFoundError:
            return {"success": False, "message": "Template non trouvé."}
        except Exception as e:
            logger.error(f"Erreur de lecture du template '{filename}': {e}", exc_info=True)
            return {"success": False, "message": str(e)}

    def get_user_templates(self) -> List[Dict[str, str]]:
        """Liste les templates personnalisés par l'utilisateur."""
        os.makedirs(self.user_templates_dir, exist_ok=True)
        templates = []
        try:
            for root, _, files in os.walk(self.user_templates_dir):
                for filename in files:
                    if filename.endswith(('.html', '.css')):
                        relative_path = os.path.relpath(os.path.join(root, filename), self.user_templates_dir)
                        templates.append({
                            "name": relative_path.replace("\\", "/"),
                            "type": "HTML" if filename.endswith('.html') else "CSS"
                        })
            return templates
        except Exception as e:
            logger.error(f"Erreur lors du listage des templates utilisateur : {e}", exc_info=True)
            return []

    def upload_template(self, payload: Dict[str, str]) -> Dict[str, Any]:
        """Sauvegarde un fichier de template envoyé depuis le frontend."""
        filename = payload.get('filename', '')
        content_b64 = payload.get('content', '')

        if not filename or not content_b64:
            return {"success": False, "message": "Nom de fichier ou contenu manquant."}

        safe_path = self._get_safe_template_path(filename)
        if not safe_path:
            return {"success": False, "message": "Chemin de fichier invalide."}

        try:
            content = base64.b64decode(content_b64)
            os.makedirs(os.path.dirname(safe_path), exist_ok=True)
            with open(safe_path, 'wb') as f:
                f.write(content)
            logger.info(f"Template '{filename}' importé avec succès.")
            return {"success": True}
        except Exception as e:
            logger.error(f"Erreur lors de l'upload du template '{filename}': {e}", exc_info=True)
            return {"success": False, "message": str(e)}

    def save_template_content(self, payload: Dict[str, str]) -> Dict[str, Any]:
        """Sauvegarde le contenu d'un template édité."""
        filename = payload.get('filename', '')
        content = payload.get('content', '')

        if not filename:
            return {"success": False, "message": "Nom de fichier manquant."}

        safe_path = self._get_safe_template_path(filename)
        if not safe_path:
            return {"success": False, "message": "Chemin de fichier invalide."}

        try:
            os.makedirs(os.path.dirname(safe_path), exist_ok=True)
            with open(safe_path, 'w', encoding='utf-8') as f:
                f.write(content)
            logger.info(f"Template '{filename}' sauvegardé avec succès.")
            return {"success": True}
        except Exception as e:
            logger.error(f"Erreur de sauvegarde du template '{filename}': {e}", exc_info=True)
            return {"success": False, "message": str(e)}

    def delete_template(self, payload: Dict[str, str]) -> Dict[str, Any]:
        """Supprime un template personnalisé."""
        filename = payload.get('filename', '')
        if not filename:
            return {"success": False, "message": "Nom de fichier manquant."}

        safe_path = self._get_safe_template_path(filename)
        if not safe_path:
            return {"success": False, "message": "Chemin de fichier invalide."}

        try:
            os.remove(safe_path)
            logger.info(f"Template '{filename}' supprimé avec succès.")
            return {"success": True}
        except FileNotFoundError:
            return {"success": False, "message": "Fichier non trouvé."}
        except Exception as e:
            logger.error(f"Erreur lors de la suppression du template '{filename}': {e}", exc_info=True)
            return {"success": False, "message": str(e)}

    def _get_safe_template_path(self, filename: str) -> Optional[str]:
        """Valide et retourne un chemin de fichier sécurisé dans le dossier des templates utilisateur."""
        if ".." in filename or filename.startswith('/'):
            return None
        
        safe_path = os.path.abspath(os.path.join(self.user_templates_dir, filename))
        if not safe_path.startswith(os.path.abspath(self.user_templates_dir)):
            return None
        return safe_path