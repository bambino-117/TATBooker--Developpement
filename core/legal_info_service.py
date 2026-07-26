import json
import logging
import os
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class LegalInfoService:
    """
    Service pour lire et fournir les informations légales et fiscales
    à partir du fichier de configuration JSON.
    """
    _instance = None
    _data: Dict[str, Any] = {}

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(LegalInfoService, cls).__new__(cls)
        return cls._instance

    def __init__(self, config_path: str = 'assets/config/legal_info_sources.json'):
        if not self._data:
            logger.info(f"Initialisation du LegalInfoService avec le fichier : {config_path}")
            self._load_data(config_path)

    def _load_data(self, config_path: str):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self._data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error(f"Impossible de charger ou parser le fichier legal_info_sources.json: {e}")
            self._data = {"continents": []}

    def get_info_for_country(self, country_code: str) -> Optional[Dict[str, Any]]:
        """
        Recherche les informations légales pour un code pays spécifique.
        """
        country_code_upper = country_code.upper()
        for continent in self._data.get("continents", []):
            if country_code_upper in continent.get("countries", {}):
                return continent["countries"][country_code_upper]
        logger.warning(f"Aucune information légale trouvée pour le code pays : {country_code_upper}")
        return None