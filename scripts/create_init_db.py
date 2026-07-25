import os
import logging
import sys

# Ajout du chemin racine du projet pour les imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import datas.database_manager as db_mgr
from datas.database_manager import DatabaseFactory, DatabaseType
# L'import de user_service est indirectement géré par initialize_db
# qui crée le compte admin par défaut.


# Configuration du logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_init_db():
    """
    Génère le fichier init.db avec le schéma de base et le compte administrateur par défaut.
    Ce fichier est destiné à être versionné et utilisé pour le démarrage isolé de l'application.
    """
    init_db_dir = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')), 'assets', 'db')
    init_db_path = os.path.join(init_db_dir, 'init.db')
    work_db_path = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')), 'tatbooker.db')

    os.makedirs(init_db_dir, exist_ok=True)

    logger.info(f"Création de la base de données d'initialisation : {init_db_path}")

    try:
        # 1. Basculer vers init.db pour l'initialiser
        DatabaseFactory.switch_database(init_db_path, DatabaseType.SQLITE)
        
        # 2. Exécuter la création du schéma et du compte admin
        db_mgr.initialize_db()
        
        logger.info("Base de données 'init.db' créée avec succès et compte administrateur par défaut ajouté.")

    except Exception as e:
        logger.error(f"Erreur lors de la création de 'init.db': {e}", exc_info=True)
    finally:
        # 3. Toujours re-basculer vers la base de données de travail par défaut
        logger.info("Restauration de la connexion vers la base de données de travail.")
        DatabaseFactory.switch_database(work_db_path, DatabaseType.SQLITE)

if __name__ == "__main__":
    create_init_db()