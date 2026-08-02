import logging
import math
from datetime import datetime
import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
from typing import Union, Dict, Final, Any
import infra.activity_service as activity_service

logger = logging.getLogger(__name__)

# Mapping des symboles monétaires (Objectif 34) 
CURRENCY_SYMBOLS = {
    "EUR": "€",
    "ZAR": "R",
    "USD": "$",
    "GBP": "£",
    "CFA": "CFA"
}

def get_currency_symbol(code: str) -> str:
    """Retourne le symbole associé au code ISO de la devise."""
    return CURRENCY_SYMBOLS.get(code, code)

def is_high_season(target_date: Any) -> bool:
    """
    Vérifie si une date donnée tombe pendant la haute saison.
    """
    if not target_date:
        return False
    
    if isinstance(target_date, str):
        try:
            target_date = datetime.fromisoformat(target_date.split('T')[0])
        except ValueError:
            logger.error(f"[PRICING] Format de date ISO invalide : {target_date}")
            return False

    try:
        start_str = settings_mgr.get_setting("Editor", "high_season_start") or "12-01"
        end_str = settings_mgr.get_setting("Editor", "high_season_end") or "01-31"
        
        m_s, d_s = map(int, start_str.split('-'))
        m_e, d_e = map(int, end_str.split('-'))
        start_day = (m_s, d_s)
        end_day = (m_e, d_e)
    except (ValueError, AttributeError) as e:
        logger.warning(f"[PRICING] Paramètres de saison mal formés ({e}). Fallback Dec-Jan.")
        start_day = (12, 1)
        end_day = (1, 31)
    
    current_day = (target_date.month, target_date.day)

    # Gestion du passage à la nouvelle année (ex: Décembre à Janvier)
    if start_day <= end_day:
        # Saison sur la même année civile
        return start_day <= current_day <= end_day
    else:
        # Saison à cheval sur deux années
        return current_day >= start_day or current_day <= end_day

def calculate_tat_price(public_price: Union[float, str, None]) -> float:
    """
    Calcule le prix TAT (Net) à partir du prix Public.
    Prend en compte la marge agence et l'arrondi définis dans les paramètres.
    Formule : TAT = Public / (1 + (Marge / 100))
    """
    try:
        if public_price is None or public_price == "":
            return 0.0
            
        p_pub = float(public_price)
        print(f"[DEBUG] pricing_service: Calcul du prix TAT (Net) pour {p_pub}.")
        logger.debug(f"[PRICING] Calcul TAT pour prix public : {p_pub}")
        
        # 1. Récupération de la marge agence (Scope Company)
        # Par défaut 20% si non défini
        margin_pct = float(settings_mgr.get_setting("Company", "agency_margin") or "20")
        print(f"[DEBUG] pricing_service: Marge agence appliquée : {margin_pct}%.")
        logger.debug(f"Marge appliquée : {margin_pct}%")
        
        # 2. Calcul du prix net (HT / Prix de revient agence)
        # On part du principe que Public = TAT * (1 + Marge%)
        tat_price = p_pub / (1 + (margin_pct / 100))
        
        # 3. Application de l'arrondi intelligent (Objectif 5.4.3)
        # Valeurs : "1" (Unité), "10" (Dizaine), "100" (Centaine)
        precision = str(settings_mgr.get_setting("Company", "pricing_round_precision") or "10")
        logger.debug(f"Précision d'arrondi : {precision}")
        
        result = 0.0
        if precision == "1":
            # Arrondi à l'unité supérieure (ex: 82.10 -> 83)
            result = float(math.ceil(tat_price))
        elif precision == "10":
            # Arrondi à la dizaine supérieure (ex: 82.10 -> 90)
            result = float(math.ceil(tat_price / 10) * 10)
        elif precision == "100":
            # Arrondi à la centaine supérieure (ex: 821 -> 900)
            result = float(math.ceil(tat_price / 100) * 100)
        else:
            # Par défaut, arrondi standard à 2 décimales
            result = round(tat_price, 2)
        
        print(f"[DEBUG] pricing_service: Résultat TAT final : {result}.")
        logger.debug(f"[PRICING] Résultat TAT : {result}")
        return result
        
    except (ValueError, TypeError) as e:
        print(f"[ERROR] pricing_service: Erreur de calcul pricing pour '{public_price}' : {e}")
        logger.error(f"[PRICING] Erreur de calcul pricing pour le prix '{public_price}' : {e}")
        return 0.0

