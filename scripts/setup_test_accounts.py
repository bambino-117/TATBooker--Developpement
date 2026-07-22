"""
Script d'initialisation des comptes testeurs - TATBooker V2.90
Définit les profils pour les niveaux de test : Teub, Demi Molle, Niktemor.
"""
import sqlite3
import os
import sys
import hashlib

def _hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Ajout du chemin racine pour les imports si nécessaire
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'tatbooker.db')

TEST_USERS = [
    {
        "username": "admin",
        "password": "root",
        "role": "Admin",
        "desc": "Compte Administrateur Principal (Fallback)"
    },
    {
        "username": "legitandevo",
        "password": "zduk!",
        "role": "Employee",
        "desc": "Niveau Teub - Test Ergonomie & Feeling (Accès limité)"
    },
    {
        "username": "leuji",
        "password": "celeuhess",
        "role": "Editor",
        "desc": "Niveau Demi Molle - Workflow Métier (Gestion Partenaires)"
    },
    {
        "username": "patatmayo",
        "password": "malokoxis",
        "role": "Company",
        "desc": "Niveau Demi Molle/Niktemor - Gestion Agence & Prix TAT"
    },
    {
        "username": "m.naudain",
        "password": "koneparaoul",
        "role": "Admin",
        "desc": "Niveau Niktemor - Full Access & Edge Cases"
    }
]

def setup_accounts():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Base de données introuvable à : {DB_PATH}")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        print(f"--- INITIALISATION DES TESTEURS ---")
        
        for user in TEST_USERS:
            hashed = _hash_password(user['password'])
            # On utilise INSERT OR REPLACE pour mettre à jour les mots de passe si les comptes existent déjà
            cursor.execute("""
                INSERT OR REPLACE INTO users (username, password, role)
                VALUES (?, ?, ?)
            """, (user['username'], hashed, user['role']))
            
            print(f"[OK] Utilisateur : {user['username']} | Rôle : {user['role']}")
            print(f"     Focus : {user['desc']}")

        conn.commit()
        print(f"------------------------------------")
        print(f"Succès : {len(TEST_USERS)} comptes configurés pour le plan de test.")
        
    except sqlite3.Error as e:
        print(f"[CRITICAL] Erreur SQLite : {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    # Note: Dans une version production, les mots de passe seraient hachés ici 
    # via SecurityService.hash_password() avant l'insertion.
    # Pour le dev/test local, nous restons sur du clair ou format attendu par le mock ApiService.
    setup_accounts()