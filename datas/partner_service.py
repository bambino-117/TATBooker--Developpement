import datas.database_manager as db_mgr
import logging
import json
import os
import csv
import core.validation_service as validation_mgr
import core.pricing_service as pricing_mgr
import infra.permission_service as permission_service
from core.encryption_service import EncryptionService
from datetime import datetime

logger = logging.getLogger(__name__)

# --- Pattern Delegate ---
_ui_delegate = None
_notification_queue = []

encryption_service = EncryptionService()
def set_ui_delegate(delegate):
    """Définit le délégué pour les interactions UI (ex: confirmations)."""
    global _ui_delegate
    logger.info(f"[PARTNER_SERVICE] Enregistrement du délégué UI.")
    _ui_delegate = delegate
    # Vidage de la file d'attente si le nouveau délégué supporte les notifications
    if _ui_delegate and hasattr(_ui_delegate, 'notify'):
        while _notification_queue:
            msg, lvl = _notification_queue.pop(0)
            _ui_delegate.notify(msg, lvl)

def _send_notification(message, level="info"):
    """Envoie une notification au délégué ou la met en attente."""
    if _ui_delegate and hasattr(_ui_delegate, 'notify'):
        _ui_delegate.notify(message, level)
    else:
        _notification_queue.append((message, level))

def _request_confirmation(message):
    """Demande confirmation au délégué UI s'il est présent."""
    if _ui_delegate and hasattr(_ui_delegate, 'ask_confirmation'):
        return _ui_delegate.ask_confirmation(message)
    return True  # Par défaut, on continue si aucun délégué n'est défini

def get_partner_details(name):
    """Récupère toutes les informations d'un partenaire par son nom."""
    logger.debug(f"[PARTNER_SERVICE] Recherche détails partenaire : {name}")
    query = "SELECT * FROM partenaires WHERE nom = ? AND deleted_at IS NULL"
    # On utilise fetch=True et on récupère la première ligne
    rows = db_mgr.execute_query(query, (name,), fetch=True)
    if rows:
        return dict(rows[0])
    logger.warning(f"get_partner_details : Aucun partenaire actif trouvé pour '{name}'")
    return None

def get_last_added_partner():
    """Récupère le nom et la date du dernier partenaire ajouté."""
    logger.debug("[PARTNER_SERVICE] Récupération du dernier partenaire ajouté.")
    query = "SELECT nom, created_at FROM partenaires WHERE deleted_at IS NULL ORDER BY created_at DESC LIMIT 1"
    rows = db_mgr.execute_query(query, fetch=True)
    if rows:
        # Retourne un dictionnaire directement utilisable
        return dict(rows[0])
    logger.warning("get_last_added_partner: Aucun partenaire trouvé.")
    return None

def get_all_partners() -> list:
    """Récupère tous les partenaires actifs de la base de données."""
    logger.info("[PARTNER_SERVICE] Récupération de la liste complète des partenaires...")
    query = "SELECT * FROM partenaires WHERE deleted_at IS NULL"
    rows = db_mgr.execute_query(query, fetch=True)
    
    if not rows:
        logger.debug("[PARTNER_SERVICE] Aucun partenaire actif trouvé.")
        return []
    logger.info(f"[PARTNER_SERVICE] {len(rows)} partenaires récupérés.")

    # Convertir chaque sqlite3.Row en dictionnaire
    data = [{k: row[k] for k in row.keys()} for row in rows]
    return data

def get_partners_for_display(locality, partner_type):
    """
    Récupère les partenaires filtrés pour l'affichage des tuiles (Cards).
    Utilisé par l'assistant 'Make a Tour'.
    """
    query = """
        SELECT nom, type, description, logo_url, note_moyenne, prix_public, prix_tat, volume_booke, localisation, contrat_debut, contrat_fin
        FROM partenaires 
        WHERE localisation = ? AND type = ? AND deleted_at IS NULL
    """
    # On utilise le database_manager pour exécuter la requête SQL
    return db_mgr.execute_query(query, (locality, partner_type), fetch=True)

