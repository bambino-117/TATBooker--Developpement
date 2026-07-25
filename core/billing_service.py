import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

from flask import Flask, render_template
from jinja2 import Environment, FileSystemLoader, ChoiceLoader

import datas.settings_service as settings_mgr

logger = logging.getLogger(__name__)

SYSTEM_TEMPLATES_PATH = Path(__file__).resolve().parent.parent / "assets" / "templates"
USER_TEMPLATES_PATH = Path(__file__).resolve().parent.parent / "data" / "templates"

class BillingService:
    """
    Gère la création de documents financiers (devis, factures) à partir de templates HTML.
    Utilise un système de templates à deux niveaux : système et utilisateur.
    """
    def __init__(self, service_locator_or_path: Any = None):
        self._weasyprint_available: Optional[bool] = None
        
        # S'assurer que les dossiers de templates existent
        SYSTEM_TEMPLATES_PATH.mkdir(parents=True, exist_ok=True)
        USER_TEMPLATES_PATH.mkdir(parents=True, exist_ok=True)

        # Configuration du chargeur Jinja2 pour la hiérarchie de templates
        self.jinja_env = Environment(
            loader=ChoiceLoader([
                FileSystemLoader(str(USER_TEMPLATES_PATH)),
                FileSystemLoader(str(SYSTEM_TEMPLATES_PATH))
            ]),
            autoescape=True
        )
        logger.info(f"BillingService initialisé avec les chemins de templates : {[str(p) for p in self.jinja_env.loader.loaders]}")

    def _check_weasyprint(self) -> bool:
        """Vérifie la disponibilité de WeasyPrint une seule fois."""
        if self._weasyprint_available is None:
            try:
                from weasyprint import HTML, CSS  # noqa: F401
                from weasyprint.fonts import FontConfiguration  # noqa: F401
                self._weasyprint_available = True
            except (ImportError, OSError) as e:
                logger.warning(f"WeasyPrint non disponible (génération PDF désactivée) : {e}")
                self._weasyprint_available = False
        return self._weasyprint_available

    def create_quote_pdf(self, quote_data: Dict[str, Any], output_path: str, template_name: str = "billing/quote_template.html") -> bool:
        """
        Génère un devis PDF à partir des données fournies et d'un template HTML.

        Args:
            quote_data: Un dictionnaire contenant toutes les informations du devis.
            output_path: Le chemin où sauvegarder le fichier PDF généré.
            template_name: Le nom du template à utiliser (cherché d'abord dans user, puis system).

        Returns:
            True si la génération a réussi, False sinon.
        """
        if not self._check_weasyprint():
            logger.error("Génération PDF impossible : WeasyPrint non disponible.")
            return False

        try:
            from weasyprint import HTML, CSS
            from weasyprint.fonts import FontConfiguration

            logger.info(f"Génération du devis PDF vers '{output_path}'...")

            company_profile = settings_mgr.get_all_by_category("Company_Profile")
            context = {
                'quote': quote_data,
                'company': company_profile,
                'generation_date': datetime.now().strftime('%d/%m/%Y'),
                'logo_path': f"file:///{Path(company_profile.get('company_logo', '')).resolve()}"
            }

            # Utilisation de l'environnement Jinja2 configuré
            template = self.jinja_env.get_template(template_name)
            html_content = template.render(**context)

            font_config = FontConfiguration()
            # La base_url doit permettre de trouver les assets (CSS, images) dans les deux dossiers
            base_urls = [USER_TEMPLATES_PATH.as_uri(), SYSTEM_TEMPLATES_PATH.as_uri()]
            html_doc = HTML(string=html_content, base_url=base_urls[0])
            
            # Le CSS est chargé via le template HTML. Si un 'templatedoc.css' existe
            # dans le dossier utilisateur, il surchargera celui du système.
            css = CSS(string='@import url("common/templatedoc.css");', font_config=font_config)
            html_doc.write_pdf(output_path, stylesheets=[css], font_config=font_config)

            logger.info("Devis PDF généré avec succès.")
            return True
        except Exception as e:
            logger.error(f"Échec de la génération du devis PDF : {e}", exc_info=True)
            return False