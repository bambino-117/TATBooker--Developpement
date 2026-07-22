import shutil
import os
import logging
from pathlib import Path
from typing import Tuple

logger = logging.getLogger(__name__)

# Résolution absolue du stockage (Objectif 54)
BASE_DIR = Path(__file__).resolve().parent.parent
CALENDAR_STORAGE = os.path.join(BASE_DIR, "data", "calendars")

def process_dropped_ics(raw_data: str, partner_name: str) -> Tuple[bool, str]:
    """
    Traite les données brutes issues d'un événement Drag & Drop. 
    Nettoie le chemin et enregistre le fichier localement dans le stockage projet.
    """
    # Nettoyage du chemin (TkinterDnD2 entoure de {} si le chemin contient des espaces)
    file_path = raw_data.strip('{}')
    
    if not os.path.exists(file_path):
        return False, "Le fichier source est introuvable."

    # Validation du format (Sécurité)
    if not file_path.lower().endswith('.ics'):
        logger.warning(f"Tentative d'importation de format invalide : {file_path}")
        return False, "Seuls les fichiers de calendrier (.ics) sont acceptés."

    try:
        # Création du dossier de stockage si inexistant
        if not os.path.exists(CALENDAR_STORAGE):
            os.makedirs(CALENDAR_STORAGE, exist_ok=True)
            logger.info(f"Création du répertoire de stockage : {CALENDAR_STORAGE}")

        # Génération d'un nom de fichier sécurisé basé sur le partenaire
        clean_name = partner_name.lower().replace(" ", "_")
        filename = f"{clean_name}_calendar.ics"
        dest_path = os.path.join(CALENDAR_STORAGE, filename)

        # Copie physique vers le stockage interne du projet
        shutil.copy2(file_path, dest_path)
        
        logger.info(f"Calendrier ICS importé avec succès pour {partner_name} : {dest_path}")
        return True, dest_path

    except Exception as e:
        error_msg = f"Erreur lors de l'importation du fichier ICS : {str(e)}"
        logger.error(error_msg)
        return False, error_msg