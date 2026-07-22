import sqlite3
import logging
import database_manager as db_mgr

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DATABASE_NAME = 'tatbooker.db'

def insert_partner(cursor, nom, type_partenaire, outil, localisation, adresse, quartier, map_link, description, note, prix_pub, prix_tat, hashtags, registration_number, contact_nom, contact_statut, contact_phone, contact_email, social_links, api_google_maps, api_outlook_calendar, api_google_calendar):
    """Insère un partenaire dans la base de données."""
    try:
        cursor.execute('''
            INSERT INTO partenaires (nom, type, outil, localisation, adresse, quartier, map_link, description, note_moyenne, prix_public, prix_tat, hashtags,
                                     registration_number, contact_nom, contact_statut, contact_phone, contact_email, social_links,
                                     api_google_maps, api_outlook_calendar, api_google_calendar)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (nom, type_partenaire, outil, localisation, adresse, quartier, map_link, description, note, prix_pub, prix_tat, hashtags,
              registration_number, contact_nom, contact_statut, contact_phone, contact_email, social_links,
              api_google_maps, api_outlook_calendar, api_google_calendar))
        logger.info(f"Partenaire inséré : {nom} ({type_partenaire}, {localisation})")
    except sqlite3.IntegrityError as e:
        logger.warning(f"Erreur d'intégrité lors de l'insertion de {nom}: {e}. Peut-être déjà existant.")
    except Exception as e:
        logger.error(f"Erreur inattendue lors de l'insertion de {nom}: {e}")

# =============================================================================
# Fonction Principale de Population de la Base de Données
# =============================================================================

def populate_fictitious_partners():
    """Popule la base de données avec des partenaires fictifs."""
    db_mgr.initialize_db() # Utilise la logique de migration centrale
    
    try:
        conn = db_mgr.get_connection()
        cursor = conn.cursor()
        logger.info(f"Connexion à la base de données '{DATABASE_NAME}' établie.")

        partners_to_insert = [
            # Logements Johannesburg
            ("The Urban Oasis Hotel", "Logement", "Manuel", "Johannesburg", "123 Main St", "Centre-ville", "https://maps.app.goo.gl/urban", "Hôtel moderne au cœur de Joburg.", 4.5, 120.0, 100.0, "#city #luxury", "REG12345", "John Doe", "Manager", "+27111234567", "john.doe@urban.com", "fb.com/urban", "API_GM_URBAN", "API_OC_URBAN", "API_GC_URBAN"),
            ("Joburg City Loft", "Logement", "Manuel", "Johannesburg", "456 High St", "Maboneng", "https://maps.app.goo.gl/loft", "Appartement élégant avec vue sur la ville.", 4.2, 85.0, 75.0, "#view #modern", "REG67890", "Jane Smith", "Owner", "+27119876543", "jane.smith@loft.com", "instagram.com/loft", "API_GM_LOFT", "API_OC_LOFT", "API_GC_LOFT"),
            ("Garden View Guesthouse", "Logement", "Manuel", "Johannesburg", "789 Garden Rd", "Rosebank", "https://maps.app.goo.gl/garden", "Maison d'hôtes paisible avec jardin.", 4.8, 95.0, 80.0, "#garden #quiet", "REG11223", "Peter Jones", "Host", "+27115551234", "peter.jones@garden.com", "twitter.com/garden", "API_GM_GARDEN", "API_OC_GARDEN", "API_GC_GARDEN"),
            # Logements Cape Town
            ("Table Mountain Suites", "Logement", "Manuel", "Cape Town", "1 Table View", "Camps Bay", "https://maps.app.goo.gl/table", "Hôtel de luxe avec vue sur Table Mountain.", 4.9, 250.0, 210.0, "#view #luxury", "REG33445", "Sarah Connor", "GM", "+27211234567", "sarah.c@table.com", "fb.com/table", "API_GM_TABLE", "API_OC_TABLE", "API_GC_TABLE"),
            ("Waterfront Apartments", "Logement", "Manuel", "Cape Town", "2 Waterfront Dr", "V&A Waterfront", "https://maps.app.goo.gl/waterfront", "Appartements modernes près du V&A Waterfront.", 4.6, 180.0, 160.0, "#waterfront #modern", "REG55667", "Michael Bay", "Concierge", "+27219876543", "michael.b@waterfront.com", "instagram.com/waterfront", "API_GM_WATER", "API_OC_WATER", "API_GC_WATER"),
            ("Bo-Kaap Boutique Hotel", "Logement", "Manuel", "Cape Town", "3 Wale St", "Bo-Kaap", "https://maps.app.goo.gl/bokaap", "Hôtel charmant dans le quartier coloré de Bo-Kaap.", 4.4, 110.0, 95.0, "#culture #colorful", "REG77889", "Fatima Khan", "Owner", "+27215551234", "fatima.k@bokaap.com", "twitter.com/bokaap", "API_GM_BOKAAP", "API_OC_BOKAAP", "API_GC_BOKAAP"),
            # Activités Johannesburg
            ("Soweto Bicycle Tour", "Activité", "Manuel", "Johannesburg", "Vilakazi St", "Soweto", "https://maps.app.goo.gl/soweto", "Découvrez Soweto à vélo avec un guide local.", 4.7, 40.0, 35.0, "#history #bike", "ACT11122", "Thabo Mbeki", "Guide", "+27113334455", "thabo.m@soweto.com", "fb.com/soweto", "API_GM_SOWETO", "API_OC_SOWETO", "API_GC_SOWETO"),
            ("Apartheid Museum Visit", "Activité", "Manuel", "Johannesburg", "Gold Reef City", "Ormonde", "https://maps.app.goo.gl/apartheid", "Visite éducative du musée de l'Apartheid.", 4.8, 25.0, 25.0, "#museum #history", "ACT33344", "Nomusa Dlamini", "Curator", "+27117778899", "nomusa.d@apartheid.com", "instagram.com/apartheid", "API_GM_APART", "API_OC_APART", "API_GC_APART"),
            ("Gold Reef City Theme Park", "Activité", "Manuel", "Johannesburg", "Northern Pkwy", "Ormonde", "https://maps.app.goo.gl/goldreef", "Parc d'attractions sur le thème de la ruée vers l'or.", 4.3, 55.0, 50.0, "#fun #family", "ACT55566", "David Jones", "Ops Manager", "+27112223344", "david.j@goldreef.com", "twitter.com/goldreef", "API_GM_GOLD", "API_OC_GOLD", "API_GC_GOLD"),
            # Activités Cape Town
            ("Table Mountain Cableway", "Activité", "Manuel", "Cape Town", "Tafelberg Rd", "Camps Bay", "https://maps.app.goo.gl/cableway", "Téléphérique pour une vue panoramique sur Cape Town.", 4.9, 30.0, 28.0, "#view #nature", "ACT77788", "Emily White", "Manager", "+27214445566", "emily.w@tablecable.com", "fb.com/tablecable", "API_GM_CABLE", "API_OC_CABLE", "API_GC_CABLE"),
            ("Robben Island Tour", "Activité", "Manuel", "Cape Town", "Nelson Mandela Gateway", "V&A Waterfront", "https://maps.app.goo.gl/robben", "Visite historique de la prison de Robben Island.", 4.7, 45.0, 45.0, "#history #ferry", "ACT99900", "Sipho Dlamini", "Historian", "+27218889900", "sipho.d@robben.com", "instagram.com/robben", "API_GM_ROBBEN", "API_OC_ROBBEN", "API_GC_ROBBEN"),
            ("Cape Winelands Tasting", "Activité", "Manuel", "Cape Town", "R44", "Stellenbosch", "https://maps.app.goo.gl/winelands", "Dégustation de vins dans les vignobles du Cap.", 4.8, 70.0, 60.0, "#wine #nature", "ACT10112", "Chloe Green", "Sommelier", "+27211112233", "chloe.g@winelands.com", "twitter.com/winelands", "API_GM_WINE", "API_OC_WINE", "API_GC_WINE"),
        ]

        for partner_data in partners_to_insert:
            insert_partner(cursor, *partner_data)

        conn.commit()
        logger.info("Tous les partenaires fictifs ont été insérés (ou mis à jour si déjà existants).")
    except Exception as e:
        logger.critical(f"Erreur fatale lors de la population des partenaires : {e}")
    finally:
        if conn:
            conn.close()
            logger.info("Connexion à la base de données fermée.")

# =============================================================================
# Point d'entrée du script
# =============================================================================

if __name__ == "__main__":
    populate_fictitious_partners()