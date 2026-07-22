import sqlite3
import os

def list_saved_tours():
    """Affiche la liste des tours enregistrés dans la table 'tours_valides'."""
    db_path = 'tatbooker.db'
    
    if not os.path.exists(db_path):
        print(f"Erreur : La base de données '{db_path}' est introuvable.")
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Pour accéder aux colonnes par nom
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM tours_valides ORDER BY created_at DESC")
        tours = cursor.fetchall()

        if not tours:
            print("\n--- Aucun tour enregistré dans la base de données ---\n")
            return

        print("\n" + "="*115)
        print(f"{'ID':<4} | {'LOCALITÉ':<15} | {'STATUT':<12} | {'LOGEMENT':<25} | {'ACTIVITÉ':<25} | {'CRÉÉ LE'}")
        print("-" * 115)

        for t in tours:
            # Détermination du label de statut
            status = "🏁 Terminé" if t['is_done'] else ("✅ Réservé" if t['is_booked'] else "⏳ Attente")
            
            # Tronquer les noms trop longs pour l'affichage
            h_name = (t['housing_name'][:22] + '..') if t['housing_name'] and len(t['housing_name']) > 24 else (t['housing_name'] or "N/A")
            a_name = (t['activity_name'][:22] + '..') if t['activity_name'] and len(t['activity_name']) > 24 else (t['activity_name'] or "N/A")
            date_c = t['created_at'].split()[0] if t['created_at'] else "N/A"

            print(f"{t['id']:<4} | {t['locality']:<15} | {status:<12} | {h_name:<25} | {a_name:<25} | {date_c}")

        print("="*115 + "\n")

    except sqlite3.OperationalError:
        print("Erreur : La table 'tours_valides' n'existe pas encore. Lancez l'assistant pour la créer.")
    finally:
        conn.close()

if __name__ == "__main__":
    list_saved_tours()
