import logging
import argparse

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def enable_logging(enable):
    if enable:
        logger.setLevel(logging.INFO)
        logger.info("Logs activés")
    else:
        logger.setLevel(logging.CRITICAL)
        logger.info("Logs désactivés")

# Exemple d'utilisation avec argument
parser = argparse.ArgumentParser()
parser.add_argument('--logs', action='store_true', help="Activer les logs")
args = parser.parse_args()
enable_logging(args.logs)

# Exemple de log
logger.info("Ceci est un message de log")