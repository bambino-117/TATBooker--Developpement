import logging
import os
import io
import base64
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
import infra.activity_service as activity_mgr
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm

logger = logging.getLogger(__name__)

class InvoiceService:
    """Gère la logique financière et la génération de factures (Objectif 14)."""
    
    @staticmethod
    def get_active_vat_rate() -> float:
        """Récupère le taux de TVA configuré avec fallback à 15% (Obj 24.3)."""
        try:
            val = settings_mgr.get_setting("Company", "company_vat_rate") or "15"
            rate = float(val) / 100
            logger.debug(f"TVA appliquée : {rate*100}%")
            return rate
        except (ValueError, TypeError):
            logger.warning("Erreur récupération TVA, utilisation du fallback 15%.")
            return 0.15

    @staticmethod
    def format_price(amount: float, currency_code: str) -> str:
        """
        Formate un montant selon la devise (Obj 24.3).
        ZAR/USD -> Symbole avant | EUR -> Symbole après.
        """
        symbols = {"ZAR": "R", "EUR": "€", "USD": "$"}
        symbol = symbols.get(currency_code, currency_code)
        
        if currency_code in ["ZAR", "USD"]:
            return f"{symbol} {amount:,.2f}"
        else:
            return f"{amount:,.2f} {symbol}"

    @staticmethod
    def generate_invoice_number() -> str:
        """Génère un numéro unique type FAC-YYYYMM-XXXX."""
        prefix = "FAC"
        date_str = datetime.now().strftime("%Y%m")
        print(f"[DEBUG] invoice_service: Calcul du prochain numéro pour {date_str}...")
        # On compte les factures du mois pour l'incrément
        query = "SELECT COUNT(*) as count FROM factures WHERE numero_facture LIKE ?"
        res = db_mgr.execute_query(query, (f"{prefix}-{date_str}-%",), fetch=True)
        count = (res[0]['count'] if res else 0) + 1
        num = f"{prefix}-{date_str}-{count:04d}"
        return num

    @staticmethod
    def create_invoice(tour_data: Dict[str, Any]) -> Optional[str]:
        """
        Transforme un dossier de tour validé en une pièce comptable persistée.
        
        Args:
            tour_data: Dictionnaire contenant les prix publics, l'ID du tour et les infos client.
            
        Returns:
            Le numéro de facture généré (FAC-...) ou None en cas d'échec SQL.
        """
        print(f"[DEBUG] invoice_service: Création de la facture pour le tour ID {tour_data.get('id')}...")
        invoice_num = InvoiceService.generate_invoice_number()

        # Récupération dynamique de la TVA (Objectif 24.3)
        tax_rate = InvoiceService.get_active_vat_rate()

        # Calculs financiers de base
        total_ht = float(tour_data.get('total_price', 0.0))
        total_ttc = total_ht * (1 + tax_rate)
        
        query = """
            INSERT INTO factures (tour_id, numero_facture, client_nom, total_ht, tva_taux, total_ttc, devise)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            tour_data.get('id'),
            invoice_num,
            tour_data.get('client_name', 'Client Standard'),
            total_ht,
            tax_rate,
            total_ttc,
            settings_mgr.get_setting("Company", "currency_main")
        )
        
        if db_mgr.execute_query(query, params):
            # Enregistrement dans l'Audit Trail (Objectif 14.1)
            user_id = tour_data.get('user_id', 1)
            activity_mgr.record_activity(
                user_id, 
                "INVOICE_CREATED", 
                f"Facture {invoice_num} pour {tour_data.get('client_name')}"
            )
            print(f"[DEBUG] invoice_service: Facture {invoice_num} persistée en base.")
            logger.info(f"Facture {invoice_num} générée avec succès.")
            return invoice_num
        print(f"[ERROR] invoice_service: Échec critique de l'insertion SQL pour {invoice_num}.")
        logger.error(f"Échec critique lors de l'insertion SQL de la facture {invoice_num}.")
        return None

    @staticmethod
    def get_recent_invoices(limit: int = 10) -> List[Dict[str, Any]]:
        """Récupère les dernières factures enregistrées."""
        print(f"[DEBUG] invoice_service: Lecture des {limit} dernières factures...")
        query = "SELECT numero_facture, client_nom, total_ttc, devise, date_emission FROM factures ORDER BY date_emission DESC LIMIT ?"
        try:
            invoices = db_mgr.execute_query(query, (limit,), fetch=True)
            return invoices
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des factures récentes : {e}")
            return []

    @staticmethod
    def get_revenue_stats(period: str = "month") -> List[Dict[str, Any]]:
        """Calcule le CA total HT pour le Dashboard (Objectif 14.4)."""
        print("[DEBUG] invoice_service: Agrégation du chiffre d'affaires global.")
        try:
            query = "SELECT SUM(total_ht) as ca_total, devise FROM factures GROUP BY devise"
            results = db_mgr.execute_query(query, fetch=True)
            return results if results else []
        except Exception as e:
            print(f"[ERROR] invoice_service: Erreur agrégation CA : {e}")
            logger.error(f"[INVOICE_SERVICE] Erreur agrégation CA : {e}")
            return []

    @staticmethod
    def get_revenue_by_user() -> List[Dict[str, Any]]:
        """Analyse le CA par utilisateur pour le profil Company."""
        query = """
            SELECT u.username, SUM(f.total_ht) as ca_ht, f.devise 
            FROM factures f 
            JOIN tours_valides t ON f.tour_id = t.id 
            JOIN users u ON t.user_id = u.id 
            GROUP BY u.username, f.devise
        """
        return db_mgr.execute_query(query, fetch=True)

    @staticmethod
    def generate_invoice_pdf(invoice_num: str, tour_data: Dict[str, Any], output_path: Optional[str] = None) -> Tuple[bool, str]:
        """
        Produit le document PDF légal de la facture avec ReportLab.
        
        Args:
            invoice_num: Numéro de facture unique à afficher.
            tour_data: Données de prestations incluant les dictionnaires de partenaires.
            output_path: Chemin de destination du fichier .pdf.
            
        Comprend :
        - En-tête dynamique avec logo et VAT de l'agence.
        - Tableau des prestations avec formatage monétaire intelligent (Obj 24.3).
        - Coordonnées bancaires pour le règlement.
        """
        try:
            print(f"[DEBUG] invoice_service: Démarrage de la génération PDF : {invoice_num}.")
            logger.info(f"Génération PDF Facture {invoice_num} vers {output_path or 'Buffer'}")
            
            buffer = io.BytesIO() if output_path is None else None
            target = output_path if output_path else buffer
            doc = SimpleDocTemplate(target, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
            elements = []
            styles = getSampleStyleSheet()
            
            # 1. En-tête : Logo et Infos Entreprise
            # Récupération depuis le profil légal (Objectif 26)
            profile = settings_mgr.get_all_by_category("Company_Profile")
            company_name = profile.get("company_full_name") or settings_mgr.get_setting("Company", "company_name") or "TATBooker Agency"
            company_address = profile.get("company_address") or settings_mgr.get_setting("Company", "company_address") or "Adresse non configurée"
            company_vat = profile.get("company_vat_number") or settings_mgr.get_setting("Company", "vat_number") or "N/A"
            
            company_logo = settings_mgr.get_setting("Company", "company_logo")
            currency = settings_mgr.get_setting("Company", "currency_main") or "ZAR"

            # Intégration du logo si présent (Objectif 24.4)
            header_content = []
            if company_logo and os.path.exists(company_logo):
                try:
                    img = Image(company_logo, width=4*cm, height=2*cm)
                    header_content.append(img)
                    logger.debug(f"Logo '{company_logo}' chargé dans le PDF.")
                except:
                    logger.warning(f"Impossible de charger le logo : {company_logo}")
            
            header_content.append(Paragraph(f"<b>{company_name}</b><br/>{company_address}<br/>VAT: {company_vat}", styles['Normal']))

            header_data = [
                [header_content,
                 Paragraph(f"<font size=16 color=grey><b>FACTURE</b></font><br/>N° : {invoice_num}<br/>Date : {datetime.now().strftime('%d/%m/%Y')}", styles['Normal'])]
            ]
            header_table = Table(header_data, colWidths=[10*cm, 7*cm])
            elements.append(header_table)
            elements.append(Spacer(1, 1*cm))

            # 2. Infos Client
            client_name = tour_data.get('client_name', 'Client Standard')
            elements.append(Paragraph(f"<b>Facturé à :</b>", styles['Normal']))
            elements.append(Paragraph(client_name, styles['Normal']))
            elements.append(Spacer(1, 1*cm))

            # 3. Tableau des prestations
            # On prépare les données (Housing et Activity)
            invoice_rows = [["Description", "Prix Unit. HT", "Total HT"]]
            
            total_ht = 0.0
            if tour_data.get('selected_housing'):
                housing = tour_data['selected_housing']
                if isinstance(housing, dict):
                    h_name, h_price = housing.get('nom', 'Logement'), float(housing.get('prix_public', 0))
                else:
                    h_name, h_price = housing[0], float(housing[5] or 0)
                
                invoice_rows.append([f"Hébergement : {h_name}", f"{h_price:.2f} {currency}", f"{h_price:.2f} {currency}"])
                total_ht += h_price
                
            if tour_data.get('selected_activity'):
                activity = tour_data['selected_activity']
                if isinstance(activity, dict):
                    a_name, a_price = activity.get('nom', 'Activité'), float(activity.get('prix_public', 0))
                else:
                    a_name, a_price = activity[0], float(activity[5] or 0)
                    
                invoice_rows.append([f"Activité : {a_name}", f"{a_price:.2f} {currency}", f"{a_price:.2f} {currency}"])
                total_ht += a_price
            print(f"[DEBUG] invoice_service: Total HT calculé : {total_ht} {currency}.")

            t = Table(invoice_rows, colWidths=[10*cm, 3.5*cm, 3.5*cm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(t)
            elements.append(Spacer(1, 0.5*cm))

            # 4. Totaux et TVA
            try:
                tax_rate = float(settings_mgr.get_setting("Company", "company_vat_rate") or "15") / 100
            except:
                tax_rate = 0.15
                
            v_tva = total_ht * tax_rate
            v_ttc = total_ht + v_tva

            totals_data = [
            ["", "Sous-total HT:", InvoiceService.format_price(total_ht, currency)],
            ["", f"TVA ({int(tax_rate*100)}%):", InvoiceService.format_price(v_tva, currency)],
            ["", "TOTAL TTC:", InvoiceService.format_price(v_ttc, currency)]
            ]
            ts = Table(totals_data, colWidths=[10*cm, 3.5*cm, 3.5*cm])
            ts.setStyle(TableStyle([
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (1, 2), (2, 2), 'Helvetica-Bold'),
                ('LINEABOVE', (1, 2), (2, 2), 1, colors.black),
            ]))
            elements.append(ts)
            
            # 5. Coordonnées Bancaires (Footer)
            elements.append(Spacer(1, 2*cm))
            bank_name = settings_mgr.get_setting("Company", "bank_name") or "Bank N/A"
            bank_acc = settings_mgr.get_setting("Company", "bank_account") or "Acc N/A"
            bank_code = settings_mgr.get_setting("Company", "bank_code") or "Branch N/A"
            
            footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey)
            elements.append(Paragraph("<b>COORDONNÉES BANCAIRES POUR LE RÈGLEMENT</b>", footer_style))
            elements.append(Paragraph(f"Banque : {bank_name} | Compte : {bank_acc} | Code Branche : {bank_code}", footer_style))
            elements.append(Spacer(1, 0.5*cm))
            elements.append(Paragraph("Merci de libeller votre virement avec le numéro de facture en référence.", footer_style))

            doc.build(elements)
            print(f"[DEBUG] invoice_service: PDF {invoice_num} finalisé avec succès.")
            
            if output_path is None:
                buffer.seek(0)
                return True, base64.b64encode(buffer.read()).decode('utf-8')
            
            return True, output_path
            
        except Exception as e:
            print(f"[ERROR] invoice_service: Échec de la génération PDF {invoice_num} : {e}")
            logger.error(f"Erreur lors de la génération du PDF (Path: {output_path}) : {e}")
            return False, str(e)


def get_revenue_stats(period: str = "month"):
    return InvoiceService.get_revenue_stats(period)
