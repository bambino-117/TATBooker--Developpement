import logging
from core.geocoding_service import GeocodingService

logger = logging.getLogger(__name__)

class GeoHandler:
    """Handler pour les services de géolocalisation."""

    def get_coordinates(self, locality: str):
        """
        Endpoint pour récupérer les coordonnées d'une localité.
        """
        if not locality:
            return {"success": False, "error": "La localité est requise."}
        
        coords = GeocodingService.get_coordinates(locality)
        
        if coords:
            return {"success": True, "data": {"lat": coords[0], "lon": coords[1]}}
        else:
            return {"success": False, "error": f"Impossible de trouver les coordonnées pour '{locality}'."}