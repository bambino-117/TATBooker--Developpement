"""
Service de formatage des données utilisateur selon le pays de l'entreprise.
Gère les formats de numéro national et téléphone professionnel.
"""
import logging
import re
from typing import Tuple, Optional

logger = logging.getLogger(__name__)

# Formats par pays
COUNTRY_FORMATS = {
    "BE": {  # Belgique
        "national_number": {
            "format": "##.##.##-###.##",
            "placeholder": "00.00.00-000.00",
            "regex": r"^\d{2}\.\d{2}\.\d{2}-\d{3}\.\d{2}$",
            "length": 11
        },
        "phone": {
            "format": "+32 ### ## ## ##",
            "placeholder": "+32 XXX XX XX XX",
            "regex": r"^\+32\s\d{3}\s\d{2}\s\d{2}\s\d{2}$"
        }
    },
    "FR": {  # France
        "national_number": {
            "format": "# ## ## ## ### ### ##",
            "placeholder": "1 00 00 00 000 000 00",
            "regex": r"^\d\s\d{2}\s\d{2}\s\d{2}\s\d{3}\s\d{3}\s\d{2}$",
            "length": 15
        },
        "phone": {
            "format": "+33 # ## ## ## ##",
            "placeholder": "+33 X XX XX XX XX",
            "regex": r"^\+33\s\d\s\d{2}\s\d{2}\s\d{2}\s\d{2}$"
        }
    },
    "NL": {  # Pays-Bas
        "national_number": {
            "format": "########",
            "placeholder": "00000000",
            "regex": r"^\d{8,9}$",
            "length": 9
        },
        "phone": {
            "format": "+31 ## ### ####",
            "placeholder": "+31 XX XXX XXXX",
            "regex": r"^\+31\s\d{2}\s\d{3}\s\d{4}$"
        }
    },
    "ZA": {  # Afrique du Sud
        "national_number": {
            "format": "##########",
            "placeholder": "0000000000",
            "regex": r"^\d{10,13}$",
            "length": 13
        },
        "phone": {
            "format": "+27 ## ### ####",
            "placeholder": "+27 XX XXX XXXX",
            "regex": r"^\+27\s\d{2}\s\d{3}\s\d{4}$"
        }
    },
    "US": {  # États-Unis
        "national_number": {
            "format": "###-##-####",
            "placeholder": "000-00-0000",
            "regex": r"^\d{3}-\d{2}-\d{4}$",
            "length": 9
        },
        "phone": {
            "format": "+1 (###) ###-####",
            "placeholder": "+1 (XXX) XXX-XXXX",
            "regex": r"^\+1\s\(\d{3}\)\s\d{3}-\d{4}$"
        }
    }
}

def get_country_format(country_code: str, field_type: str) -> dict:
    """
    Récupère le format pour un pays et un type de champ.
    
    Args:
        country_code: Code pays (BE, FR, NL, ZA, US)
        field_type: Type de champ ('national_number' ou 'phone')
    
    Returns:
        dict: Configuration du format
    """
    print(f"[DEBUG] user_format_service: Récupération du format pour '{country_code}' et '{field_type}'.")
    return COUNTRY_FORMATS.get(country_code, COUNTRY_FORMATS["BE"]).get(field_type, {})

def validate_national_number(value: str, country_code: str) -> Tuple[bool, str]:
    """
    Valide un numéro national selon le format du pays.
    
    Args:
        value: Numéro à valider
        country_code: Code pays
    
    Returns:
        tuple: (is_valid, error_message)
    """
    print(f"[DEBUG] user_format_service: Validation numéro national '{value}' pour '{country_code}'.")
    format_config = get_country_format(country_code, "national_number")
    
    if not value:
        logger.warning(f"Numéro national requis pour {country_code}.")
        return False, "Le numéro national est requis"
    
    regex = format_config.get("regex")
    if regex and not re.match(regex, value):
        placeholder = format_config.get("placeholder", "")
        print(f"[ERROR] user_format_service: Format numéro national invalide pour '{country_code}'. Attendu : {placeholder}.")
        logger.warning(f"Format numéro national invalide pour {country_code}. Attendu : {placeholder}.")
        return False, f"Format invalide. Attendu : {placeholder}"
    
    return True, ""

def validate_phone(value: str, country_code: str) -> Tuple[bool, str]:
    """
    Valide un numéro de téléphone selon le format du pays.
    
    Args:
        value: Numéro à valider
        country_code: Code pays
    
    Returns:
        tuple: (is_valid, error_message)
    """
    print(f"[DEBUG] user_format_service: Validation téléphone '{value}' pour '{country_code}'.")
    format_config = get_country_format(country_code, "phone")
    
    if not value:
        logger.warning(f"Téléphone professionnel requis pour {country_code}.")
        return False, "Le téléphone professionnel est requis"
    
    regex = format_config.get("regex")
    if regex and not re.match(regex, value):
        placeholder = format_config.get("placeholder", "")
        print(f"[ERROR] user_format_service: Format téléphone invalide pour '{country_code}'. Attendu : {placeholder}.")
        logger.warning(f"Format téléphone invalide pour {country_code}. Attendu : {placeholder}.")
        return False, f"Format invalide. Attendu : {placeholder}"
    
    return True, ""

def format_national_number(value: str, country_code: str) -> str:
    """
    Formate automatiquement un numéro national pendant la saisie.
    
    Args:
        value: Numéro brut (chiffres uniquement)
        country_code: Code pays
    
    Returns:
        str: Numéro formaté
    """
    if value is None: return ""
    print(f"[DEBUG] user_format_service: Formatage numéro national '{value}' pour '{country_code}'.")
    
    # Retirer tous les caractères non-numériques
    digits = re.sub(r'\D', '', value)
    
    format_config = get_country_format(country_code, "national_number")
    format_str = format_config.get("format", "")
    
    # Appliquer le format
    result = ""
    digit_index = 0
    
    for char in format_str:
        if char == '#' and digit_index < len(digits):
            result += digits[digit_index]
            digit_index += 1
        elif char != '#':
            result += char
    
    return result

def format_phone(value: str, country_code: str) -> str:
    """
    Formate automatiquement un numéro de téléphone pendant la saisie.
    
    Args:
        value: Numéro brut (chiffres uniquement)
        country_code: Code pays
    
    Returns:
        str: Numéro formaté
    """
    if value is None: return ""
    print(f"[DEBUG] user_format_service: Formatage téléphone '{value}' pour '{country_code}'.")
    
    # Retirer tous les caractères non-numériques
    digits = re.sub(r'\D', '', value)
    
    format_config = get_country_format(country_code, "phone")
    format_str = format_config.get("format", "")
    
    # Appliquer le format
    result = ""
    digit_index = 0
    
    for char in format_str:
        if char == '#' and digit_index < len(digits):
            result += digits[digit_index]
            digit_index += 1
        elif char != '#':
            result += char
    
    return result

def generate_email(first_name: str, last_name: str, company_name: str = "tatbooker") -> str:
    """
    Génère un email professionnel au format prénom.nom@company.tatbooker.
    
    Args:
        first_name: Prénom
        last_name: Nom
        company_name: Nom de l'entreprise
    
    Returns:
        str: Email formaté
    """
    print(f"[DEBUG] user_format_service: Génération email pour '{first_name} {last_name}' chez '{company_name}'.")
    # Normaliser les noms (minuscules, sans accents, sans espaces)
    first = re.sub(r'[^a-z]', '', (first_name or "").lower().strip())
    last = re.sub(r'[^a-z]', '', (last_name or "").lower().strip())
    
    return f"{first}.{last}@{company_name}.com"
