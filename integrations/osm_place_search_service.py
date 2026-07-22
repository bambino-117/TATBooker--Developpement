import requests
import logging
from typing import List, Dict, Any, Optional, Tuple
from time import sleep

logger = logging.getLogger(__name__)

class OSMPlaceSearchService:
    """
    Service d'intégration avec OpenStreetMap pour la recherche automatisée de lieux. 
    Utilise Nominatim pour la géolocalisation et Overpass API pour les données de lieux.
    Objectif 41 : Recherche par lieux automatisés avec export vers DB.
    """

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OVERPASS_URL = "https://overpass-api.de/api/interpreter"
    USER_AGENT = "TATBooker_OSM_Explorer/1.0"
    
    # Timeouts sécurisés (connect, read) - Objectif 38/55
    TIMEOUT_NOMINATIM = (3.05, 10)
    TIMEOUT_OVERPASS = (5, 45)

    @classmethod
    def search_places(cls, city: str, amenity: str, radius_km: int = 5) -> List[Dict[str, Any]]:
        """
        Recherche des lieux d'un type donné autour d'une ville.

        :param city: Nom de la ville.
        :param amenity: Type de lieu (ex: "restaurant", "hotel").
        :param radius_km: Rayon de recherche en km.
        :return: Liste de dictionnaires avec données des lieux.
        """
        logger.info(f"Recherche de {amenity} autour de {city} (rayon {radius_km}km)...")

        # Étape 1: Obtenir les coordonnées de la ville
        coords = cls._get_city_coordinates(city)
        if not coords:
            logger.error(f"Impossible de géolocaliser la ville: {city}")
            return []

        lat, lon = coords
        radius_m = radius_km * 1000  # Convertir en mètres

        # Étape 2: Récupérer les lieux via Overpass
        places_data = cls._fetch_places(lat, lon, amenity, radius_m)
        if not places_data:
            logger.warning(f"Aucun lieu trouvé pour {amenity} autour de {city}")
            return []

        # Étape 3: Normaliser les données
        places = []
        for element in places_data.get("elements", []):
            place = cls._normalize_place_data(element, amenity)
            if place:
                places.append(place)

        logger.info(f"{len(places)} lieux trouvés.")
        return places

    @classmethod
    def _get_city_coordinates(cls, city: str) -> Optional[Tuple[float, float]]:
        """
        Récupère les coordonnées (lat, lon) d'une ville via Nominatim.
        """
        params = {
            "city": city,
            "format": "json",
            "limit": 1
        }
        headers = {"User-Agent": cls.USER_AGENT}

        try:
            response = requests.get(cls.NOMINATIM_URL, params=params, headers=headers, timeout=cls.TIMEOUT_NOMINATIM)
            response.raise_for_status()
            data = response.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
        except requests.exceptions.Timeout:
            logger.error(f"[OSM] Timeout lors de la géolocalisation de la ville : {city}")
        except Exception as e:
            logger.error(f"[OSM] Erreur lors de la géolocalisation: {e}")

        return None

    @classmethod
    def _fetch_places(cls, lat: float, lon: float, amenity: str, radius_m: int) -> Optional[Dict[str, Any]]:
        """
        Récupère les lieux via Overpass API.
        """
        query = f"""
        [out:json];
        (
          node["amenity"="{amenity}"](around:{radius_m},{lat},{lon});
          way["amenity"="{amenity}"](around:{radius_m},{lat},{lon});
          relation["amenity"="{amenity}"](around:{radius_m},{lat},{lon});
        );
        out center;
        """

        try:
            response = requests.post(cls.OVERPASS_URL, data={"data": query}, timeout=cls.TIMEOUT_OVERPASS)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            logger.error("[OSM] Timeout Overpass API - Requête trop lourde ou serveur saturé.")
        except Exception as e:
            logger.error(f"[OSM] Erreur Overpass API: {e}")
            return None

    @classmethod
    def _normalize_place_data(cls, element: Dict[str, Any], amenity: str) -> Optional[Dict[str, Any]]:
        """
        Normalise les données d'un élément Overpass au format TATBooker.
        """
        tags = element.get("tags", {})
        if not tags.get("name"):
            return None  # Ignorer les lieux sans nom

        # Coordonnées
        lat = element.get("lat") or element.get("center", {}).get("lat")
        lon = element.get("lon") or element.get("center", {}).get("lon")
        if not lat or not lon:
            return None

        # Adresse
        address_parts = []
        if tags.get("addr:street"):
            address_parts.append(tags["addr:street"])
        if tags.get("addr:city"):
            address_parts.append(tags["addr:city"])
        if tags.get("addr:country"):
            address_parts.append(tags["addr:country"])
        address = ", ".join(address_parts) if address_parts else "Adresse inconnue"

        return {
            "nom": tags["name"],
            "type": amenity,
            "localisation": address,
            "latitude": lat,
            "longitude": lon,
            "description": tags.get("description", ""),
            "phone": tags.get("phone", ""),
            "website": tags.get("website", ""),
            "outil": "OSM_Auto"
        }