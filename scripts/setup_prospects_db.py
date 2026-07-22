import sqlite3
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_prospects_database():
    """
    Crée la table 'prospects' pour le pipeline commercial.
    Inclut les statuts : Contacté, En attente, Testé, Refusé.
    """
    db_path = 'tatbooker.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        logger.info("Initialisation de la table prospects...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prospects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                localite TEXT,
                type TEXT, -- 'Logement' ou 'Activité'
                contact_nom TEXT,
                email TEXT,
                telephone TEXT,
                statut TEXT DEFAULT 'Contacté', -- 'Contacté', 'En attente', 'Testé', 'Refusé'
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        logger.info("✅ Table 'prospects' opérationnelle.")
    except Exception as e:
        logger.error(f"❌ Erreur lors de la création de la table prospects : {e}")

if __name__ == "__main__":
    setup_prospects_database()