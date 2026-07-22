import logging
from typing import Any, Optional

import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
import core.validation_service as validation_mgr

logger = logging.getLogger(__name__)

class GeoLogicService:
    """
    Service dédié à la logique de détection et de gestion des localités.
    """
    def __init__(self, ui: Optional[Any] = None) -> None:
        self.ui = ui
        print("[DEBUG] geo_logic_service: Initialisation du service GeoLogic.")

    def set_ui_delegate(self, ui: Any) -> None:
        self.ui = ui
        print("[DEBUG] geo_logic_service: Délégué UI injecté.")

    def ensure_localities_defined(self) -> None:
        """
        S'assure que la liste des localités est définie dans les paramètres.
        Si elle est vide, tente de l'auto-détecter depuis les partenaires existants.
        """
        print("[DEBUG] geo_logic_service: Vérification des localités définies.")
        current_cities = settings_mgr.get_setting("Company", "cities_list")

        if not current_cities or current_cities.strip() == "":
            print("[DEBUG] geo_logic_service: Cities_list vide. Lancement de l'extraction des zones.")
            logger.info("Cities_list vide. Lancement de l'algorithme d'extraction des zones...")
            query = "SELECT DISTINCT localite FROM partenaires WHERE localite IS NOT NULL AND localite != ''"
            try:
                results = db_mgr.execute_query(query, fetch=True)
                if results:
                    # Extraction robuste supportant dict (Row factory) ou tuple
                    localities = [str(r['localite'] if hasattr(r, 'keys') else r[0]) for r in results]
                    
                    auto_list = ",".join(localities)
                    settings_mgr.save_setting("Company", "cities_list", auto_list)
                    print(f"[DEBUG] geo_logic_service: Zones détectées et initialisées : {auto_list}.")
                    logger.info(f"Zones détectées et initialisées : {auto_list}")
                    if self.ui and hasattr(self.ui, 'run_on_main_thread'):
                        self.ui.run_on_main_thread(self.ui.show_feedback, "Configuration", 
                                                   f"Auto-détection : {len(localities)} zones identifiées.", "INFO")
            except Exception as e:
                print(f"[ERROR] geo_logic_service: Échec de l'auto-détection des localités : {e}.")
                logger.error(f"Échec de l'auto-détection des localités : {e}")

    def detect_geo_location(self) -> None:
        """
        Détecte la localisation géographique de l'application si le mode offline n'est pas activé.
        """
        if settings_mgr.get_setting("Company", "offline_mode") != "True":
            print("[DEBUG] geo_logic_service: Lancement de la géo-détection IP.")
            if not self.ui:
                return

            if hasattr(self.ui, 'run_on_main_thread'):
                self.ui.run_on_main_thread(self.ui._update_network_activity_count, 1)

            def on_detected(country: str, reg_format: str) -> None:
                if self.ui:
                    self.ui.suggested_reg_format = reg_format
                    print(f"[DEBUG] geo_logic_service: Géo-détection terminée : Format '{reg_format}' ({country}).")
                    logger.info(f"Géo-détection : Format '{reg_format}' ({country})")
                    self.ui.run_on_main_thread(self.ui._update_network_activity_count, -1)

            validation_mgr.start_geo_detection_in_thread(on_detected)
        else:
            print("[DEBUG] geo_logic_service: Mode offline activé, géo-détection ignorée.")
            logger.info("Mode 100% local détecté (offline_mode) : géo-détection ignorée au démarrage.")