import logging
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

def setup_invoices_table():
    """Initialise la table des factures en utilisant le manager centralisé."""
    try:
        # Note : tours_valides doit exister avant factures (FK constraint)
        # On utilise execute_query pour supporter SQLite et PostgreSQL via l'abstraction
        query = '''
            CREATE TABLE IF NOT EXISTS factures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tour_id INTEGER,
                numero_facture TEXT UNIQUE NOT NULL,
                client_nom TEXT,
                total_ht REAL,
                tva_taux REAL,
                total_ttc REAL,
                devise TEXT,
                statut TEXT DEFAULT 'Émise', -- Émise, Payée, Annulée
                date_emission TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (tour_id) REFERENCES tours_valides(id)
            )
        '''
        db_mgr.execute_query(query)
        logger.info("[DB_SETUP] Table 'factures' vérifiée/créée avec succès.")
        return True
    except Exception as e:
        logger.error(f"[DB_SETUP] Erreur lors de la création de la table factures: {e}")
        return False
