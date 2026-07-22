import logging
from typing import Dict, Any, List

import datas.partner_service as ps_mgr
import core.invoice_service as invoice_mgr

logger = logging.getLogger(__name__)

class AnalyticsService:
    """
    Service dédié au calcul et à l'agrégation des statistiques pour le tableau de bord.
    """
    def __init__(self) -> None:
        print("[DEBUG] analytics_service: Initialisation du service Analytics.")

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """
        Calcule les statistiques globales pour le tableau de bord.
        """
        print("[DEBUG] analytics_service: Calcul des statistiques du tableau de bord.")
        partners_count = len(ps_mgr.get_all_partners())
        print(f"[DEBUG] analytics_service: {partners_count} partenaires identifiés.")
        
        revenue_value = "0 ZAR"
        try:
            revenue_data = invoice_mgr.get_revenue_stats()
            total_revenue = 0
            if isinstance(revenue_data, list):
                total_revenue = sum(float(row.get('ca_total') or 0) for row in revenue_data)
            
            revenue_value = f"{total_revenue:,.0f} ZAR"
            print(f"[DEBUG] analytics_service: Revenu total agrégé : {revenue_value}.")
        except Exception as e:
            print(f"[ERROR] analytics_service: Échec du calcul des statistiques : {e}")
            logger.error(f"Erreur lors du calcul des statistiques de revenus : {e}")
    
        return {"revenue": revenue_value, "active_tours": 12, "partners_count": partners_count}