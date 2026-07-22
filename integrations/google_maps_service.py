import os
import requests
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class GoogleMapsService:
    """
    Service d'intégration avec Google Places API pour l'enrichissement de données partenaires.
    Objectif 25 : Auto-complétion via Google Business Data. 
    """
    
    BASE_URL_SEARCH = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    BASE_URL_DETAILS = "https://maps.googleapis.com/maps/api/place/details/json"

    # Timeouts centralisés (Objectif 38/55)
    TIMEOUT_GAPS = (3.05, 10)

    @classmethod
    def fetch_google_business_data(cls, query: str) -> Optional[Dict[str, Any]]:
        """
        Recherche un établissement et récupère ses informations détaillées.
        
        :param query: Nom ou recherche textuelle de l'établissement.
        :return: Dictionnaire normalisé pour TATBooker ou None.
        """
        # NOTE: Ce service effectue des appels réseau bloquants.
        # Toujours l'exécuter dans un thread séparé (Obj 55).
        api_key = os.getenv("GOOGLE_MAPS_API_KEY")
        if not api_key:
            logger.error("[GOOGLE_MAPS] Clé API manquante dans l'environnement.")
            return None

        try:
            # Étape 1 : Recherche de l'établissement pour obtenir le Place ID
            search_params = {
                "query": query,
                "key": api_key
            }
            search_resp = requests.get(cls.BASE_URL_SEARCH, params=params, headers=headers, timeout=cls.TIMEOUT_GAPS)
            search_data = search_resp.json()

            if not search_data.get("results"):
                logger.warning(f"[GOOGLE_MAPS] Aucun résultat pour : {query}")
                return None

            place_id = search_data["results"][0]["place_id"]

            # Étape 2 : Récupération des détails via le Place ID
            details_params = {
                "place_id": place_id,
                "fields": "name,formatted_address,formatted_phone_number,website,rating,url",
                "key": api_key
            }
            details_resp = requests.get(cls.BASE_URL_DETAILS, params=details_params, timeout=cls.TIMEOUT_GAPS)
            details_data = details_resp.json().get("result", {})

            if not details_data:
                return None

            # Normalisation vers le schéma TATBooker
            return cls._normalize_google_data(details_data)

        except Exception as e:
            logger.error(f"[GOOGLE_MAPS] Erreur lors de la récupération : {e}", exc_info=True)
            return None

    @staticmethod
    def _normalize_google_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transforme les champs Google API en champs compatibles Formulaire TAT.
        """
        return {
            "nom": data.get("name", ""),
            "adresse": data.get("formatted_address", ""),
            "contact_phone": data.get("formatted_phone_number", ""),
            "map_link": data.get("url", ""),
            "note_moyenne": float(data.get("rating") or 3.0), # Fallback 3.0 si absent
            "description": f"Site web: {data.get('website', 'N/A')}",
            "hashtags": "#google_verified"
        }