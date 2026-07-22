import re
import os
import json
import logging
import threading
import ssl
import urllib.request
from urllib.error import URLError, HTTPError
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)


def _fetch_json_from_url(url: str = 'https://ipapi.co/json/') -> dict:
    """Récupère un payload JSON depuis un endpoint HTTPS."""
    request = urllib.request.Request(
        url,
        headers={'User-Agent': 'TATBooker/1.0'}
    )
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, timeout=5, context=context) as response:
        body = response.read().decode('utf-8')
        if response.status != 200:
            raise URLError(f"HTTP {response.status}")
        return json.loads(body)

# Mapping des formats de registration par pays (Objectif 34)
REGISTRATION_FORMATS = {
    'ZA': 'Format ZA (ex: 2021/123456/07)',
    'FR': 'SIRET (14 chiffres)',
    'US': 'EIN (XX-XXXXXXX)',
    'GB': 'VAT Reg No',
    'DE': 'USt-IdNr'
}

def get_registration_format(country_code: str) -> str:
    """Retourne le libellé du format attendu selon le code pays ISO."""
    return REGISTRATION_FORMATS.get(country_code, 'Registration Number')

_is_eu_cache = None

def is_in_europe() -> bool:
    """
    Détecte si l'utilisateur est localisé en Europe (Continent Code 'EU').
    Utilisé pour le Géo-Gating Privacy (Obj 48).
    """
    global _is_eu_cache
    if _is_eu_cache is not None:
        return _is_eu_cache

    logger.info("[VALIDATION] Vérification de la zone géographique (Europe/RGPD)...")
    try:
        data = _fetch_json_from_url("https://ipapi.co/json/")
        _is_eu_cache = data.get('continent_code') == 'EU'
        logger.info(f"[VALIDATION] Continent détecté : {data.get('continent_code')} (Europe: {_is_eu_cache})")
        return _is_eu_cache
    except (URLError, HTTPError, TimeoutError, ValueError) as e:
        logger.warning(f"Échec géo-détection Europe : {e}")
        return False

def detect_country_by_ip() -> str:
    """Détecte le code pays via l'IP publique (Logique déportée de l'UI)."""
    logger.info("[VALIDATION] Détection du pays par IP...")
    try:
        data = _fetch_json_from_url("https://ipapi.co/json/")
        country = data.get('country_code', 'ZA')
        logger.info(f"[VALIDATION] Pays détecté : {country}")
        return country
    except (URLError, HTTPError, TimeoutError, ValueError) as e:
        logger.warning(f"Échec de la géo-détection IP : {e}")
        return 'ZA'

def start_geo_detection_in_thread(callback):
    """Orchestre la détection géo asynchrone (Objectif 34)."""
    def worker():
        logger.debug("[VALIDATION] Thread de géo-détection démarré.")
        country = detect_country_by_ip()
        reg_format = get_registration_format(country)
        # Retour à l'UI via callback
        callback(country, reg_format)
        logger.debug("[VALIDATION] Thread de géo-détection terminé.")

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()

# Regex compilées pour la performance
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
# Support international : +, chiffres, espaces, tirets (7 à 20 car.)
PHONE_REGEX = re.compile(r"^\+?[\d\s\-]{7,20}$")

def is_valid_email(email: str) -> bool:
    """Valide le format d'une adresse email."""
    if not email:
        return False
    return bool(EMAIL_REGEX.match(email))

def is_valid_phone(phone: str) -> bool:
    """Valide le format d'un numéro de téléphone international."""
    if not phone:
        return False
    return bool(PHONE_REGEX.match(phone))

def is_valid_name(name: str, min_length: int = 3) -> bool:
    """Valide que le nom n'est pas vide et respecte une longueur minimale."""
    if not name:
        return False
    return len(name.strip()) >= min_length

def is_not_empty(text: str) -> bool:
    """Validation générique pour les champs obligatoires."""
    return bool(text and text.strip())
def normalize_locality_name(name: str) -> str:
    """
    Normalise le nom d'une localité : suppression des espaces superflus
    et mise en forme (Title Case).
    Ex: "  pariS   " -> "Paris", "port elizabeth" -> "Port Elizabeth".
    """
    if not name:
        return ""
    logger.debug(f"Normalisation de la localité : '{name}'")
    # join(split()) supprime les espaces multiples, les sauts de ligne et les tabulations
    return " ".join(name.split()).title()

def validate_partner_data(nom, loc, phone, email):
    """Valide les règles métier pour les données d'un partenaire."""
    logger.info(f"Validation des données initiée pour le partenaire : {nom}")

    if not is_not_empty(nom) or not is_not_empty(loc) or not is_not_empty(phone):
        logger.warning(f"[VALIDATION ERROR] Champs obligatoires (Nom/Loc/Tel) manquants pour '{nom}'.")
        return False, "Les champs Nom, Ville/Loc. et Téléphone sont obligatoires."
    
    if not is_valid_name(nom):
        logger.warning(f"[VALIDATION ERROR] Nom '{nom}' trop court.")
        return False, "Le nom du partenaire est trop court (min 3 caractères)."

    # Nettoyage préventif via le manager de base de données
    nom = db_mgr.sanitize_input(nom)
    loc = normalize_locality_name(db_mgr.sanitize_input(loc))
    
    if not is_valid_phone(phone):
        logger.warning(f"[VALIDATION ERROR] Format téléphone invalide pour '{nom}': {phone}")
        return False, "Format de téléphone invalide (7 à 20 caractères requis)."

    if email and not is_valid_email(email):
        logger.warning(f"[VALIDATION ERROR] Format email invalide pour '{nom}': {email}")
        return False, "Le format de l'adresse email est invalide."

    logger.info(f"Validation réussie pour le partenaire : {nom}")
    return True, ""

def validate_vat_number(vat_number):
    """Valide le format du numéro de TVA (Standard ZA : 10 chiffres commençant par 4)."""
    if not vat_number:
        return True, ""  # Champ optionnel par défaut

    # Regex : Commence par 4, suivi de 9 chiffres
    vat_regex = r'^4\d{9}$'
    if not re.match(vat_regex, str(vat_number)):
        logger.warning(f"[VALIDATION ERROR] Format TVA invalide : {vat_number}")
        return False, "Format TVA invalide : 10 chiffres commençant par 4 requis."
    
    logger.debug(f"Validation TVA réussie : {vat_number}")
    return True, ""

def format_social_links(social_entries_dict):
    """Transforme le dictionnaire des entrées UI en chaîne formatée pour la DB."""
    social_list = []
    for net, (_, ent) in social_entries_dict.items():
        val = ent.get().strip()
        if val:
            social_list.append(f"{net}: {val}")
    return " | ".join(social_list)

def validate_ics_file(file_path):
    """Vérifie si le fichier est un calendrier iCal valide par son extension."""
    logger.info(f"[VALIDATION] Vérification du fichier ICS : {file_path}")
    if not file_path or not os.path.exists(file_path):
        logger.error(f"[VALIDATION ERROR] Fichier ICS introuvable : {file_path}")
        return False, "Le fichier n'existe pas."
    
    if not file_path.lower().endswith('.ics'):
        logger.warning(f"[VALIDATION ERROR] Extension invalide pour : {file_path}")
        return False, "Format de fichier invalide. Veuillez déposer un fichier .ics."
    
    return True, ""