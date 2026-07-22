import logging
from typing import List, Dict, Any, Tuple

# =============================================================================
# Configuration Initiale
# =============================================================================

# Configuration du système de logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def detecter_conflits(disponibilites: List[Dict[str, Any]]) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    logger = logging.getLogger(__name__)
    logger.info(f"Début de la détection de conflits pour {len(disponibilites)} disponibilités.")
    """
    Détecte les conflits entre les disponibilités passées en argument. 

    Args:
        disponibilites (list): Une liste de dictionnaires, où chaque dictionnaire représente une disponibilité.
                               Chaque disponibilité doit contenir les clés 'date_debut' et 'date_fin'.
                               Exemple :
                               [
                                   {'nom': 'Partenaire A', 'date_debut': '2026-03-28T09:00:00', 'date_fin': '2026-03-28T17:00:00'},
                                   {'nom': 'Partenaire B', 'date_debut': '2026-03-28T10:00:00', 'date_fin': '2026-03-28T12:00:00'},
                                   ...
                               ]

    Returns:
        list: Une liste de tuples, où chaque tuple contient deux disponibilités en conflit.
              Exemple : [(dispo1, dispo2), (dispo3, dispo4), ...]
    """
    conflits = []
    # Parcourir chaque paire de disponibilités pour détecter les chevauchements
    for i, dispo1 in enumerate(disponibilites):
        for dispo2 in disponibilites[i + 1:]:
            print(f"[DEBUG] détection_des_conflits: Comparaison de '{dispo1.get('nom', 'N/A')}' et '{dispo2.get('nom', 'N/A')}'.")
            logger.debug(f"Comparaison de {dispo1.get('nom', 'N/A')} ({dispo1.get('date_debut', 'N/A')} - {dispo1.get('date_fin', 'N/A')}) et {dispo2.get('nom', 'N/A')} ({dispo2.get('date_debut', 'N/A')} - {dispo2.get('date_fin', 'N/A')})")
            # Vérifier si les deux disponibilités se chevauchent
            if str(dispo1['date_debut']) < str(dispo2['date_fin']) and str(dispo1['date_fin']) > str(dispo2['date_debut']):
                conflits.append((dispo1, dispo2))
    print(f"[DEBUG] détection_des_conflits: Fin de la détection. {len(conflits)} conflits trouvés.")
    logger.info(f"Fin de la détection de conflits. {len(conflits)} conflits trouvés.")
    return conflits
# =============================================================================
# Exemple d'Utilisation (pour tester le script indépendamment)
# =============================================================================
if __name__ == "__main__":
    # Exemple de liste de disponibilités
    exemple_disponibilites = [
        {'nom': 'Partenaire A', 'date_debut': '2026-03-28T09:00:00', 'date_fin': '2026-03-28T17:00:00'},
        {'nom': 'Partenaire B', 'date_debut': '2026-03-28T10:00:00', 'date_fin': '2026-03-28T12:00:00'},
        {'nom': 'Partenaire C', 'date_debut': '2026-03-28T18:00:00', 'date_fin': '2026-03-28T20:00:00'},
    ]
    # Appel de la fonction avec l'exemple
    conflits_trouves = detecter_conflits(exemple_disponibilites)
    print(f"Nombre de conflits détectés : {len(conflits_trouves)}")
    for conflit in conflits_trouves:
        print(f"Conflit entre {conflit[0]['nom']} et {conflit[1]['nom']}")