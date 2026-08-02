import logging
from typing import Dict, Any, List

import datas.partner_service as partner_service
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

class AnalyticsService:
    """
    Service dédié au calcul et à l'agrégation des statistiques pour le tableau de bord.
    """
    def __init__(self) -> None:
        logger.info("AnalyticsService initialisé.")

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """
        Calcule les statistiques globales pour le tableau de bord.
        """
        logger.info("Calcul des statistiques du tableau de bord.")
        try:
            # Utilisation de la table tours_valides qui contient maintenant les prix
            partner_count = len(partner_service.get_all_partners())
            tour_count = db_mgr.execute_query("SELECT COUNT(*) FROM tours_valides WHERE status = 'Confirmé'", fetch=True)[0][0]
            total_revenue_result = db_mgr.execute_query("SELECT SUM(total_price) FROM tours_valides WHERE status = 'Confirmé'", fetch=True)
            total_revenue = total_revenue_result[0][0] if total_revenue_result and total_revenue_result[0][0] is not None else 0.0

            return {"total_revenue": total_revenue, "tour_count": tour_count, "partner_count": partner_count}
        except Exception as e:
            logger.error(f"Erreur lors du calcul des statistiques du dashboard : {e}", exc_info=True)
            return {"total_revenue": 0, "tour_count": 0, "partner_count": 0}

    def get_monthly_revenue(self) -> List[Dict[str, Any]]:
        """
        Calcule le chiffre d'affaires total par mois pour les tours confirmés.
        """
        try:
            logger.info("Calcul du chiffre d'affaires mensuel...")
            query = """
                SELECT
                    strftime('%Y-%m', housing_start) as month,
                    SUM(total_price) as revenue
                FROM
                    tours_valides
                WHERE
                    status = 'Confirmé' AND housing_start IS NOT NULL
                GROUP BY
                    month
                ORDER BY
                    month ASC;
            """
            # Utilise dict_factory pour obtenir une liste de dictionnaires
            revenue_data = db_mgr.execute_query(query, fetch='all', dict_factory=True)
            logger.info(f"{len(revenue_data) if revenue_data else 0} mois de revenus calculés.")
            return revenue_data
        except Exception as e:
            logger.error(f"Échec du calcul du chiffre d'affaires mensuel : {e}", exc_info=True)
            return []