import logging
import hashlib
import hmac
import time
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class NegotiationService:
    """
    Gère la logique de négociation de prix (Objectif 34). 
    Permet de calculer des tarifs préférentiels et de générer des tokens de validation.
    """
    def __init__(self) -> None:
        print("[DEBUG] negotiation_service: Initialisation du service de négociation.")


    @staticmethod
    def calculate_negotiated_price(original_price: float, mode: str, value: float) -> float:
        """
        Calcule le nouveau prix selon le mode choisi.
        Modes supportés : 'percent' (remise %) ou 'round' (arrondi inférieur).
        """
        logger.info(f"[NEGOTIATION] Calcul du prix négocié pour {original_price} (Mode: {mode}, Valeur: {value})...")
        print(f"[DEBUG] negotiation_service: Calcul du prix négocié pour {original_price} (Mode: {mode}, Valeur: {value}).")
        try:
            if original_price is None or original_price == "":
                print("[DEBUG] negotiation_service: Prix original vide ou nul, retour 0.0.")
                return 0.0
            
            p_orig = float(original_price)
            if mode == 'percent':
                # Remise en pourcentage (ex: value=10 pour -10%)
                negotiated_price = p_orig * (1 - (float(value) / 100))
                print(f"[DEBUG] negotiation_service: Remise de {value}% appliquée. Nouveau prix : {negotiated_price}.")
                logger.debug(f"Remise de {value}% appliquée. Nouveau prix : {negotiated_price}")
                return negotiated_price
            
            elif mode == 'round':
                # Abaissement à l'unité inférieure (ex: value=100 pour arrondir 1250 -> 1200)
                factor = float(value)
                if factor <= 0:
                    print("[DEBUG] negotiation_service: Facteur d'arrondi <= 0, retour prix original.")
                    return p_orig
                negotiated_price = (p_orig // factor) * factor
                print(f"[DEBUG] negotiation_service: Arrondi à la valeur inférieure de {factor}. Nouveau prix : {negotiated_price}.")
                logger.debug(f"Arrondi à la valeur inférieure de {factor}. Nouveau prix : {negotiated_price}")
                return negotiated_price

            print(f"[WARNING] negotiation_service: Mode '{mode}' inconnu ou non spécifié. Retourne le prix original.")
            logger.warning(f"Mode '{mode}' inconnu ou non spécifié. Retourne le prix original.")
            return p_orig
        except (ValueError, TypeError, ZeroDivisionError) as e:
            print(f"[ERROR] negotiation_service: Erreur calcul négociation : {e}")
            logger.error(f"Erreur calcul négociation : {e}")
            try:
                return float(original_price) if original_price else 0.0
            except:
                return 0.0

    @staticmethod
    def generate_token(partner_id: int, user_id: int, price: float, timestamp: float) -> str:
        """Génère un token de validation court pour sécuriser la proposition."""
        raw = f"NEG-{partner_id}-{user_id}-{price:.2f}-{timestamp:.2f}"
        token = hashlib.sha256(raw.encode()).hexdigest()[:8].upper()
        print(f"[DEBUG] negotiation_service: Token de négociation généré : {token}.")
        logger.debug(f"Token de négociation généré : {token}")
        return token

    @staticmethod
    def create_proposal(partner_id: int, user_id: int, original_price: float, mode: str, value: float) -> Dict[str, Any]:
        """Crée une offre de négociation complète avec expiration."""
        negotiated = NegotiationService.calculate_negotiated_price(original_price, mode, value)
        print(f"[DEBUG] negotiation_service: Création d'une proposition pour {partner_id}. Prix négocié: {negotiated}.")
        now = time.time()
        token = NegotiationService.generate_token(partner_id, user_id, negotiated, now)

        return {
            "token": token,
            "price_ht": round(negotiated, 2),
            "original_ht": original_price,
            "discount_amount": round(original_price - negotiated, 2),
            "created_at": now,
            "expiry_timestamp": now + 86400, # Validité 24h
            "status": "PROPOSED"
        }

    @staticmethod
    def validate_proposal(token: str, partner_id: int, user_id: int, price: float, created_at: float, expiry: float) -> bool:
        """
        Vérifie si une proposition de négociation est valide et non expirée.
        """
        # 1. Vérification temporelle
        if time.time() > expiry:
            print(f"[WARNING] negotiation_service: Token de négociation {token} expiré.")
            logger.warning(f"Token de négociation {token} expiré.")
            logger.warning(f"Proposition expirée pour le partenaire {partner_id}")
            return False

        # 2. Vérification d'intégrité (HMAC-style compare)
        expected_token = NegotiationService.generate_token(partner_id, user_id, price, created_at)
        print(f"[DEBUG] negotiation_service: Validation du token {token}. Attendu: {expected_token}.")
        if not hmac.compare_digest(token, expected_token):
            print(f"[ERROR] negotiation_service: Token de négociation {token} invalide (Mismatch).")
            logger.error(f"Token de négociation {token} invalide (Mismatch).")
            logger.error(f"Tentative de fraude ou erreur de token pour le partenaire {partner_id}")
            return False

        print(f"[DEBUG] negotiation_service: Token de négociation {token} validé avec succès.")
        logger.info(f"Token de négociation {token} validé avec succès.")
        return True