import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

from flask import Flask, render_template

import datas.settings_service as settings_mgr

logger = logging.getLogger(__name__)

_DEFAULT_TEMPLATES_PATH = Path(__file__).resolve().parent.parent / "assets" / "templates"

class BillingService:
    """
    Gère la création de documents financiers (devis, factures) à partir de templates HTML.
    WeasyPrint est importé de façon paresseuse pour ne pas bloquer le démarrage si les
    bibliothèques système GTK/Pango sont absentes.
    """
    def __init__(self, service_locator_or_path: Any = None):
        # Accepte soit un ServiceLocator, soit un Path, soit rien
        if isinstance(service_locator_or_path, Path):
            self.templates_path = service_locator_or_path
        else:
            self.templates_path = _DEFAULT_TEMPLATES_PATH

        self._weasyprint_available: Optional[bool] = None
        self._template_dir = self.templates_path

        if not self._template_dir.is_dir():
            logger.warning(f"BillingService: dossier templates '{self._template_dir}' introuvable.")

        logger.info(f"BillingService initialisé (templates: '{self._template_dir}')")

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

    def create_quote_pdf(self, quote_data: Dict[str, Any], output_path: str) -> bool:
        """
        Génère un devis PDF à partir des données fournies et d'un template HTML.

        Args:
            quote_data: Un dictionnaire contenant toutes les informations du devis.
            output_path: Le chemin où sauvegarder le fichier PDF généré.

        Returns:
            True si la génération a réussi, False sinon.
        """
        if not self._check_weasyprint():
            logger.error("Génération PDF impossible : WeasyPrint non disponible.")
            return False
        if not self._template_dir.is_dir():
            logger.error("Génération PDF impossible : dossier templates introuvable.")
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

            app = Flask(__name__, template_folder=str(self._template_dir))
            with app.test_request_context():
                html_content = render_template('billing/quote_template.html', **context)
            font_config = FontConfiguration()
            html_doc = HTML(string=html_content, base_url=str(self._template_dir))
            
            # Utilisation du style maître commun 'templatedoc.css' comme demandé
            css = CSS(string='@import url("common/templatedoc.css");', font_config=font_config)
            html_doc.write_pdf(output_path, stylesheets=[css], font_config=font_config)

            logger.info("Devis PDF généré avec succès.")
            return True
        except Exception as e:
            logger.error(f"Échec de la génération du devis PDF : {e}", exc_info=True)
            return False