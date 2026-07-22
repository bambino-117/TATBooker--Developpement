import logging
from core.détection_des_conflits import detecter_conflits

logger = logging.getLogger(__name__)

def verifier_conflits_partenaires(disponibilites):
    """
    Récupère la liste des noms de partenaires en conflit.
    Retourne un set de noms pour faciliter le marquage visuel.
    """
    if not isinstance(disponibilites, list):
        print("[ERROR] conflict_service: Données de disponibilités invalides.")
        logger.warning("[CONFLICT] Données de disponibilités invalides (attendu: list).")
        return [], 0, []

    print(f"[DEBUG] conflict_service: Démarrage de l'analyse pour {len(disponibilites)} disponibilités.")
    logger.info("Analyse des conflits via le Conflict Service.")
    conflits = detecter_conflits(disponibilites)
    
    noms_set = set()
    for c1, c2 in conflits:
        noms_set.add(c1.get('nom', 'Inconnu'))
        noms_set.add(c2.get('nom', 'Inconnu'))
    
    noms_en_conflit = list(noms_set)
    print(f"[DEBUG] conflict_service: {len(conflits)} conflits détectés. Partenaires : {', '.join(noms_en_conflit)}")
    logger.info(f"Conflits trouvés : {len(conflits)}. Noms : {noms_en_conflit}")
    return noms_en_conflit, len(conflits), conflits

if __name__ == "__main__":
    # Test rapide
    test_dispos = [{'nom': 'A', 'date_debut': '10:00', 'date_fin': '12:00'}, {'nom': 'B', 'date_debut': '11:00', 'date_fin': '13:00'}]
    print(verifier_conflits_partenaires(test_dispos))
