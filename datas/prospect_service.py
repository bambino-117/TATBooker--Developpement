import logging
import datas.database_manager as db_mgr
import infra.activity_service as activity_service

logger = logging.getLogger(__name__)

def get_all_prospects(filter_leads: bool = False):
    logger.info(f"[CRM] Récupération des prospects (Filtre Leads: {filter_leads})...")
    query = "SELECT * FROM prospects"
    if filter_leads:
        query += " WHERE statut = 'Lead'"
    query += " ORDER BY created_at DESC"
    logger.debug(f"[CRM] Exécution de la requête : {query}")
    rows = db_mgr.execute_query(query, fetch=True)
    
    if not rows:
        return []
        
    # Convertir sqlite3.Row en dict pour la sérialisation JSON (Bridge Web)
    data = [{k: row[k] for k in row.keys()} for row in rows]
    logger.info(f"[CRM] {len(data)} prospects récupérés.")
    return data

def add_web_lead(form_data: dict):
    """
    Point d'entrée spécifique pour les leads provenant du site web.
    Inclut une validation de base et le marquage de la source.
    """
    nom = form_data.get('name', 'Inconnu')
    email = form_data.get('email', '')
    tel = form_data.get('phone', '')
    localite = form_data.get('locality', 'Web')
    message = form_data.get('message', '')
    
    notes = f"[SOURCE: tat.co.za] Message: {message}"
    
    # On utilise add_prospect existant avec le statut par défaut 'Lead'
    success, msg = add_prospect(
        nom=nom, localite=localite, p_type="Partenaire", 
        contact="", email=email, tel=tel, notes=notes
    )
    return success, msg

def add_prospect(nom, localite, p_type, contact="", email="", tel="", notes="", dernier_contact=None):
    """Ajoute un nouveau prospect au début du pipeline."""
    try:
        logger.info(f"[CRM] Tentative d'ajout du prospect : {nom}...")
        query = """
            INSERT INTO prospects (nom, localite, type, contact_nom, email, telephone, notes, dernier_contact)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        db_mgr.execute_query(query, (nom, localite, p_type, contact, email, tel, notes, dernier_contact))
        logger.info(f"[OK] Prospect '{nom}' ajouté avec succès.")
        return True, f"Prospect '{nom}' ajouté avec succès."
    except Exception as e:
        logger.error(f"Erreur dans add_prospect : {e}")
        return False, str(e)

def update_prospect_status(prospect_id, new_status):
    """Met à jour le statut d'un prospect (Lead, Contacté, En attente, Testé, Refusé)."""
    try:
        logger.info(f"[CRM] Mise à jour du statut du prospect {prospect_id} -> {new_status}")
        valid_statuses = ["Lead", "Contacté", "En attente", "Testé", "Refusé"]
        if new_status not in valid_statuses:
            logger.warning(f"Prospect Service : Statut invalide tenté : {new_status}")
            return False, "Statut invalide"
        
        query = "UPDATE prospects SET statut = ? WHERE id = ?"
        db_mgr.execute_query(query, (new_status, prospect_id))
        logger.info(f"Prospect Service : Prospect {prospect_id} passé à '{new_status}'.")
        return True, "Statut mis à jour"
    except Exception as e:
        logger.error(f"Erreur dans update_prospect_status : {e}")
        return False, str(e)

def convert_to_partner(prospect_id, user_id=1):
    """
    Migre un prospect vers la table des partenaires officiels.
    Supprime le prospect du pipeline après conversion et log l'activité.
    """
    try:
        logger.info(f"[CONVERSION] Démarrage de la conversion du prospect {prospect_id} en partenaire...")
        
        # 1. Récupération et validation de l'existence du prospect
        res = db_mgr.execute_query("SELECT * FROM prospects WHERE id = ?", (prospect_id,), fetch=True)
        if not res:
            # Si l'ID n'est pas trouvé, il a déjà été traité (supprimé après conversion) ou supprimé manuellement.
            msg = f"Le prospect ID {prospect_id} n'existe pas ou a déjà été converti."
            logger.warning(f"[CONVERSION] Conversion impossible : {msg}")
            return False, msg

        p = res[0]
        p_name = p['nom']
        logger.debug(f"[CONVERSION] Données prospect '{p_name}' récupérées.")

        # 2. Sécurité anti-doublon : Le partenaire existe-t-il déjà ?
        check_partner = db_mgr.execute_query("SELECT id FROM partenaires WHERE nom = ?", (p_name,), fetch=True)
        if check_partner:
            msg = f"Un partenaire au nom de '{p_name}' existe déjà. Nettoyage du prospect doublon."
            logger.warning(f"[CONVERSION] {msg}")
            # On supprime le prospect pour éviter qu'il ne reste bloqué dans le pipeline
            db_mgr.execute_query("DELETE FROM prospects WHERE id = ?", (prospect_id,))
            return False, msg

        # 2. Insertion dans la table partenaires (on utilise le schéma standard)
        logger.info(f"[CONVERSION] Insertion de '{p_name}' dans la table partenaires...")
        query_partner = """
            INSERT INTO partenaires (nom, localisation, type, contact_nom, contact_email, contact_phone, description, converted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """
        db_mgr.execute_query(query_partner, (
            p['nom'], p['localite'], p['type'], p['contact_nom'], 
            p['email'], p['telephone'], p['notes']
        ))
        
        # 3. Log de l'activité pour l'audit
        msg = f"Conversion réussie : Le prospect '{p['nom']}' est devenu partenaire."
        logger.info(f"[CONVERSION] {msg}")
        activity_service.record_activity(user_id, "PROSPECT_CONVERSION", msg)

        # 4. Nettoyage du pipeline
        logger.info(f"[CRM] Suppression du prospect {prospect_id} du pipeline...")
        db_mgr.execute_query("DELETE FROM prospects WHERE id = ?", (prospect_id,))
        
        return True, "Conversion réussie"
    except Exception as e:
        logger.error(f"[FATAL CONVERSION] Erreur lors de la conversion de {prospect_id} : {e}")
        return False, str(e)