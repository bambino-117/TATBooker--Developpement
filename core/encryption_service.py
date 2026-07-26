import os
import base64
import logging
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from typing import Optional, Any

logger = logging.getLogger(__name__)

class EncryptionService:
    """Service de chiffrement AES-128 (Fernet) pour la conformité UBO et RGPD."""
    
    SENSITIVE_FIELDS = [
        "ubo_nom", "ubo_dob", "ubo_adresse", "password", "national_number",
        "iban", "rib", "bic", "swift_bic", "api_key"
    ]

    def __init__(self, secret_key: Optional[str] = None):
        print("[DEBUG] encryption_service: Initialisation du service de chiffrement.")
        self._key = secret_key or self._load_or_generate_key()
        self._cipher = Fernet(self._key)

    def _load_or_generate_key(self) -> bytes:
        """Récupère la clé depuis l'environnement ou génère une clé persistante."""
        print("[DEBUG] encryption_service: Recherche de la clé de chiffrement...")
        env_key = os.getenv("TAT_ENC_KEY")
        if env_key:
            print("[DEBUG] encryption_service: Clé trouvée dans les variables d'environnement.")
            return env_key.encode()
        
        # Fallback : Génération si absent (à sécuriser en production via Vault/HSM)
        key_path = os.path.join(os.getcwd(), "secret.key")
        if os.path.exists(key_path):
            with open(key_path, "rb") as f:
                return f.read()
        
        new_key = Fernet.generate_key()
        with open(key_path, "wb") as f:
            f.write(new_key)
        print(f"[DEBUG] encryption_service: Nouvelle clé générée et sauvegardée dans '{key_path}'.")
        logger.warning(f"Nouvelle clé de chiffrement générée : {key_path}. Sécurisez ce fichier.")
        return new_key

    def encrypt(self, data: Any) -> str:
        """Chiffre une donnée en chaîne de caractères."""
        if data is None or data == "":
            return ""
        try:
            print("[DEBUG] encryption_service: Chiffrement d'une donnée sensible.")
            token = self._cipher.encrypt(str(data).encode())
            return token.decode()
        except Exception as e:
            print(f"[ERROR] encryption_service: Échec du chiffrement : {e}")
            logger.error(f"Erreur lors du chiffrement AES : {e}", exc_info=True)
            # Lever l'exception pour éviter de retourner la donnée non chiffrée
            raise

    def decrypt(self, encrypted_data: str) -> str:
        """Déchiffre un token Fernet."""
        if not encrypted_data or not isinstance(encrypted_data, str):
            return encrypted_data
        
        if not encrypted_data.startswith("gAAAA"):  # Préfixe Fernet standard
            return encrypted_data

        try:
            print("[DEBUG] encryption_service: Déchiffrement d'une donnée.")
            decrypted = self._cipher.decrypt(encrypted_data.encode())
            return decrypted.decode()
        except Exception as e:
            print(f"[ERROR] encryption_service: Échec du déchiffrement : {e}")
            logger.warning(f"Déchiffrement impossible. La donnée reste chiffrée : {e}")
            return encrypted_data

    def secure_payload(self, payload: dict) -> dict:
        """Chiffre récursivement les champs sensibles d'un dictionnaire."""
        print("[DEBUG] encryption_service: Sécurisation récursive du payload.")
        for field in self.SENSITIVE_FIELDS:
            if field in payload and payload[field]:
                payload[field] = self.encrypt(payload[field])
            # Gestion des suffixes de la DB
            enc_field = f"{field}_encrypted"
            if enc_field in payload and payload[enc_field]:
                payload[enc_field] = self.encrypt(payload[enc_field])
        return payload

    def expose_payload(self, payload: dict) -> dict:
        """Déchiffre les champs sensibles pour l'affichage UI."""
        print("[DEBUG] encryption_service: Préparation du payload pour l'exposition UI.")
        for field in self.SENSITIVE_FIELDS:
            if field in payload:
                payload[field] = self.decrypt(payload[field])
        return payload