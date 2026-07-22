import json
import hmac
import hashlib
import os
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

LICENSE_FILE = "licence.txt"
SECRET_KEY = b"TAT-SECURE-KEY-2026" # Devrait idéalement être chargé via security_service

# Cache mémoire pour éviter les accès disque excessifs au démarrage
_cached_license = None

def _calculate_signature(data: Dict[str, Any]) -> str:
    """Calcule la signature HMAC-SHA256 des données de licence (sans le champ signature)."""
    data_copy = data.copy()
    data_copy.pop("signature", None)
    encoded_data = json.dumps(data_copy, sort_keys=True).encode()
    return hmac.new(SECRET_KEY, encoded_data, hashlib.sha256).hexdigest()

def load_license(force_reload: bool = False) -> Tuple[bool, Dict[str, Any]]:
    """Charge et vérifie l'intégrité de la licence."""
    global _cached_license
    if _cached_license and not force_reload:
        return True, _cached_license

    print(f"[DEBUG] license_service: Chargement de la licence depuis '{LICENSE_FILE}'.")
    if not os.path.exists(LICENSE_FILE):
        print(f"[ERROR] license_service: Fichier '{LICENSE_FILE}' introuvable.")
        logger.error(f"Fichier de licence {LICENSE_FILE} introuvable.")
        return False, {}

    try:
        with open(LICENSE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Vérification de la signature
        expected_sig = _calculate_signature(data)
        if not hmac.compare_digest(data.get("signature", ""), expected_sig):
            logger.critical("⚠ Violation d'intégrité : La signature de la licence est invalide !")
            return False, {}
            
        _cached_license = data
        return True, data
    except Exception as e:
        logger.error(f"Erreur lors du chargement de la licence : {e}")
        return False, {}

def can_add_user(role: str) -> bool:
    """Vérifie si un siège est disponible pour le rôle spécifié."""
    print(f"[DEBUG] license_service: Vérification des quotas pour le rôle : {role}.")
    success, data = load_license()
    if not success:
        print("[ERROR] license_service: Impossible de vérifier les quotas (Licence invalide).")
        return False

    # Mapping des rôles système vers les catégories de licence
    role_map = {
        "Company": "master",
        "Editor": "editor",
        "Employee": "slave"
    }
    
    license_category = role_map.get(role)
    if not license_category:
        print(f"[DEBUG] license_service: Rôle {role} hors quota (Admin).")
        return role == "Admin" # Admin est hors quota

    seats = data.get("seats", {}).get(license_category, {})
    used = seats.get("used", 0)
    max_seats = seats.get("max", 0)
    
    allowed = used < max_seats
    if allowed:
        logger.info(f"Siège disponible : {used}/{max_seats} pour {license_category}.")
    else:
        logger.warning(f"Quota de licence atteint pour {license_category} ({used}/{max_seats}).")
        
    return allowed

def get_seat_info() -> Dict[str, str]:
    """Retourne un dictionnaire formaté pour l'affichage UI (ex: '4/5')."""
    success, data = load_license()
    if not success:
        return {"master": "N/A", "editor": "N/A", "slave": "N/A"}

    res = {}
    for cat in ["master", "editor", "slave"]:
        s = data.get("seats", {}).get(cat, {"used": 0, "max": 0})
        res[cat] = f"{s.get('used', 0)}/{s.get('max', 0)}"
    return res

def increment_seat_count(role: str) -> bool:
    """Incrémente le compteur de sièges utilisés après une création d'utilisateur réussie."""
    print(f"[DEBUG] license_service: Incrémentation du compteur de sièges pour : {role}.")
    success, data = load_license()
    if not success: 
        print("[ERROR] license_service: Échec de l'incrémentation : Licence invalide.")
        return False

    role_map = {"Company": "master", "Editor": "editor", "Employee": "slave"}
    cat = role_map.get(role)
    if not cat:
        print(f"[DEBUG] license_service: Pas d'incrément nécessaire pour {role}.")
        return True # Admin

    # Accès sécurisé pour éviter KeyError
    seats = data.setdefault("seats", {})
    cat_info = seats.setdefault(cat, {"used": 0, "max": 0})
    cat_info["used"] = cat_info.get("used", 0) + 1
    
    data["signature"] = _calculate_signature(data)

    try:
        with open(LICENSE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        
        # Invalidation du cache pour forcer la relecture au prochain accès
        load_license(force_reload=True)
        logger.info(f"Licence : Compteur de sièges mis à jour pour {cat} (+1).")
        return True
    except Exception as e:
        print(f"[ERROR] license_service: Échec de la mise à jour de licence : {e}")
        logger.error(f"Échec de la mise à jour du fichier de licence : {e}")
        return False