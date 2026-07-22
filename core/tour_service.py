import logging
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
import datas.settings_service as settings_mgr
import datas.partner_service as ps_mgr
import datas.database_manager as db_mgr
from core.billing_service import BillingService
from core.invoice_service import InvoiceService
from core.availability_request_service import AvailabilityRequestService

logger = logging.getLogger(__name__)

class TourManager:
    """
    Service de gestion de l'état de l'assistant 'Make a Tour'.
    Centralise la navigation entre les étapes et la validation métier des choix.
    """
    def __init__(self) -> None:
        self.clear_session()
        self.staged_partner: Optional[Dict[str, Any]] = None

    def clear_session(self) -> None:
        """Réinitialise le parcours à zéro."""
        self.current_step = 0  # 0: Locality, 1: Housing, 2: Activity, 3: Recap/Finish
        self.locality = None
        self.selected_housing = None  # Dict ou tuple contenant les infos du partenaire
        self.selected_activity = None # Dict ou tuple contenant les infos du partenaire
        self.housing_dates = (None, None) # (Start, End)
        self.activity_date = None
        self.is_booked = False  # Statut : Réservé (Acompte payé)
        self.is_done = False    # Statut : Terminé (Solde payé / Client sur place)
        self.negotiated_discount = 0.0 # Obj 34: % de réduction
        self.negotiation_pending = False
        self.negotiation_token: Optional[str] = None
        self.negotiation_created_at: Optional[float] = None
        self.negotiation_status: Optional[str] = None
        self.last_saved_tour_id: Optional[int] = None
        self.staged_partner = None
        print("[TOUR] Session réinitialisée. Prêt pour un nouveau dossier.")
        logger.info("TourManager : Session réinitialisée.")

    def stage_partner_from_map(self, partner_data: Dict[str, Any]) -> None:
        """
        Met en tampon un partenaire sélectionné depuis la carte,
        en attendant la sélection des dates.
        """
        self.staged_partner = partner_data
        p_name = partner_data.get('nom', 'N/A')
        print(f"[TOUR] Partenaire '{p_name}' mis en tampon depuis la carte.")
        logger.info(f"Partenaire '{p_name}' mis en tampon pour le tour.")
        
        # Validation de localité automatique (Obj 45.5)
        if not self.locality and 'localite' in partner_data:
            self.set_locality(partner_data['localite'])

    def consume_staged_partner(self) -> Optional[Dict[str, Any]]:
        """Récupère et nettoie le partenaire en attente pour éviter les déclenchements multiples."""
        print("[TOUR] Consommation du partenaire en tampon.")
        partner = self.staged_partner
        self.staged_partner = None
        return partner
        
    def reset(self) -> None:
        """Alias pour comptabilité descendante."""
        self.clear_session()

    def set_locality(self, locality: str, force: bool = False) -> Tuple[bool, str]:
        """
        Étape 0 -> 1 : Fixe la localité. 
        Empêche le changement si un hôtel est déjà sélectionné (sauf si force=True).
        """
        print(f"[TOUR] Tentative de définition de la localité : {locality} (Force: {force})")
        if self.selected_housing and not force:
            print("[WARN] Localité verrouillée car un logement est déjà sélectionné.")
            return False, "Un hébergement est déjà sélectionné. Changez de ville réinitialisera le tour."
        
        if force:
            print("[TOUR] Réinitialisation forcée de la session pour changement de localité.")
            self.clear_session()

        self.locality = locality
        self.current_step = 1
        logger.info(f"TourManager : Localité définie sur {locality}. Passage à l'étape 1.")
        print(f"[OK] Localité fixée à {locality}. Étape 1 active.")
        return True, "Localité mise à jour."

    def select_housing(self, partner_data: Dict[str, Any], start_date: str, end_date: str) -> None:
        """Étape 1 -> 2 : Sélectionne l'hébergement et les dates de séjour."""
        self.selected_housing = partner_data
        self.housing_dates = (start_date, end_date)
        self.current_step = 2
        print(f"[TOUR] Logement sélectionné : {partner_data.get('nom')} ({start_date} au {end_date}). Étape 2 active.")
        logger.info(f"TourManager : Logement sélectionné. Passage à l'étape 2.")

    def select_activity(self, partner_data: Dict[str, Any], activity_date: str) -> None:
        """Étape 2 -> 3 : Sélectionne l'activité et sa date."""
        self.selected_activity = partner_data
        self.activity_date = activity_date
        self.current_step = 3
        print(f"[TOUR] Activité sélectionnée : {partner_data.get('nom')} le {activity_date}. Récapitulatif prêt.")
        logger.info(f"TourManager : Activité sélectionnée. Passage au récapitulatif.")

    def process_selection(self, item_id: str) -> Dict[str, Any]:
        """
        Traite la sélection d'un élément dans le workflow "Make a Tour"
        et fait progresser l'état du tour avec des dates par défaut.
        Retourne l'état actuel du tour.
        """
        from datetime import datetime, timedelta
        
        print(f"[TOUR] Traitement de la sélection : {item_id} (Étape actuelle : {self.current_step})")
        
        partner_row = ps_mgr.get_partner_details(item_id)
        if not partner_row:
            print(f"[WARN] Partenaire '{item_id}' introuvable en base.")
            logger.warning(f"process_selection : Partenaire '{item_id}' non trouvé.")
            return self.get_current_state()
        
        partner_data = dict(partner_row) if not isinstance(partner_row, dict) else partner_row
        
        # Sécurité : s'assurer que les clés minimales existent pour éviter des KeyError plus tard
        if 'prix_public' not in partner_data: partner_data['prix_public'] = 0.0
        if 'nom' not in partner_data: partner_data['nom'] = "Inconnu"

        if self.current_step == 1:  # Selecting Housing
            start_date = datetime.now().strftime("%Y-%m-%d")
            end_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            self.select_housing(partner_data, start_date, end_date)
            print(f"[TOUR] Logement sélectionné : {partner_data['nom']}")
        elif self.current_step == 2:  # Selecting Activity
            activity_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
            self.select_activity(partner_data, activity_date)
            print(f"[TOUR] Activité sélectionnée : {partner_data['nom']}")

        return self.get_current_state()

    def get_current_state(self) -> Dict[str, Any]:
        """Récupère l'état actuel du tour."""
        return {
            "step": self.current_step,
            "locality": self.locality,
            "housing": self.selected_housing,
            "activity": self.selected_activity
        }

    def set_status(self, booked: Optional[bool] = None, done: Optional[bool] = None) -> None:
        """Met à jour l'état d'avancement du dossier."""
        if booked is not None:
            self.is_booked = booked
        if done is not None:
            self.is_done = done
        status_str = f"Booked: {self.is_booked}, Done: {self.is_done}"
        print(f"[TOUR] Mise à jour du statut : {status_str}")
        logger.info(f"TourManager : Statut du dossier mis à jour - {status_str}")

    def get_total_price(self, apply_negotiation: bool = True) -> float:
        """Calcule le prix total public cumulé du logement et de l'activité."""
        # Sécurisation des accès aux dictionnaires
        housing = self.selected_housing if isinstance(self.selected_housing, dict) else {}
        activity = self.selected_activity if isinstance(self.selected_activity, dict) else {}
        
        price_h = float(housing.get("prix_public") or 0)
        price_a = float(activity.get("prix_public") or 0)
        
        total = price_h + price_a
        
        if apply_negotiation and self.negotiated_discount > 0:
            total = total * (1 - (self.negotiated_discount / 100))
        return total

    def handle_offline_availability(self, partner_data: Dict[str, Any], date_str: str) -> Tuple[bool, Optional[str]]:
        """
        Gère la demande de disponibilité pour les partenaires sans calendrier numérique (Obj 28).
        Retourne (is_offline, token).
        """
        if not partner_data:
            return False, None
            
        partner_name = partner_data.get("nom", "Inconnu")
        logger.info(f"[TOUR] Vérification disponibilité offline pour {partner_name}...")
        
        # Récupération sécurisée des détails
        full_details_row = ps_mgr.get_partner_details(partner_name)
        if not full_details_row:
            return False, None
            
        full_details = dict(full_details_row) if not isinstance(full_details_row, dict) else full_details_row
        
        # Détection partenaire Offline (pas d'API Google ni Outlook)
        is_offline = not full_details.get('api_google_calendar') and not full_details.get('api_outlook_calendar')
        
        if is_offline:
            partner_id = db_mgr.get_partner_id_by_name(partner_name)
            if partner_id:
                token = AvailabilityRequestService.create_request(
                    tour_id=None,
                    partner_id=partner_id,
                    start_date=date_str,
                    end_date=date_str
                )
                if token:
                    AvailabilityRequestService.send_notification(token)
                    print(f"[OK] Partenaire Offline détecté. Token généré : {token}")
                    return True, token
        return False, None

    def is_housing_period_valid(self) -> bool:
        """Vérifie si les dates de l'étape 1 permettent de passer à l'étape 2 (Obj 24.7)."""
        start, end = self.get_housing_date_range()
        return start is not None and end is not None and end >= start

    def get_housing_date_range(self) -> Tuple[Optional[datetime], Optional[datetime]]:
        """
        Retourne les dates de l'hôtel sous forme d'objets datetime (Obj 24.7).
        Utile pour configurer les contraintes min_date/max_date des calendriers UI.
        """
        start = self._to_dt(self.housing_dates[0])
        end = self._to_dt(self.housing_dates[1])
        return start, end

    def _to_dt(self, d: Any) -> Optional[datetime]:
        """Helper interne robuste pour la conversion de date (SoC)."""
        if not d: return None
        if isinstance(d, datetime): return d
        s = str(d).split('T')[0].strip()
        for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(s, fmt)
            except ValueError:
                continue
        return None

    def validate_coherence(self) -> Tuple[bool, str]:
        """
        Exécute le moteur de validation temporelle entre hébergement et activités.
        """
        print("[TOUR] Vérification de la cohérence temporelle entre Logement et Activité...")
        if not self.selected_housing or not self.selected_activity:
            return True, "Sélection incomplète, validation ignorée."

        if not self.housing_dates[0] or not self.activity_date:
            return False, "Dates manquantes pour la validation."

        try:
            start = self._to_dt(self.housing_dates[0])
            end = self._to_dt(self.housing_dates[1])
            act = self._to_dt(self.activity_date)
            
            if start and end and act and start <= act <= end:
                print("[OK] Les dates de l'activité sont cohérentes avec le séjour.")
                logger.info(f"Validation cohérence réussie pour l'activité à {act}")
                return True, "Les dates sont cohérentes."
            else:
                msg = f"Incohérence : L'activité ({act.strftime('%d/%m/%Y')}) est hors séjour ({start.strftime('%d/%m/%Y')} au {end.strftime('%d/%m/%Y')})."
                print(f"[WARN] {msg}")
                logger.warning(f"TourManager : {msg}")
                return False, msg
        except Exception as e:
            logger.error(f"Erreur validation dates tour : {e}")
            return False, f"Format de date invalide : {e}"

    def get_summary(self) -> str:
        """Retourne un résumé textuel pour l'affichage final ou PDF."""
        summary = f"⌖ Destination : {self.locality or 'Non définie'}\n"
        if self.selected_housing:
            summary += f"⌂ Logement : {self.selected_housing.get('nom', 'N/A')} (du {self.housing_dates[0]} au {self.housing_dates[1]})\n" # Access 'nom' key
        if self.selected_activity:
            summary += f"◍ Activité : {self.selected_activity.get('nom', 'N/A')} le {self.activity_date}\n" # Access 'nom' key
        
        status = "✓ Réservé" if self.is_booked else "⏳ En attente"
        if self.is_done: status = "⚐ Terminé / Payé"
        summary += f"◉ Statut : {status}"
        return summary

    def save_to_db(self, user_id: int = 0) -> Tuple[bool, str]:
        """
        Persiste les données du tour actuel dans la table 'tours_valides'.
        Sauvegarde les noms des partenaires, les dates et les statuts de suivi.
        """
        try:
            print(f"[DB] Persistance du tour en base pour l'utilisateur ID {user_id}...")
            h_name = self.selected_housing.get('nom') if self.selected_housing else None
            a_name = self.selected_activity.get('nom') if self.selected_activity else None
            
            query = '''
                INSERT INTO tours_valides (
                    locality, housing_name, housing_start, housing_end, 
                    activity_name, activity_date, is_booked, is_done, user_id,
                    negotiation_token, negotiation_created_at, negotiation_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            params = (
                self.locality, h_name, self.housing_dates[0], self.housing_dates[1],
                a_name, self.activity_date, int(self.is_booked), int(self.is_done), user_id,
                self.negotiation_token, self.negotiation_created_at, self.negotiation_status
            )
            
            db_mgr.execute_query(query, params)
            self.last_saved_tour_id = db_mgr.get_last_insert_rowid()
            print(f"[OK] Tour sauvegardé avec succès. ID généré : {self.last_saved_tour_id}")
            logger.info(f"TourManager : Dossier {h_name}/{a_name} persisté avec succès.")
            return True, "Dossier sauvegardé."
        except Exception as e:
            print(f"[ERROR] Échec de sauvegarde SQL du tour : {e}")
            logger.error(f"TourManager : Erreur de sauvegarde SQL : {e}")
            return False, str(e)

    def generate_quote_pdf(self, output_path: str, client_info: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
        """
        Orchestre la génération d'un devis PDF en utilisant le BillingService.

        Args:
            output_path: Chemin de sauvegarde du PDF.
            client_info: Dictionnaire avec les infos du client (nom, adresse, etc.).

        Returns:
            Tuple (succès, message).
        """
        try:
            print(f"[DEVIS] Préparation des données pour la génération du devis...")
            
            # 1. Rassembler les données du tour dans un format propre
            items = []
            if self.selected_housing:
                items.append({
                    'description': f"Hébergement : {self.selected_housing.get('nom', 'N/A')}",
                    'details': f"Du {self.housing_dates[0]} au {self.housing_dates[1]}",
                    'price': float(self.selected_housing.get('prix_public', 0))
                })
            if self.selected_activity:
                items.append({
                    'description': f"Activité : {self.selected_activity.get('nom', 'N/A')}",
                    'details': f"Le {self.activity_date}",
                    'price': float(self.selected_activity.get('prix_public', 0))
                })

            quote_data = {
                'number': f"DEV-{datetime.now().strftime('%Y%m%d-%H%M')}",
                'client': client_info or {'name': 'Client non spécifié'},
                'items': items,
                'total': self.get_total_price(apply_negotiation=False),
                'currency': settings_mgr.get_setting("Company", "currency_main") or "EUR"
            }

            # 2. Déléguer la génération au BillingService
            templates_dir = Path(__file__).parent.parent / 'assets' / 'templates'
            billing_service = BillingService(templates_dir)
            success = billing_service.create_quote_pdf(quote_data, output_path)
            
            return (success, "Devis généré." if success else "Échec de la génération du devis.")
        except Exception as e:
            logger.error(f"Erreur lors de la préparation du devis : {e}", exc_info=True)
            return False, str(e)

    def generate_pdf(self, file_path: str) -> Tuple[bool, str]:
        """Génère un itinéraire professionnel au format PDF."""
        try:
            print(f"[PDF] Démarrage de la génération de l'itinéraire : {file_path}")
            doc = SimpleDocTemplate(file_path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
            styles = getSampleStyleSheet()
            elements = []

            # 1. En-tête Harmonisé (Branding Obj 24.4)
            profile = settings_mgr.get_all_by_category("Company_Profile")
            company_name = profile.get("company_full_name") or settings_mgr.get_setting("Company", "company_name") or "TATBooker Agency"
            company_address = profile.get("company_address") or settings_mgr.get_setting("Company", "company_address") or "Adresse non configurée"
            company_logo = settings_mgr.get_setting("Company", "company_logo")
            currency_main = settings_mgr.get_setting("Company", "currency_main") or "EUR"

            header_content = []
            if company_logo and os.path.exists(company_logo):
                try:
                    img = Image(company_logo, width=4*cm, height=2*cm)
                    header_content.append(img)
                except:
                    pass
            
            header_content.append(Paragraph(f"<b>{company_name}</b><br/>{company_address}", styles['Normal']))

            header_data = [
                [header_content,
                 Paragraph(f"<font size=16 color=grey><b>ITINÉRAIRE</b></font><br/>Date : {datetime.now().strftime('%d/%m/%Y')}", styles['Normal'])]
            ]
            header_table = Table(header_data, colWidths=[10*cm, 7*cm])
            elements.append(header_table)
            elements.append(Spacer(1, 0.5*cm))

            # Indicateur de statut sur le PDF
            if self.is_booked:
                status_text = "<b>STATUT : RÉSERVÉ & CONFIRMÉ</b>" if not self.is_done else "<b>STATUT : DOSSIER CLÔTURÉ</b>"
                elements.append(Paragraph(status_text, ParagraphStyle('StatusStyle', parent=styles['Normal'], textColor=colors.green)))
                elements.append(Spacer(1, 0.3*cm))

            # 2. Section Destination
            elements.append(Paragraph(f"Destination : {self.locality}", styles['Heading2']))
            elements.append(Spacer(1, 0.2*cm))

            # 3. Tableau des prestations
            # Structure : [Nom, Dates/Détails, Prix Public]
            data = [["Prestation", "Détails", "Tarif"]]
            
            total_price = 0.0
            
            if self.selected_housing:
                h_name = self.selected_housing.get('nom', 'N/A')
                h_price = float(self.selected_housing.get('prix_public', 0))
                total_price += h_price
                data.append([
                    Paragraph(f"<b>Logement :</b><br/>{h_name}", styles['Normal']),
                    f"Du {self.housing_dates[0]}\nAu {self.housing_dates[1]}",
                    InvoiceService.format_price(h_price, currency_main)
                ])

            if self.selected_activity:
                a_name = self.selected_activity.get('nom', 'N/A')
                a_price = float(self.selected_activity.get('prix_public', 0))
                total_price += a_price
                data.append([
                    Paragraph(f"<b>Activité :</b><br/>{a_name}", styles['Normal']),
                    f"Date : {self.activity_date}",
                    InvoiceService.format_price(a_price, currency_main)
                ])

            table = Table(data, colWidths=[6*cm, 7*cm, 3*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#34495E")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
            ]))
            elements.append(table)
            elements.append(Spacer(1, 1*cm))

            # 4. Total et Mentions Légales
            total_style = ParagraphStyle('TotalStyle', parent=styles['Normal'], fontSize=12, alignment=2) # Align Right
            elements.append(Paragraph(f"<b>TOTAL DEVIS : {InvoiceService.format_price(total_price, currency_main)}</b>", total_style))
            
            elements.append(Spacer(1, 2*cm))
            footer_text = "Ce document est un devis informatif. Les disponibilités ne sont garanties qu'après confirmation du paiement."
            elements.append(Paragraph(footer_text, styles['Italic']))

            # Construction du PDF
            doc.build(elements)
            print(f"[SUCCESS] PDF itinéraire généré avec succès.")
            logger.info(f"PDF généré avec succès : {file_path}")
            return True, "PDF généré avec succès."
            
        except Exception as e:
            print(f"[ERROR] Échec de la génération PDF : {e}")
            logger.error(f"Erreur lors de la génération du PDF : {e}")
            return False, str(e)