def save_partner_data(data_tuple, editing_name=None):
    """
    Sauvegarde les données (Insert ou Update).
    data_tuple doit correspondre à l'ordre des colonnes de la DB.
    """
    try:
        if editing_name:
            logger.info(f"[PARTNER_SERVICE] Mise à jour du partenaire : {editing_name}")
            query = """
                UPDATE partenaires SET 
                nom=?, type=?, outil=?, localisation=?, adresse=?, quartier=?, map_link=?, 
                description=?, note_moyenne=?, prix_public=?, prix_tat=?, hashtags=?, 
                registration_number=?, contact_nom=?, contact_statut=?, contact_email=?, 
                contact_phone=?, social_links=?, contrat_debut=?, contrat_fin=?,
                api_google_maps=?, api_outlook_calendar=?, 
                api_google_calendar=?, updated_at=CURRENT_TIMESTAMP
                WHERE nom=?
            """
            # On ajoute le nom d'origine pour la clause WHERE
            return db_mgr.execute_query(query, (*data_tuple, editing_name))
        else:
            logger.info(f"[PARTNER_SERVICE] Création du partenaire : {data_tuple[0]}")
            query = """
                INSERT INTO partenaires (
                    nom, type, outil, localisation, adresse, quartier, map_link,
                    description, note_moyenne, prix_public, prix_tat, hashtags,
                    registration_number, contact_nom, contact_statut, contact_email,
                    contact_phone, social_links, contrat_debut, contrat_fin,
                    api_google_maps, api_outlook_calendar, api_google_calendar,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """
            return db_mgr.execute_query(query, data_tuple)
    except Exception as e:
        logger.error(f"Erreur fatale dans save_partner_data : {e}")
        return None

def toggle_favorite_partner(partner_id: int, is_favorite: bool):
    """Bascule l'état favori d'un partenaire en base de données."""
    try:
        logger.debug(f"[PARTNER_SERVICE] Basculement favori partenaire {partner_id} -> {is_favorite}")
        query = "UPDATE partenaires SET is_favorite = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        # 1 pour True, 0 pour False en SQLite
        val = 1 if is_favorite else 0
        return db_mgr.execute_query(query, (val, partner_id))
    except Exception as e:
        logger.error(f"Erreur dans toggle_favorite_partner : {e}")
        return None

def delete_partner(name):
    """Supprime un partenaire de la base de données."""
    if not _request_confirmation(f"Voulez-vous supprimer définitivement le partenaire '{name}' ?"):
        logger.info(f"[PARTNER_SERVICE] Suppression annulée pour {name}")
        return False
        
    logger.warning(f"[PARTNER_SERVICE] Suppression définitive de {name}")
    query = "DELETE FROM partenaires WHERE nom = ?"
    db_mgr.execute_query(query, (name,))
    _send_notification(f"Le partenaire '{name}' a été supprimé définitivement.", "success")
    logger.info(f"[PARTNER_SERVICE] Partenaire {name} supprimé.")
    return True

def bulk_delete_partners(names: list) -> bool:
    """Supprime plusieurs partenaires en une seule opération."""
    if not names: return False
    if not _request_confirmation(f"Voulez-vous supprimer {len(names)} partenaires ?"):
        logger.info("[PARTNER_SERVICE] Suppression groupée annulée.")
        return False

    logger.warning(f"[PARTNER_SERVICE] Mise en corbeille (Soft Delete) de {len(names)} partenaires.")
    query = "UPDATE partenaires SET deleted_at = CURRENT_TIMESTAMP WHERE nom = ?"
    for name in names:
        db_mgr.execute_query(query, (name,))
    logger.info(f"[PARTNER_SERVICE] {len(names)} partenaires déplacés vers deleted_at.")
    _send_notification(f"{len(names)} partenaires ont été déplacés vers la corbeille.", "warning")
    return True

def bulk_update_partners_type(names: list, new_type: str) -> bool:
    """Met à jour le type de plusieurs partenaires en une seule opération."""
    if not names or not new_type: return False
    logger.info(f"Mise à jour groupée du type vers '{new_type}' pour {len(names)} partenaires.")
    query = "UPDATE partenaires SET type = ?, updated_at = CURRENT_TIMESTAMP WHERE nom = ?"
    for name in names:
        db_mgr.execute_query(query, (new_type, name))
    _send_notification(f"Type mis à jour pour {len(names)} partenaires.", "success")
    return True

