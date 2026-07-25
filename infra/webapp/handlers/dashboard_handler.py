import logging
from typing import Any, Dict, Optional

import datas.partner_service as partner_service
logger = logging.getLogger(__name__)

class DashboardHandler:
    """
    Handler spécialisé pour les actions et données du Dashboard.
    Phase 8 de l'Objectif 64.
    """
    def __init__(self, service_locator: Any, ui_delegate: Any):
        self.service_locator = service_locator
        self._ui = ui_delegate
        print("[DashboardHandler] Initialisé.")
        logger.debug("[DashboardHandler] Instance créée.")

    def get_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques agrégées pour le dashboard."""
        print("[DashboardHandler] get_stats appelé.")
        logger.info("[DashboardHandler] Récupération des statistiques et alertes du dashboard.")
        
        # Récupération des statistiques principales
        analytics_service = self.service_locator.get('analytics_service')
        stats = analytics_service.get_dashboard_stats() if analytics_service else {}

        # Ajout du dernier partenaire
        last_partner = partner_service.get_last_added_partner()
        if last_partner:
            stats['last_added_partner'] = last_partner

        # Récupération des alertes administratives
        alerts = {}
        session_manager = self.service_locator.get('session_manager')
        current_role = session_manager.role if session_manager else None

        if current_role in ['Admin', 'Company']:
            user_service = self.service_locator.get('user_service')
            if user_service:
                users_without_id = user_service.get_users_without_employee_id()
                if users_without_id:
                    alerts['users_without_id'] = {
                        'count': len(users_without_id),
                        'users': users_without_id[:5] # Limite à 5 pour l'affichage
                    }
        
        stats['alerts'] = alerts
        return stats

    def end_session(self, data: Dict[str, Any]) -> bool:
        """Sauvegarde l'état de la session utilisateur."""
        print(f"[DashboardHandler] end_session appelé avec l'état : {data.get('state')}")
        logger.info("[DashboardHandler] Sauvegarde de l'état de la session.")
        
        # Utilisation du service locator pour accéder aux services requis
        session_state_service = self.service_locator.get('session_state_service')
        session_manager = self.service_locator.get('session_manager')
        user_id = session_manager.user_id if session_manager else None

        if user_id and session_state_service:
            return session_state_service.save_session_state(user_id, data.get('state', {}))
        
        logger.error("[DashboardHandler] Impossible de sauvegarder la session: service ou utilisateur non trouvé.")
        return False