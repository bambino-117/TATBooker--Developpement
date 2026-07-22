import sqlite3
import hashlib
import sys
import os

# Ajout du chemin racine pour les imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import datas.database_manager as db_mgr

def _hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def setup_testers():
    print("--- Initialisation des 4 Testeurs (Pre-Beta) ---")
    
    # Forcer l'initialisation et les migrations de la DB avant insertion (Obj 42)
    db_mgr.initialize_db()
    
    testers = [
        ("admin", "root", "Admin", "admin@tatbooker.dev"),
        ("m.naudain", "koneparaoul", "Admin", "m.naudain@tatbooker.dev"),
        ("patatmayo", "malokoxis", "Company", "patatmayo@tatbooker.dev"),
        ("leuji", "celeuhess", "Editor", "leuji@tatbooker.dev"),
        ("legitandevo", "zduk!", "Employee", "legitandevo@tatbooker.dev")
    ]
    
    # On récupère l'ID de 'patatmayo' (Company) pour lier les accès (Logique Maître-Esclave)
    master_id = 0
    
    for user, pwd, role, email in testers:
        hashed = _hash_password(pwd)
        # Simulation de création par le profil Company pour les rôles subordonnés
        creator = 0 if role in ["Admin", "Company"] else master_id
        
        query = """
            INSERT OR REPLACE INTO users (username, password, role, email, must_change_password, creator_id)
            VALUES (?, ?, ?, ?, 0, ?)
        """
        try:
            db_mgr.execute_query(query, (user, hashed, role, email, creator))
            link_info = f" (lié à ID {creator})" if creator > 0 else ""
            print(f"[OK] Testeur ajouté : {user.ljust(8)} | Rôle: {role.ljust(10)}{link_info}")
            
            # Capture de l'ID du Master (Company) pour les suivants
            if user == "patatmayo":
                res = db_mgr.execute_query("SELECT id FROM users WHERE username = 'patatmayo'", fetch=True)
                if res: master_id = res[0][0]
                
        except Exception as e:
            print(f"[ERREUR] Impossible d'ajouter {user} : {e}")

    # --- Étape de Vérification finale (Obj 42/48) ---
    print("\n--- Vérification de la liaison Maître-Esclave ---")
    verify_query = "SELECT id, username, creator_id FROM users WHERE username IN ('admin', 'm.naudain', 'patatmayo', 'leuji', 'legitandevo')"
    rows = db_mgr.execute_query(verify_query, fetch=True)
    
    for r_id, name, c_id in rows:
        link_status = f"-> Lié au Maître ID {c_id}" if c_id != 0 else "(Profil Maître/Admin)"
        print(f"ID: {r_id} | Utilisateur: {name.ljust(10)} | {link_status}")

    print("\nL'environnement de test est prêt.")

if __name__ == "__main__":
    setup_testers()