def restore_partners(names: list) -> bool:
    """Annule la suppression (Undo) pour une liste de noms."""
    if not names: return False
    logger.info(f"[PARTNER_SERVICE] Restauration de {len(names)} partenaires.")
    query = "UPDATE partenaires SET deleted_at = NULL WHERE nom = ?"
    for name in names:
        db_mgr.execute_query(query, (name,))
    logger.info("[PARTNER_SERVICE] Partenaires restaurés avec succès.")
    _send_notification(f"{len(names)} partenaires ont été restaurés.", "success")
    return True

def purge_deleted_partners(days: int = 30) -> bool:
    """
    Supprime définitivement les partenaires dont le 'soft delete' date de plus de X jours.
    Objectif 47 : Robustesse & Maintenance.
    """
    try:
        logger.info(f"[PARTNER_SERVICE] Purge des partenaires supprimés (> {days} jours)...")
        query = f"DELETE FROM partenaires WHERE deleted_at IS NOT NULL AND deleted_at < datetime('now', '-{days} days')"
        db_mgr.execute_query(query)
        logger.info(f"Maintenance : Purge des partenaires supprimés depuis plus de {days} jours effectuée.")
        _send_notification(f"Maintenance terminée : {days} jours de rétention purgés.", "info")
        return True
    except Exception as e:
        logger.error(f"Erreur lors de la purge automatique : {e}")
        _send_notification("Erreur lors de la purge automatique des partenaires.", "error")
        return False

def purge_expired_ubo_data(years: int = 5) -> bool:
    """
    Efface les données UBO (Droit à l'oubli) pour les partenaires inactifs depuis plus de X ans.
    Conforme à l'Objectif 52 (RGPD).
    """
    try:
        # On cible les partenaires dont la dernière activité (modification ou suppression)
        logger.info(f"[PARTNER_SERVICE] Purge des données UBO obsolètes (> {years} ans)...")
        # remonte à plus de 5 ans. Les données d'identité physique sensibles sont effacées.
        query = f"""
            UPDATE partenaires 
            SET ubo_nom = NULL, ubo_dob = NULL, ubo_adresse = NULL, ubo_consent = 0
            WHERE (deleted_at IS NOT NULL AND deleted_at < datetime('now', '-{years} years'))
               OR (updated_at IS NOT NULL AND updated_at < datetime('now', '-{years} years'))
        """
        db_mgr.execute_query(query)
        logger.info(f"RGPD : Purge des données UBO de plus de {years} ans effectuée.")
        _send_notification(f"Conformité : Données UBO obsolètes ({years} ans) purgées.", "success")
        return True
    except Exception as e:
        logger.error(f"Erreur lors de la purge UBO : {e}")
        _send_notification("Erreur lors de la purge des données UBO.", "error")
        return False

def export_selected_partners_to_json(names: list, file_path: str) -> bool:
    """Exporte une sélection précise de partenaires au format JSON."""
    if not names: return False
    
    logger.info(f"[PARTNER_SERVICE] Export JSON pour {len(names)} partenaires...")
    placeholders = ",".join(["?"] * len(names))
    query = f"SELECT * FROM partenaires WHERE nom IN ({placeholders})"
    rows = db_mgr.execute_query(query, tuple(names), fetch=True)
    
    if not rows: return False

    data = []
    for row in rows:
        d = {k: row[k] for k in row.keys()}
        data.append(d)

    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        logger.info(f"[PARTNER_SERVICE] Export réussi vers {file_path}")
        _send_notification(f"Export JSON réussi : {len(data)} partenaires.", "success")
        return True
    except Exception as e:
        logger.error(f"Erreur export sélection : {e}")
        return False

def add_comment_to_description(name, new_comment):
    """Ajoute un commentaire à la description existante (Logique spécifique Employee)."""
    partner = get_partner_details(name)
    if partner:
        current_desc = partner['description'] or ""
        now = datetime.now()
        timestamp = now.strftime("%d/%m/%Y")
        updated_desc = f"{current_desc}\n\n[Note {timestamp}]: {new_comment}"
        
        query = "UPDATE partenaires SET description = ? WHERE nom = ?"
        db_mgr.execute_query(query, (updated_desc, name))
        logger.info(f"Commentaire ajouté à {name} par un collaborateur.")
        return True
    return False

