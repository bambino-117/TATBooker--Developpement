import sqlite3
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_tours_database():
    """
    Crée la table 'tours_valides' pour persister les choix de l'assistant Tour.
    Inclut les statuts 'is_booked' et 'is_done'.
    """
    db_path = 'tatbooker.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        logger.info("Initialisation de la table tours_valides...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tours_valides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                locality TEXT NOT NULL,
                housing_name TEXT,
                housing_start TEXT,
                housing_end TEXT,
                activity_name TEXT,
                activity_date TEXT,
                is_booked INTEGER DEFAULT 0,
                is_done INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        logger.info("✅ Table 'tours_valides' opérationnelle.")
    except Exception as e:
        logger.error(f"❌ Erreur lors de la création de la table : {e}")

if __name__ == "__main__":
    setup_tours_database()
