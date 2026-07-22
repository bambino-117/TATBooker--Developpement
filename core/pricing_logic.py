import logging
from datetime import datetime
import datas.settings_service as settings_mgr

logger = logging.getLogger(__name__)

def is_high_season(target_date):
    def __init__(self) -> None:
        print("[DEBUG] pricing_logic: Initialisation du service de logique de prix.")

    """
    Vérifie si une date donnée tombe pendant la haute saison.
    Par défaut (South Africa) : 1er Décembre au 31 Janvier.
    """
    if not target_date:
        return False
    
    if isinstance(target_date, str):
        try:
            print(f"[DEBUG] pricing_logic: Vérification haute saison pour la date '{target_date}'.")
            target_date = datetime.fromisoformat(target_date.split('T')[0])
        except ValueError:
            logger.error(f"[PRICING_LOGIC] Format de date ISO invalide : {target_date}")
            return False

    # Récupération des réglages (Format MM-DD)
    try:
        start_str = settings_mgr.get_setting("Editor", "high_season_start") or "12-01"
        end_str = settings_mgr.get_setting("Editor", "high_season_end") or "01-31"
        
        m_s, d_s = map(int, start_str.split('-'))
        m_e, d_e = map(int, end_str.split('-'))
        start_day = (m_s, d_s)
        end_day = (m_e, d_e)
    except (ValueError, AttributeError) as e:
        logger.warning(f"[PRICING_LOGIC] Paramètres de saison mal formés ({e}). Fallback Dec-Jan.")
        print(f"[WARNING] pricing_logic: Paramètres de saison mal formés ({e}). Fallback Dec-Jan.")
        start_day = (12, 1)
        end_day = (1, 31)
    
    current_day = (target_date.month, target_date.day)

    # Gestion du passage à la nouvelle année (ex: Décembre à Janvier)
    is_high = False
    if start_day <= end_day:
        # Saison sur la même année civile
        is_high = start_day <= current_day <= end_day
    else:
        # Saison à cheval sur deux années
        is_high = current_day >= start_day or current_day <= end_day
    print(f"[DEBUG] pricing_logic: Date '{target_date.strftime('%Y-%m-%d')}' est en haute saison : {is_high}.")
    return is_high

def get_seasonal_public_price(base_price, target_date):
    """
    Applique une majoration de haute saison sur le prix public.
    """
    try:
        base_price = float(base_price)
        print(f"[DEBUG] pricing_logic: Calcul prix public saisonnier pour {base_price} à la date {target_date}.")
        if is_high_season(target_date):
            # Récupération de la majoration (ex: 25 pour +25%)
            increase_pct = float(settings_mgr.get_setting("Company", "high_season_increase") or "25")
            adjusted_price = base_price * (1 + (increase_pct / 100))
            
            logger.info(f"Pricing Logic : Haute Saison détectée (+{increase_pct}%). "
                        f"Prix ajusté : {base_price} -> {adjusted_price:.2f}")
            print(f"[DEBUG] pricing_logic: Haute Saison détectée (+{increase_pct}%). Prix ajusté : {base_price} -> {adjusted_price:.2f}.")
            return adjusted_price
        
        print(f"[DEBUG] pricing_logic: Pas de haute saison. Prix inchangé : {base_price}.")
        return base_price
    except (ValueError, TypeError):
        return base_price

def get_final_net_tat_price(base_public_price, target_date):
    """
    Calcule le prix final TAT en combinant la saisonnalité et la marge agence.
    C'est la fonction principale à appeler dans l'assistant Tour.
    """
    import core.pricing_service as pricing_service # Import local pour éviter les dépendances circulaires
    
    print(f"[DEBUG] pricing_logic: Calcul du prix net TAT final pour prix public {base_public_price} à la date {target_date}.")
    # 1. On ajuste le prix public selon la saison
    seasonal_public = get_seasonal_public_price(base_public_price, target_date)
    
    # 2. On calcule le prix net TAT à partir de ce nouveau prix public
    print(f"[DEBUG] pricing_logic: Prix public saisonnier : {seasonal_public}.")
    return pricing_service.calculate_tat_price(seasonal_public)