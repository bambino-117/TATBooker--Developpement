import os
import hashlib
import logging
from cryptography.fernet import Fernet

logger = logging.getLogger(__name__)

class SecurityService:
    """Gère l'intégrité du fichier .env et le chiffrement des secrets."""
    
    ENV_PATH = ".env"
    HASH_PATH = ".env.hash"
    KEY_PATH = "secret.key"

    @staticmethod
    def generate_key():
        """Génère une clé de chiffrement si elle n'existe pas."""
        print("[DEBUG] security_service: Vérification de la clé de chiffrement.")
        try:
            if not os.path.exists(SecurityService.KEY_PATH):
                logger.info("[SECURITY] Génération d'une nouvelle clé de chiffrement (secret.key)...")
                key = Fernet.generate_key()
                with open(SecurityService.KEY_PATH, "wb") as key_file:
                    key_file.write(key)
                logger.info("[SECURITY] Nouvelle clé de chiffrement générée.")
            else:
                logger.debug("[SECURITY] Clé de chiffrement déjà existante.")
        except IOError as e:
            print(f"[ERROR] security_service: Impossible de générer/sauvegarder la clé : {e}.")
            logger.critical(f"[SECURITY ERROR] Impossible de générer/sauvegarder la clé de chiffrement : {e}")
            raise

    @staticmethod
    def _get_key():
        try:
            with open(SecurityService.KEY_PATH, "rb") as f:
                return f.read()
        except FileNotFoundError:
            print(f"[ERROR] security_service: Clé '{SecurityService.KEY_PATH}' introuvable.")
            logger.critical(f"[SECURITY ERROR] Clé de chiffrement '{SecurityService.KEY_PATH}' introuvable.")
            raise
        except IOError as e:
            print(f"[ERROR] security_service: Erreur de lecture de la clé : {e}.")
            logger.critical(f"[SECURITY ERROR] Erreur de lecture de la clé de chiffrement : {e}")
            raise

    @classmethod
    def encrypt_data(cls, data: str) -> str:
        print("[DEBUG] security_service: Chiffrement de données sensibles.")
        logger.debug("Chiffrement de données sensibles.")
        f = Fernet(cls._get_key())
        return f.encrypt(data.encode()).decode()

    @classmethod
    def decrypt_data(cls, encrypted_data: str) -> str:
        print("[DEBUG] security_service: Déchiffrement de données sensibles.")
        logger.debug("Déchiffrement de données sensibles.")
        f = Fernet(cls._get_key())
        return f.decrypt(encrypted_data.encode()).decode()

    @staticmethod
    def calculate_env_hash(root_dir:str = ".") -> str:
        """Calcule le hash SHA256 du fichier .env actuel."""
        print(f"[DEBUG] security_service: Calcul du hash pour .env (Root: {root_dir}).")
        env_path = os.path.join(root_dir, SecurityService.ENV_PATH)
        if not os.path.exists(env_path):
            print(f"[ERROR] security_service: Fichier .env introuvable à {env_path}.")
            logger.warning(f"[SECURITY] Calcul du hash impossible : fichier '{env_path}' introuvable.")
            return None
        try:
            with open(env_path, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()
        except IOError as e:
            print(f"[ERROR] security_service: Erreur de lecture du .env : {e}.")
            logger.error(f"[SECURITY ERROR] Erreur de lecture du fichier .env pour le hash : {e}")
            return None

    @staticmethod
    def verify_integrity(root_dir: str = ".") -> bool:
        """Vérifie si le .env a été modifié sans autorisation."""
        print(f"[DEBUG] security_service: Vérification d'intégrité .env (Root: {root_dir}).")
        logger.info("[SECURITY] Vérification de l'intégrité du fichier .env...")
        hash_path = os.path.join(root_dir, SecurityService.HASH_PATH)
        if not os.path.exists(hash_path):
            print(f"[DEBUG] security_service: Fichier de contrôle '{hash_path}' absent (OK si première install).")
            logger.warning(f"[SECURITY] Fichier de contrôle d'intégrité '{hash_path}' manquant. Première installation ou non configuré.")
            return True # Première installation ou non configuré
        
        current_hash = SecurityService.calculate_env_hash(root_dir)
        if current_hash is None:
            print("[ERROR] security_service: Échec du calcul du hash actuel.")
            logger.error("[SECURITY] Échec du calcul du hash actuel du fichier .env.")
            return False

        try:
            with open(hash_path, "r") as f:
                expected_hash = f.read().strip()
        except IOError as e:
            print(f"[ERROR] security_service: Erreur de lecture du hash de contrôle : {e}.")
            logger.critical(f"[SECURITY ERROR] Erreur de lecture du fichier de hash '{hash_path}' : {e}")
            return False
        
        is_valid = current_hash == expected_hash
        if is_valid:
            print("[DEBUG] security_service: Intégrité validée.")
            logger.info("[SECURITY] Vérification d'intégrité réussie pour .env.")
        else:
            print("[ERROR] security_service: Violation d'intégrité détectée pour .env !")
            logger.critical("[SECURITY CRITICAL] Violation d'intégrité détectée pour .env ! Le fichier a été modifié sans mise à jour du hash.")
        
        return is_valid

    @staticmethod
    def update_integrity_hash(root_dir: str = "."):
        """Met à jour le hash de référence après une modification légitime."""
        print(f"[DEBUG] security_service: Mise à jour du hash d'intégrité (Root: {root_dir}).")
        try:
            new_hash = SecurityService.calculate_env_hash(root_dir)
            if new_hash:
                hash_path = os.path.join(root_dir, SecurityService.HASH_PATH)
                with open(hash_path, "w") as f:
                    f.write(new_hash)
                print(f"[DEBUG] security_service: Hash mis à jour avec succès dans {hash_path}.")
                logger.info(f"[SECURITY] Hash d'intégrité mis à jour pour '{SecurityService.ENV_PATH}'.")
        except IOError as e:
            print(f"[ERROR] security_service: Échec de la mise à jour du hash : {e}.")
            logger.critical(f"[SECURITY ERROR] Impossible de mettre à jour le fichier de hash '{hash_path}' : {e}")
            
    @staticmethod
    def get_certificate_status(cert_path: str) -> dict:
        """
        Vérifie la validité d'un certificat X.509 de manière native (sans OpenSSL externe).
        Retourne un dictionnaire contenant l'état de validité.
        """
        from datetime import datetime
        
        try:
            print(f"[DEBUG] security_service: Vérification du certificat à {cert_path}.")
            if not os.path.exists(cert_path):
                print(f"[ERROR] security_service: Certificat introuvable à {cert_path}.")
                return {"error": "Fichier certificat non trouvé."}

            from cryptography import x509
            from cryptography.hazmat.backends import default_backend

            with open(cert_path, "rb") as f:
                cert_data = f.read()

            from datetime import timezone
            cert = x509.load_pem_x509_certificate(cert_data, default_backend())
            expiry_date = cert.not_valid_after_utc
            days_remaining = (expiry_date - datetime.now(tz=timezone.utc)).days

            print(f"[DEBUG] security_service: Certificat valide. Jours restants : {days_remaining}.")
            return {
                "is_expired": days_remaining < 0,
                "expiry_date": expiry_date,
                "days_remaining": days_remaining,
                "error": None
            }
        except Exception as e:
            print(f"[ERROR] security_service: Erreur vérification certificat : {e}.")
            return {"error": str(e)}

def verify_integrity(root_dir: str = ".") -> bool:
    return SecurityService.verify_integrity(root_dir)