def export_partners_to_json(file_path):
    """Exporte tout le catalogue au format JSON."""
    query = "SELECT * FROM partenaires"
    rows = db_mgr.execute_query(query, fetch=True)
    
    if not rows:
        return False

    # Conversion des sqlite3.Row en dictionnaires pour le JSON
    data = []
    for row in rows:
        # Si database_manager ne retourne pas déjà des dicts
        d = {k: row[k] for k in row.keys()}
        data.append(d)

    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        logger.info(f"Catalogue exporté : {file_path}")
        return True
    except Exception as e:
        logger.error(f"Erreur export catalogue : {e}")
        return False

def get_all_partner_names():
    """Utile pour les listes de sélection ou vérifications rapides."""
    query = "SELECT nom FROM partenaires"
    rows = db_mgr.execute_query(query, fetch=True)
    return [r['nom'] for r in rows] if rows else []

def get_distinct_localities() -> list:
    """
    Extrait toutes les localités uniques depuis la base de données.
    Utilisé pour l'auto-détection des zones géographiques.
    """
    logger.info("[PARTNER_SERVICE] Extraction des localités distinctes...")
    query = "SELECT DISTINCT localite FROM partenaires WHERE localite IS NOT NULL AND localite != ''"
    try:
        results = db_mgr.execute_query(query, fetch=True)
        if results:
            localities = [str(r['localite']) for r in results]
            print(f"[DATA] {len(localities)} localités trouvées.")
            return localities
        return []
    except Exception as e:
        logger.error(f"Échec de l'extraction des localités : {e}")
        return []

def import_from_csv(file_path):
    """
    Orchestre l'importation massive depuis un fichier CSV.
    Retourne un tuple (success_count, errors_list).
    """
    success_count = 0
    errors = []
    total_rows = 0
    logger.info(f"[PARTNER_SERVICE] Ingestion CSV : {file_path}")
    try:
        with open(file_path, mode='r', encoding='utf-8-sig') as csvfile:
            # On utilise le point-virgule comme délimiteur standard pour les exports Excel
            reader = csv.DictReader(csvfile, delimiter=';')
            
            for i, row in enumerate(reader, 2):  # i commence à 2 (ligne 1 = header)
                data = {
                    # Ensure all expected fields are present, even if empty in CSV
                    'nom': row.get('nom', '').strip(),
                    'localisation': validation_mgr.normalize_locality_name(row.get('localisation', '').strip()),
                    'contact_phone': row.get('telephone', '').strip(),
                    'contact_email': row.get('email', '').strip(),
                    'type': row.get('type', 'Logement'),
                    'description': row.get('description', ''),
                    'prix_public': row.get('prix_public', 0),
                    # Valeurs par défaut pour les champs non présents dans un CSV simple#
                    'outil': 'Manuel',
                    'adresse': '',
                    'quartier': '',
                    'map_link': '',
                    'note_moyenne': 3,
                    'hashtags': '',
                    'registration_number': '',
                    'contact_nom': '',
                    'contact_statut': '',
                    'social_links': '',
                    'contrat_debut': row.get('contrat_debut', ''),
                    'contrat_fin': row.get('contrat_fin', ''),
                    'api_google_maps': '',
                    'api_outlook_calendar': '',
                    'api_google_calendar': ''
                }
                total_rows += 1

                is_valid, msg = validation_mgr.validate_partner_data(
                    data['nom'], data['localisation'],
                    data['contact_phone'], data['contact_email']
                )

                if is_valid:
                    data['prix_tat'] = pricing_mgr.calculate_tat_price(data['prix_public'])
                    # Construction du tuple dans l'ordre strict des colonnes INSERT
                    fields_order = [
                        'nom', 'type', 'outil', 'localisation', 'adresse', 'quartier', 'map_link', 
                        'description', 'note_moyenne', 'prix_public', 'prix_tat', 'hashtags',
                        'registration_number', 'contact_nom', 'contact_statut', 'contact_email', 
                        'contact_phone', 'social_links', 'contrat_debut', 'contrat_fin',
                        'api_google_maps', 'api_outlook_calendar', 'api_google_calendar'
                    ]
                    data_tuple = tuple(data.get(k) for k in fields_order)
                    save_partner_data(data_tuple, None)
                    success_count += 1
                    _send_notification(f"Importé : {data['nom']}", "info")
                else:
                    errors.append(f"Ligne {i} ({data.get('nom', 'N/A')}): {msg}")

        # Construction du rapport de résultat (Logique métier de reporting)
        error_count = len(errors)
        report = f"✅ {success_count} partenaires importés."
        if error_count > 0:
            report += f"\n❌ {error_count} erreurs détectées.\n\nTop 10 :\n" + "\n".join(errors[:10])

        logger.info(f"[PARTNER_SERVICE] Import CSV terminé. Succès: {success_count}, Échecs: {error_count}")
        return error_count == 0, report, success_count, error_count, errors

    except Exception as e:
        logger.error(f"[PARTNER_SERVICE] Erreur fatale lors de l'import CSV : {e}")
        logger.error(f"Erreur lors du traitement du CSV : {e}")
        return False, f"❌ Erreur critique lors de l'importation : {e}", 0, total_rows, [str(e)]
    

