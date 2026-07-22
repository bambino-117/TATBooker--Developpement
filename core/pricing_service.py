import logging
import math
import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
from typing import Union, Dict, Final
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
