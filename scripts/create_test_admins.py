import sqlite3
import hashlib
import os
import sys

# Ajout du chemin racine pour l'accès aux constantes si besoin
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tatbooker.db")

def hash_password(password: str) -> str:
    """Hache le mot de passe en SHA256 (identique à login_service.py)."""
    return hashlib.sha256(password.encode()).hexdigest()

def create_test_admins():
    """Inscrit les testeurs Admin dans la base de données."""
    
    # Liste des testeurs à intégrer
    testeurs = [
        {"user": "test_admin_1", "pass": "Admin!2026", "role": "Admin"},
        {"user": "test_admin_2", "pass": "Alpha?99", "role": "Admin"},
        {"user": "boris_dev", "pass": "DevMode#1", "role": "Admin"}
    ]

    if not os.path.exists(DB_PATH):
        print(f"❌ Erreur : La base de données est introuvable à l'adresse : {DB_PATH}")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        for t in testeurs:
            hashed = hash_password(t["pass"])
            # On utilise INSERT OR REPLACE pour mettre à jour si le username existe déjà
            cursor.execute("""
                INSERT OR REPLACE INTO users (username, password, role, must_change_password, is_test_account)
                VALUES (?, ?, ?, 0, 1)
            """, (t["user"], hashed, t["role"]))
            
            print(f"✅ Testeur '{t['user']}' configuré (MDP: {t['pass']})")

        conn.commit()
        conn.close()
        print("\n--- Opération terminée avec succès ---")
        print("Vous pouvez maintenant vous connecter avec ces identifiants dans TATBooker.")

    except Exception as e:
        print(f"❌ Erreur lors de l'insertion : {e}")

if __name__ == "__main__":
    print("🚀 Initialisation des comptes testeurs Admin...\n")
    create_test_admins()