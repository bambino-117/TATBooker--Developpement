import sqlite3
import logging

logger = logging.getLogger(__name__)

def save_to_sqlite(events):
    conn = sqlite3.connect('disponibilites.db')
    logger.info("Connexion à la base de données SQLite 'disponibilites.db'.")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS disponibilites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sujet TEXT,
            date_debut TEXT,
            date_fin TEXT,
            statut TEXT
        )
    ''')
    logger.info("Table 'disponibilites' vérifiée/créée.")
    for event in events:
        cursor.execute('''
            INSERT INTO disponibilites (sujet, date_debut, date_fin, statut)
            VALUES (?, ?, ?, ?)
        ''', (event.subject, str(event.start), str(event.end), 'disponible'))
        logger.debug(f"Événement inséré : {event.subject} ({event.start} - {event.end}).")
    conn.commit()
    conn.close()

# Bloc de test pour éviter les erreurs lors de l'import
if __name__ == "__main__":
    print("Script de synchronisation SQL chargé. Prêt pour l'import d'événements.")