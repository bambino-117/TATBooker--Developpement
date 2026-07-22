import math
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class RecommendationService:
    """
    Service gérant l'algorithme de recommandation UCB1 (Objectif 30).
    Équilibre l'Exploitation (Top Bookings) et l'Exploration (Nouveaux/Moins vus).
    """
    
    # Facteur d'exploration standard (C) pour l'algorithme UCB1. 
    # Une valeur plus élevée favorise la découverte des partenaires moins vus.
    EXPLORATION_FACTOR: float = math.sqrt(2) 

    @classmethod
    def get_ranked_partners(cls, partners: List[Dict[str, Any]], total_session_displays: int) -> List[Dict[str, Any]]:
        """
        Trie une liste de partenaires selon leur score UCB1 pour optimiser l'affichage.
        
        :param partners: Liste de dictionnaires contenant au moins 'id', 'bookings_count' et 'display_count'.
        :param total_session_displays: Nombre total de vues (impressions) de partenaires dans la session actuelle.
        :return: Liste de partenaires enrichie du score 'ucb1_score' et triée par ordre décroissant.
        """
        if not isinstance(partners, list):
            logger.warning("[RECO] Partners n'est pas une liste valide. Retour d'une liste vide.")
            return []

        logger.info(f"[RECO] Classement UCB1 pour {len(partners)} partenaires (Total impressions: {total_session_displays}).")

        ranked_list = []
        
        for p in partners:
            # Extraction des métriques avec fallback à zéro
            bookings = int(p.get('bookings_count') or 0)
            displays = int(p.get('display_count') or 0)
            
            # Calcul du score UCB1
            # Si display_count == 0, le score est infini pour forcer l'exploration immédiate (nouveau partenaire)
            if displays == 0:
                score = float('inf')
                logger.debug(f"Partenaire '{p.get('nom')}' : Score infini (Nouvelle exploration).")
            else:
                # Terme d'Exploitation : Performance historique (Taux de conversion)
                exploitation = bookings / displays
                
                # Terme d'Exploration : Incertitude basée sur le volume de données session
                # On utilise log(total + 1) pour éviter l'erreur sur log(0)
                exploration = cls.EXPLORATION_FACTOR * math.sqrt(math.log(total_session_displays + 1) / displays)
                
                score = exploitation + exploration
            
            p_with_score = p.copy()
            p_with_score['ucb1_score'] = score
            ranked_list.append(p_with_score)
        
        # Tri par score décroissant (les scores 'inf' remontent en premier)
        sorted_list = sorted(ranked_list, key=lambda x: x['ucb1_score'], reverse=True)
        
        if sorted_list:
            top_p = sorted_list[0]
            logger.info(f"[RECO] Top recommandé : {top_p.get('nom')} (Score: {top_p.get('ucb1_score')})")
            logger.debug(f"Top recommendation UCB1 : {top_p.get('nom')} score={top_p.get('ucb1_score')}")
            
        return sorted_list

    @staticmethod
    def get_recommendation_badge(partner: Dict[str, Any]) -> str:
        """Retourne un libellé de badge (ex: 'Nouveau' ou 'Suggéré') basé sur le score."""
        score = partner.get('ucb1_score', 0)
        return "Nouveau" if score == float('inf') else "Suggéré"