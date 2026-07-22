import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.license_service import _calculate_signature, LICENSE_FILE

def create_initial_license():
    """Génère un fichier licence.txt valide pour le démarrage."""
    initial_data = {
        "license_id": "TAT-DEV-2026-001",
        "company_name": "Bobo Recrute",
        "seats": {
            "master": {"max": 1, "used": 1},
            "editor": {"max": 1, "used": 0},
            "slave": {"max": 9, "used": 0}
        }
    }
    
    # Signature HMAC
    initial_data["signature"] = _calculate_signature(initial_data)
    
    try:
        with open(LICENSE_FILE, "w", encoding="utf-8") as f:
            json.dump(initial_data, f, indent=4)
        print(f"✅ Fichier {LICENSE_FILE} initialisé et signé avec succès.")
        print("Structure des sièges : 1 Master, 1 Editor, 9 Employees.")
    except Exception as e:
        print(f"❌ Erreur lors de la création de la licence : {e}")

if __name__ == "__main__":
    if os.path.exists(LICENSE_FILE):
        confirm = input(f"Le fichier {LICENSE_FILE} existe déjà. Écraser ? (o/n) : ")
        if confirm.lower() != 'o':
            sys.exit()
    create_initial_license()