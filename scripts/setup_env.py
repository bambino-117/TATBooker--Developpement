import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from infra.security_service import SecurityService

def setup():
    print("--- TATBooker : Configuration de l'Environnement ---")
    
    # Vérifier si on est dans un terminal interactif pour éviter de bloquer l'UI
    is_interactive = sys.stdin.isatty()

    SecurityService.generate_key()
    
    if is_interactive:
        db_path = input("Chemin de la base de données [tatbooker.db] : ") or "tatbooker.db"
        google_key = input("Clé API Google Maps (sera chiffrée) : ")
    else:
        # Valeurs par défaut automatiques pour éviter le blocage du thread principal
        db_path = os.getenv("DATABASE_URL", "tatbooker.db")
        google_key = ""
        print("[INFO] Exécution non-interactive : Utilisation des valeurs par défaut/env.")
    
    # On ne rechiffre que si une clé a été fournie
    current_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
    encrypted_google = SecurityService.encrypt_data(google_key) if google_key else current_key

    env_content = f"""# Configuration TATBooker
DATABASE_URL={db_path}
GOOGLE_MAPS_API_KEY={encrypted_google}
DEBUG=False
"""

    with open(".env", "w") as f:
        f.write(env_content)
    
    SecurityService.update_integrity_hash()
    print("\n[SUCCÈS] Fichier .env généré et scellé.")

if __name__ == "__main__":
    setup()