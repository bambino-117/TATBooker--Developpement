# DEPRECATED - TATBooker V2.90+ (Lean Architecture)
# Ce composant Tkinter est obsolète et ne doit plus être utilisé.
# L'édition du profil entreprise est désormais gérée par l'interface Web (FormTab/SettingsTab).

import logging
logger = logging.getLogger(__name__)

class CompanyProfileModal:
    """
    Stub de compatibilité pour éviter les plantages d'import.
    Lève une erreur si une tentative d'instanciation est faite.
    """
    def __init__(self, app):
        logger.critical("🛑 Tentative d'ouverture d'une modale Tkinter (CompanyProfileModal) obsolète.")
        msg = "Composant Tkinter détecté ! Utilisez l'interface Web pour modifier le profil."
        if app and hasattr(app, 'show_feedback'):
            app.show_feedback("Erreur Système", msg, "ERROR")
        raise RuntimeError(msg)

    def destroy(self):
        pass

    def _save(self):
        pass
