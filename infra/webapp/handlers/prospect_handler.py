import logging
from typing import Any, Dict, List
import threading
import datas.prospect_service as prospect_svc

logger = logging.getLogger(__name__)

class ProspectHandler:
    """
    Gère la logique métier liée aux prospects.
    """
    def __init__(self, service_locator: Any, ui_delegate: Any):
        self._services = service_locator
        self._ui = ui_delegate

    def get_prospects(self) -> List[Dict]:
        return prospect_svc.get_all_prospects()

    def update_status(self, prospect_id: int, status: str) -> Dict:
        success, msg = prospect_svc.update_prospect_status(prospect_id, status)
        return {"success": success, "message": msg}

    def convert_to_partner(self, prospect_id: int) -> Dict:
        success, msg = prospect_svc.convert_to_partner(prospect_id)
        return {"success": success, "message": msg}

    def add_prospect(self, data: Dict) -> Dict:
        success, msg = prospect_svc.add_prospect(
            nom=data.get('nom', ''),
            localite=data.get('localite', ''),
            p_type=data.get('type', 'Client'),
            contact=data.get('contact_nom', ''),
            email=data.get('email', ''),
            tel=data.get('telephone', ''),
            notes=data.get('notes', '')
        )
        return {"success": success, "message": msg}

    def handle_web_lead(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Traite un lead depuis le site vitrine tat.co.za."""
        nom = payload.get('nom')
        email = payload.get('email')
        localite = payload.get('localite')
        if not all([nom, email, localite]):
            return {"success": False, "error": "Champs nom, email et localite obligatoires."}

        notes = f"Source: tat.co.za\n\n{payload.get('message', '')}".strip()
        success, msg = prospect_svc.add_prospect(
            nom=nom, localite=localite, p_type='Partenaire',
            email=email, tel=payload.get('telephone', ''), notes=notes
        )
        if success:
            self._ui.show_toast(f"Nouveau Lead reçu de {email}", "info")
            try:
                notif = self._services.get('notification_service')
                subject = f"[TATBooker] Nouveau Lead : {nom}"
                body = f"Nom: {nom}\nEmail: {email}\nLocalité: {localite}\n\n{notes}"
                threading.Thread(target=notif.send_notification_email, args=(subject, body), daemon=True).start()
            except Exception as e:
                logger.error(f"[PROSPECT] Email notification failed: {e}")
        return {"success": success, "message": msg}

    def _classify_prospect_type(self, message: str) -> str:
        """
        Détermine si un prospect est un 'Client' ou un 'Partenaire'
        en se basant sur les mots-clés dans son message.
        La priorité est donnée aux mots-clés 'Partenaire'.
        """
        settings_service = self.service_locator.get('settings_service')

        # Récupération des mots-clés depuis les paramètres, avec des valeurs par défaut robustes.
        # Objectif 65 - Qualification éditable.
        default_partner_keys = "partenaire,partenariat,collaboration,collaborer,travailler avec,work with,referencer,listing,list my,prestataire,fournisseur,provider"
        default_client_keys = "reservation,booking,reserver,book,chambre,room,sejour,stay,vacances,holiday,prix,tarif,price,quote,devis,disponibilite,availability"

        partner_keys_str = settings_service.get_setting("Prospects", "partner_keywords", default_partner_keys)
        client_keys_str = settings_service.get_setting("Prospects", "client_keywords", default_client_keys)

        # Conversion de la chaîne de caractères en liste de mots-clés nettoyés
        partner_keywords = [key.strip() for key in partner_keys_str.split(',') if key.strip()]
        client_keywords = [key.strip() for key in client_keys_str.split(',') if key.strip()]

        if not message:
            return 'Partenaire' # Par défaut pour le formulaire "Devenir partenaire"

        msg_lower = message.lower()

        if any(keyword in msg_lower for keyword in partner_keywords):
            return 'Partenaire'
        if any(keyword in msg_lower for keyword in client_keywords):
            return 'Client'
        
        return 'Partenaire' # Fallback si aucun mot-clé n'est trouvé

    def handle_web_lead(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Traite un nouveau lead reçu depuis le site vitrine (tat.co.za).
        Valide, persiste et notifie l'utilisateur.
        Objectif 65.
        """
        logger.info(f"[PROSPECT HANDLER] Nouveau lead web reçu : {payload}")
        
        # 1. Validation des données (Sous-étape 65.3)
        nom = payload.get('nom')
        email = payload.get('email')
        localite = payload.get('localite')

        if not all([nom, email, localite]):
            msg = "Les champs nom, email et localite sont obligatoires."
            logger.warning(f"[PROSPECT HANDLER] Validation échouée : {msg}")
            return {"success": False, "error": msg}

        # 2. Enrichissement et classification (Sous-étape 65.3)
        notes = payload.get('message', '')
        notes_with_source = f"Source: tat.co.za\n\n{notes}".strip()
        prospect_type = self._classify_prospect_type(notes)
        tel = payload.get('telephone', '')

        # 3. Persistance via le service de données (Sous-étape 65.4)
        prospect_service = self.service_locator.get('prospect_service')
        new_prospect = prospect_service.add_prospect(
            nom=nom,
            email=email,
            tel=tel,
            localite=localite,
            notes=notes_with_source,
            p_type=prospect_type
        )

        # 4. Notification UI en temps réel (Sous-étape 65.5)
        self.ui_delegate.show_toast(f"Nouveau Lead: {prospect_type}", f"Reçu de {email}", "info")

        # 5. Notification par email (Objectif 65)
        try:
            notification_service = self.service_locator.get('notification_service')
            subject = f"[TATBooker] Nouveau Lead {prospect_type} : {nom}"
            body = (
                f"Un nouveau lead partenaire a été soumis depuis tat.co.za.\n\n"
                f"Nom: {nom}\n"
                f"Email: {email}\n"
                f"Téléphone: {tel}\n"
                f"Localité: {localite}\n\n"
                f"Message:\n{notes}"
            )
            threading.Thread(target=notification_service.send_notification_email, args=(subject, body), daemon=True).start()
        except Exception as e:
            logger.error(f"[PROSPECT HANDLER] Échec de l'envoi de l'email de notification : {e}", exc_info=True)
        
        return {"success": True, "prospect_id": new_prospect.get('id')}