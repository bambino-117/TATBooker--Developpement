import sqlite3
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MigrationDB")

def migrate_partenaires_table():
    """Ajoute les colonnes de cycle de vie des contrats (Obj 46.1)."""
    db_path = 'tatbooker.db'
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        logger.info("Migration : Ajout des colonnes contrat_debut et contrat_fin...")
        cursor.execute("ALTER TABLE partenaires ADD COLUMN contrat_debut TEXT;")
        cursor.execute("ALTER TABLE partenaires ADD COLUMN contrat_fin TEXT;")
        
        conn.commit()
        conn.close()
        logger.info("Migration réussie.")
    except sqlite3.OperationalError as e:
        logger.warning(f"Colonnes peut-être déjà existantes : {e}")

if __name__ == "__main__":
    migrate_partenaires_table()