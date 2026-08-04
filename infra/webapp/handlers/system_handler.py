import logging
import os
from typing import Any, Dict, Optional
import tempfile
import threading

from core.update_service import UpdateService
logger = logging.getLogger(__name__)

class SystemHandler:
    """
    Gère les actions système générales comme l'ouverture de fichiers
    ou la manipulation de documents.
    """

    def __init__(self, service_locator: Any, **kwargs):
        self.service_locator = service_locator
        self.root_dir = self.service_locator.get('system_service').get_root_dir()
        self.manifest_url = "https://raw.githubusercontent.com/bambino-117/TATBooker---Developpement/main/manifest.json"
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

    def check_for_updates(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Vérifie la disponibilité d'une nouvelle version de l'application.
        """
        logger.info("Vérification des mises à jour demandée par l'utilisateur.")
        try:
            local_version_file = os.path.join(self.root_dir, 'historique.md')
            update_service = UpdateService(local_version_file, self.manifest_url)
            result = update_service.check_for_updates()
            return {"success": True, **result}
        except Exception as e:
            logger.error(f"Erreur inattendue lors de la vérification des mises à jour : {e}", exc_info=True)
            return {"success": False, "error": "Erreur interne du service de mise à jour."}

    def start_update(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Lance le processus de mise à jour en téléchargeant le package
        et en exécutant le bootstrapper.
        """
        url = params.get('url')
        if not url:
            return {"success": False, "error": "URL de mise à jour manquante."}

        logger.info(f"Lancement du processus de mise à jour depuis l'URL : {url}")

        def update_thread():
            try:
                temp_dir = tempfile.mkdtemp(prefix="tatbooker-update-")
                logger.info(f"Dossier temporaire pour la mise à jour créé : {temp_dir}")

                local_version_file = os.path.join(self.root_dir, 'historique.md')
                update_service = UpdateService(local_version_file, self.manifest_url)
                
                downloaded_path = update_service.download_update(url, temp_dir)

                if not downloaded_path:
                    logger.error("Échec du téléchargement de la mise à jour.")
                    return

                success = update_service.launch_bootstrapper(downloaded_path)

                if success:
                    logger.info("Bootstrapper lancé. Fermeture de l'application principale dans 3 secondes...")
                    threading.Timer(3.0, self.service_locator.get('api_bridge').exit_app).start()
                else:
                    logger.error("Échec du lancement du bootstrapper.")

            except Exception as e:
                logger.error(f"Erreur dans le thread de mise à jour : {e}", exc_info=True)

        threading.Thread(target=update_thread, daemon=True).start()

        return {"success": True, "message": "Le téléchargement de la mise à jour a commencé."}