def process_save_by_role(data, user_role, editing_name=None):
    """
    Orchestre l'enregistrement selon le rôle de l'utilisateur (Objectif 34).
    Retourne un tuple (success, action_type, message).
    """
    # 1. Cas 'Employee' : Restriction au commentaire si on édite un partenaire existant
    logger.info(f"[PARTNER_SERVICE] Traitement sauvegarde par rôle : {user_role}")
    if permission_service.is_allowed(user_role, permission_service.ADD_COMMENT_ONLY) and editing_name:
        new_comment = data.get('description', '')
        res = add_comment_to_description(editing_name, new_comment)
        if res:
            msg = "Commentaire ajouté avec succès (Mode Employee)"
            _send_notification(msg, "success")
            logger.info("[PARTNER_SERVICE] Ajout simple de commentaire réussi.")
            return res, "COMMENT", msg
        _send_notification("Échec de l'ajout du commentaire.", "error")
        return None, None, "Échec de l'ajout du commentaire."

    # 2. Cas standard (Admin/Editor/Company) : Save complet
    try:
        # Normalisation de la localité (Data Quality)
        # Chiffrement des données sensibles (UBO, bancaires)
        data = encryption_service.secure_payload(data)

        data['localisation'] = validation_mgr.normalize_locality_name(data.get('localisation', ''))

        # Conversion dict -> tuple pour correspondre à la signature de save_partner_data
        # L'ordre doit être identique aux colonnes SQL définies dans save_partner_data
        fields = [
            'nom', 'type', 'outil', 'localisation', 'adresse', 'quartier', 'map_link', 
            'description', 'note_moyenne', 'prix_public', 'prix_tat', 'hashtags', 
            'registration_number', 'contact_nom', 'contact_statut', 'contact_email',
            'nom_gerant', 'numero_tva', 'iban', 'swift_bic', 'ubo_nom', 'ubo_dob', 'ubo_adresse', 'ubo_consent',
            'contact_phone', 'social_links', 'contrat_debut', 'contrat_fin',
            'api_google_maps', 'api_outlook_calendar', 
            'api_google_calendar'
        ]
        
        # On s'assure que les prix sont des nombres
        data['prix_public'] = float(data.get('prix_public') or 0)
        data['prix_tat'] = float(data.get('prix_tat') or 0)
        
        data_tuple = tuple(data.get(k, '') for k in fields)
        
        result = save_partner_data(data_tuple, editing_name)
        if result is None:
            raise Exception("Erreur lors de l'exécution de la requête SQL")
        
        if editing_name:
            action_type = "UPDATE"
            msg = f"Partenaire {data['nom']} mis à jour."
        else:
            action_type = "ADD"
            msg = f"Nouveau partenaire {data['nom']} créé."
        logger.info(f"[PARTNER_SERVICE] Sauvegarde {action_type} réussie.")
            
        _send_notification(msg, "success")
        return result, action_type, msg
    except Exception as e:
        logger.error(f"Erreur dans process_save_by_role : {e}")
        _send_notification(f"Erreur de sauvegarde : {str(e)}", "error")
        return None, None, str(e)