def calculate_quote_details(tour_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Effectue tous les calculs financiers pour un devis.
    C'est le moteur de calcul unique pour la prévisualisation et le PDF.
    """
    # 1. Extraire les données et calculer le coût de base
    services = tour_data.get('services', [])
    base_cost = sum(float(s.get('cost', 0)) for s in services)
    pax = int(tour_data.get('pax', 1))
    tour_date = tour_data.get('start_date')

    # 1.1. Ajustement saisonnier sur le coût de base si applicable
    if is_high_season(tour_date):
        increase_pct = float(settings_mgr.get_setting("Company", "high_season_increase") or "25")
        seasonal_increase = base_cost * (increase_pct / 100)
        base_cost += seasonal_increase
        logger.info(f"Coût de base ajusté pour la haute saison : +{seasonal_increase:.2f}")
    
    # 2. Récupération de la marge
    margin_percentage = float(settings_mgr.get_setting("Company", "agency_margin") or "20")
    if 'margin_percentage' in tour_data and tour_data['margin_percentage'] is not None:
        margin_percentage = float(tour_data['margin_percentage'])

    # 3. Logique de calcul
    margin_amount = base_cost * (margin_percentage / 100.0)
    subtotal_ht = base_cost + margin_amount
    
    # 4. Récupération de la TVA
    vat_rate_pct = float(settings_mgr.get_setting("Company", "company_vat_rate") or "20")
    vat_rate = vat_rate_pct / 100
    vat_amount = subtotal_ht * vat_rate
    total_ttc = subtotal_ht + vat_amount
    
    # 5. Arrondi intelligent sur le prix final
    final_price = total_ttc
    precision = str(settings_mgr.get_setting("Company", "pricing_round_precision") or "10")
    if precision == "1":
        final_price = float(math.ceil(total_ttc))
    elif precision == "10":
        final_price = float(math.ceil(total_ttc / 10) * 10)
    elif precision == "100":
        final_price = float(math.ceil(total_ttc / 100) * 100)

    price_per_pax = final_price / pax if pax > 0 else 0
    
    currency_code = settings_mgr.get_setting("Company", "currency_main") or "EUR"

    # 6. Retourner un dictionnaire structuré
    return {
        "base_cost": base_cost,
        "margin_percentage": margin_percentage,
        "margin_amount": margin_amount,
        "subtotal_ht": subtotal_ht,
        "vat_rate_pct": vat_rate_pct,
        "vat_amount": vat_amount,
        "total_ttc_before_rounding": total_ttc,
        "final_price": final_price,
        "price_per_pax": price_per_pax,
        "currency": get_currency_symbol(currency_code),
        "pax": pax
    }

def convert_price(amount: Union[float, str, None], to_secondary: bool = True) -> float:
    """
    Convertit un montant entre la devise principale et la devise secondaire.
    Utilise le taux de change configuré dans les paramètres 'Company'.
    """
    try:
        if amount is None or amount == "":
            return 0.0
            
        rate = float(settings_mgr.get_setting("Company", "currency_exchange_rate") or "1.0")
        val = float(amount)
        direction = "Principal -> Secondaire" if to_secondary else "Secondaire -> Principal"
        print(f"[DEBUG] pricing_service: Conversion {direction} de {val} (Taux: {rate}).")
        logger.debug(f"[CURRENCY] Conversion {direction} : {val} (Taux: {rate})")
        
        if to_secondary:
            res = val * rate
        else:
            res = val / rate if rate != 0 else val
            
        print(f"[DEBUG] pricing_service: Résultat conversion : {res}.")
        logger.debug(f"[CURRENCY] Résultat conversion : {res}")
        return res
            
    except (ValueError, TypeError) as e:
        print(f"[ERROR] pricing_service: Erreur de conversion pour '{amount}' : {e}")
        logger.error(f"[CURRENCY] Erreur de conversion pour '{amount}' : {e}")
        return 0.0

def mass_recalculate_tat_prices(user_id: int = 1) -> int:
    """
    Mise à jour massive de tous les prix TAT du catalogue.
    Parcourt la table 'partenaires', recalcule le TAT selon le Public actuel
    et enregistre les nouveaux tarifs.
    """
    print(f"[DEBUG] pricing_service: Démarrage du recalcul massif des prix (Déclenché par User ID: {user_id}).")
    logger.info(f"[PRICING] Démarrage du recalcul massif des prix (Déclenché par User ID: {user_id})")
    
    # 1. Récupération de tous les partenaires (nom + prix public)
    # Note : Le database_manager utilise sqlite3.Row pour l'accès par nom de colonne
    query_select = "SELECT id, nom, prix_public FROM partenaires"
    partners = db_mgr.execute_query(query_select, fetch=True)
    
    if not partners:
        print("[DEBUG] pricing_service: Recalcul massif : Aucun partenaire trouvé.")
        logger.warning("Recalcul massif : Aucun partenaire trouvé en base.")
        return 0
        
    total = len(partners)
    updated_count = 0
    for partner in partners:
        p_id = partner['id']
        p_pub = partner['prix_public']
        p_nom = partner['nom']
        
        if p_pub is not None:
            new_tat = calculate_tat_price(p_pub)
            
            # 2. Mise à jour unitaire en base (avec commit pour assurer la persistance)
            update_query = "UPDATE partenaires SET prix_tat = ? WHERE id = ?"
            db_mgr.execute_query(update_query, (new_tat, p_id))
            logger.debug(f"[PRICING AUDIT] Recalcul auto pour {p_nom}: {p_pub} -> {new_tat}")
            updated_count += 1
            if updated_count % 50 == 0:
                print(f"[DEBUG] pricing_service: Progression : {updated_count}/{total} partenaires traités.")
                logger.info(f"[PRICING] Progression : {updated_count}/{total} partenaires traités.")
            
    msg = f"Recalcul massif terminé. {updated_count} partenaires ont été mis à jour."
    print(f"[DEBUG] pricing_service: {msg}")
    logger.info(f"[PRICING] {msg}")
    
    # Enregistrement dans l'Audit Trail (Objectif 14)
    activity_service.record_activity(user_id, "RECALCUL_MASSIF_TAT", msg)
    return updated_count
