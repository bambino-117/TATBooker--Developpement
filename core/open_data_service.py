import csv
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class OpenDataService:
    """
    Service pour l'ingestion et le parsing de datasets externes (Kaggle, OpenData).
    Objectif 25 : Expansion vers des sources de données tierces.
    """

    def __init__(self) -> None:
        print("[DEBUG] open_data_service: Initialisation du service OpenData.")

    @staticmethod
    def parse_kaggle_travel_csv(file_path: str, mapping: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        """
        Parse un fichier CSV issu de Kaggle et le convertit au format partenaire TATBooker.
        
        :param file_path: Chemin vers le fichier CSV.
        :param mapping: Dictionnaire optionnel pour mapper les colonnes (ex: {'Hotel Name': 'nom'}).
        :return: Liste de dictionnaires normalisés.
        """
        print(f"[DEBUG] open_data_service: Ingestion du CSV Kaggle : {file_path}")
        logger.info(f"[OPEN DATA] Ingestion du CSV Kaggle : {file_path}")
        if not Path(file_path).exists():
            print(f"[ERROR] open_data_service: Dataset introuvable : {file_path}")
            logger.error(f"[OPEN DATA] Dataset introuvable : {file_path}")
            return []

        # Mapping par défaut pour les datasets classiques de type "Travel/Hotels"
        default_mapping = {
            'Name': 'nom',
            'Type': 'type',
            'City': 'localisation',
            'Price': 'prix_public',
            'Description': 'description',
            'Image_URL': 'logo_url'
        }
        active_mapping = mapping or default_mapping
        
        partners_to_import = []
        
        try:
            with open(file_path, mode='r', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                logger.debug(f"[OPEN DATA] Lecture des colonnes : {reader.fieldnames}")
                for row in reader:
                    # Sécurisation du prix (Obj 25)
                    raw_price = str(row.get(active_mapping.get('Price', 'Price'), '0'))
                    clean_price = "".join(filter(lambda x: x.isdigit() or x == '.', raw_price))
                    
                    partner = {
                        'nom': row.get(active_mapping.get('Name', 'Name'), 'Nouveau Partenaire'),
                        'type': row.get(active_mapping.get('Type', 'Type'), 'Logement'),
                        'outil': 'Manual',  # Par défaut pour l'import OpenData
                        'localisation': row.get(active_mapping.get('City', 'City'), 'Inconnue'),
                        'prix_public': float(clean_price) if clean_price else 0.0,
                        'prix_tat': 0.0,  # Sera calculé via PricingService lors de l'enregistrement
                        'description': row.get(active_mapping.get('Description', 'Description'), ''),
                        'logo_url': row.get(active_mapping.get('Image_URL', 'Image_URL'), ''),
                        'bookings_count': 0,
                        'display_count': 0
                    }
                    partners_to_import.append(partner)
                    
            print(f"[DEBUG] open_data_service: {len(partners_to_import)} entrées normalisées avec succès.")
            logger.info(f"[OPEN DATA] {len(partners_to_import)} entrées normalisées avec succès.")
            return partners_to_import
            
        except Exception as e:
            print(f"[ERROR] open_data_service: Erreur fatale lors du parsing CSV : {e}")
            logger.error(f"[OPEN DATA] Erreur fatale lors du parsing CSV : {e}")
            return []

    @staticmethod
    def parse_atb_csv(file_path: str) -> List[Dict[str, Any]]:
        """
        Parseur spécialisé pour les exports Africa Travel Book (ATB).
        Mapping : Partner Name -> nom, Category -> type, Region -> localisation, 
        Rate -> prix_public, Short Description -> description, Media -> logo_url.
        """
        atb_mapping = {
            'Name': 'Partner Name',
            'Type': 'Category',
            'City': 'Region',
            'Price': 'Rate',
            'Description': 'Short Description',
            'Image_URL': 'Media'
        }
        return OpenDataService.parse_kaggle_travel_csv(file_path, mapping=atb_mapping)

    @staticmethod
    def parse_atb_json(file_path: str) -> List[Dict[str, Any]]:
        """
        Parse les données JSON issues du scraping Africa Travel Book.
        """
        print(f"[DEBUG] open_data_service: Ingestion du JSON ATB : {file_path}")
        logger.info(f"[OPEN DATA] Ingestion du JSON ATB : {file_path}")
        if not Path(file_path).exists():
            print(f"[ERROR] open_data_service: Fichier JSON ATB introuvable : {file_path}")
            logger.error(f"[OPEN DATA] Fichier JSON ATB introuvable : {file_path}")
            return []

        partners_to_import = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # Si le JSON est une liste d'objets, ou un objet avec une clé 'results'
            items = data if isinstance(data, list) else data.get('results', [])

            for item in items:
                # Nettoyage du prix (enlève les devises si présentes)
                raw_price = str(item.get('rate', '0'))
                clean_price = "".join(filter(lambda x: x.isdigit() or x == '.', raw_price))
                logger.debug(f"Nettoyage prix ATB : '{raw_price}' -> '{clean_price}'")
                
                partner = {
                    'nom': item.get('partner_name', 'ATB Partner'),
                    'type': item.get('category', 'Logement'),
                    'outil': 'Manual',
                    'localisation': item.get('region', 'Inconnue'),
                    'prix_public': float(clean_price) if clean_price else 0.0,
                    'prix_tat': 0.0,
                    'description': item.get('description', ''),
                    'logo_url': item.get('media_url', ''),
                    'bookings_count': 0,
                    'display_count': 0
                }
                partners_to_import.append(partner)

            print(f"[DEBUG] open_data_service: Import JSON ATB réussi : {len(partners_to_import)} entrées.")
            logger.info(f"[OPEN DATA] Import JSON ATB réussi : {len(partners_to_import)} entrées.")
            return partners_to_import
        except Exception as e:
            print(f"[ERROR] open_data_service: Erreur fatale lors du parsing JSON ATB : {e}")
            logger.error(f"[OPEN DATA] Erreur fatale lors du parsing JSON ATB : {e}")
            return []