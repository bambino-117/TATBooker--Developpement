import logging
from typing import Any, List, Dict
import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
import core.pricing_service as pricing_mgr
import core.invoice_service as invoice_mgr

logger = logging.getLogger(__name__)

class SyncService:
    """
    Service orchestrant la synchronisation et le rafraîchissement des données 
    entre la base de données et l'interface utilisateur. 
    """
    def __init__(self) -> None:
        print("[DEBUG] sync_service: Initialisation du service de synchronisation.")

    def refresh_app_data(self, ui: Any) -> None:
        """Orchestre le rafraîchissement global des données et de l'UI."""
        if not ui:
            return

        print("[DEBUG] sync_service: Synchronisation globale des données lancée.")
        logger.info("[SYNC] Synchronisation globale des données lancée.")
        try:
            # 1. Disponibilités (Injection d'état UI conditionnelle)
            if hasattr(ui, 'disponibilites'):
                rows = db_mgr.get_all_availabilities() or []
                # Conversion sécurisée supportant dict (Row factory) ou tuple
                dispos = []
                for r in rows:
                    if hasattr(r, 'keys'): # sqlite3.Row
                        dispos.append({
                            "nom": r.get('nom') or r.get('partenaire_nom') or "Inconnu",
                            "date_debut": r.get('start') or r.get('date_debut'),
                            "date_fin": r.get('end') or r.get('date_fin')
                        })
                    else:
                        dispos.append({"nom": r[0], "date_debut": r[1], "date_fin": r[2]})
                
                # Mise à jour sécurisée sur le thread principal
                if hasattr(ui, 'run_on_main_thread'):
                    ui.run_on_main_thread(lambda: setattr(ui, 'disponibilites', dispos))
                else:
                    ui.disponibilites = dispos

            # 2. Statistiques de Chiffre d'Affaires (Dashboard)
            role = getattr(ui, 'current_user_role', None)
            if role in ['Admin', 'Company']:
                # Rafraîchit les stats de revenus dans le moteur
                invoice_mgr.get_revenue_stats()
                if hasattr(ui, 'dashboard_tab_obj'):
                    ui.run_on_main_thread(ui.dashboard_tab_obj._load_revenue_stats)

            # 3. Rafraîchissement des composants UI (Point critique de l'affichage)
            if hasattr(ui, 'charger_donnees_existantes'):
                ui.run_on_main_thread(ui.charger_donnees_existantes)

            # 4. Mise à jour des devises
            self.update_currency_display(ui)
            
            print("[DEBUG] sync_service: Données synchronisées avec succès.")
            logger.info("[SYNC] Données synchronisées avec succès.")
        except Exception as e:
            print(f"[ERROR] sync_service: Erreur critique lors de la synchronisation : {e}")
            logger.error(f"[SYNC] Erreur critique lors de la synchronisation : {e}", exc_info=True)

    def update_currency_display(self, ui: Any) -> None:
        """Met à jour les symboles monétaires dans l'UI."""
        if not ui:
            return
            
        print("[DEBUG] sync_service: Mise à jour de l'affichage des devises.")
        code = settings_mgr.get_setting("Company", "currency_main") or "EUR"
        symbol = pricing_mgr.get_currency_symbol(code)
        
        # Mise à jour du formulaire si présent
        if hasattr(ui, 'form_tab_obj') and hasattr(ui.form_tab_obj, 'update_currency_labels'):
            ui.run_on_main_thread(ui.form_tab_obj.update_currency_labels, symbol)