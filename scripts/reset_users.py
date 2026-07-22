import sqlite3
import hashlib
import os
import sys

def hash_password(password):
    """Génère un hash SHA256 identique à celui de login_service.py."""
    return hashlib.sha256(password.encode()).hexdigest()

def reset_users_table():
    db_name = 'tatbooker.db'
    
    if not os.path.exists(db_name):
        print(f"❌ Erreur : Le fichier de base de données '{db_name}' est introuvable.")
        sys.exit(1)

    print(f"🔄 Connexion à la base de données : {db_name}")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    try:
        print("⚠️ Nettoyage des tables d'utilisateurs...")
        cursor.execute("DROP TABLE IF EXISTS users")
        cursor.execute("DROP TABLE IF EXISTS utilisateurs")

        print("🔨 Création de la table unifiée 'users'...")
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT CHECK(role IN ('Admin', 'Editor', 'Employee', 'Company')) DEFAULT 'Employee',
                email TEXT,
                must_change_password INTEGER DEFAULT 0,
                creator_id INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_test_account INTEGER DEFAULT 0 -- Nouveau flag pour les comptes de test
            )
        ''')

        # Création de l'administrateur par défaut
        admin_username = "admin"
        admin_password = "root"
        hashed_pw = hash_password(admin_password)

        print(f"👤 Injection de l'utilisateur par défaut : {admin_username} (mdp: {admin_password})")
        cursor.execute(
            "INSERT INTO users (username, password, role, email, is_test_account) VALUES (?, ?, ?, ?, 0)",
            (admin_username, hashed_pw, "Admin", "admin@tatbooker.dev")
        )

        conn.commit()
        print("\n✅ Réinitialisation terminée avec succès !")
        print("Vous pouvez maintenant vous connecter avec admin / root.")

    except Exception as e:
        print(f"\n❌ Une erreur critique est survenue : {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("=== TATBooker : User Table Reset Utility ===")
    reset_users_table()