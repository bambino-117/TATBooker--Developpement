import requests
import logging
from typing import Optional, Tuple, Dict

logger = logging.getLogger(__name__)

class GeocodingService:
    """
    Service pour la géolocalisation d'adresses et de localités.
    Utilise l'API Nominatim d'OpenStreetMap.
    """
    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    USER_AGENT = "TATBooker_Geocoder/1.0"
    TIMEOUT = (3.05, 10)
    
    # Cache en mémoire pour éviter les appels répétés durant une session
    _cache: Dict[str, Optional[Tuple[float, float]]] = {}

    @classmethod
    def get_coordinates(cls, locality: str) -> Optional[Tuple[float, float]]:
        """
        Récupère les coordonnées (latitude, longitude) pour une localité donnée.
        Utilise un cache en mémoire pour accélérer les requêtes répétées.
        """
        if locality in cls._cache:
            logger.debug(f"Coordonnées pour '{locality}' trouvées dans le cache.")
            return cls._cache[locality]

        params = {"q": locality, "format": "json", "limit": 1, "countrycodes": "za"} # Priorise l'Afrique du Sud
        headers = {"User-Agent": cls.USER_AGENT}

        try:
            logger.info(f"Géocodage de '{locality}' via Nominatim...")
            response = requests.get(cls.NOMINATIM_URL, params=params, headers=headers, timeout=cls.TIMEOUT)
            response.raise_for_status()
            data = response.json()
            if data:
                coords = (float(data[0]["lat"]), float(data[0]["lon"]))
                cls._cache[locality] = coords
                return coords
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur de géocodage pour '{locality}': {e}")
        
        cls._cache[locality] = None
        return None