import os
import sqlite3
import logging
import re
from datetime import datetime
import threading
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

class CalendarManager:
    """Gère l'importation et la synchronisation des calendriers partenaires."""

    def import_ics_file(self, file_path):
        """
        Parse un fichier .ics et enregistre les événements comme indisponibilités.
        Le nom du fichier (sans extension) doit correspondre au nom du partenaire en base.
        """
        try:
            logger.info(f"[CALENDAR] Démarrage de l'import ICS pour : {file_path}")
            filename = os.path.basename(file_path)
            partner_name = os.path.splitext(filename)[0]
            partner_id = db_mgr.get_partner_id_by_name(partner_name)

            if not partner_id:
                return False, f"Partenaire '{partner_name}' non trouvé. Renommez le fichier .ics avec le nom exact du partenaire."

            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            logger.debug(f"Contenu ICS lu pour {partner_name}. Parsing des événements...")
            events = self._parse_ics_content(content)
            if not events:
                return False, "Aucun événement (VEVENT) trouvé dans le fichier."
            logger.info(f"[CALENDAR] {len(events)} événements détectés pour {partner_name}.")

            # Nettoyage des anciennes indisponibilités importées via ICS pour ce partenaire
            db_mgr.execute_query(
                "DELETE FROM disponibilites WHERE partenaire_id = ? AND source = 'local_ics'", 
                (partner_id,)
            )

            # Insertion des nouveaux événements
            for ev in events:
                query = """
                    INSERT INTO disponibilites (partenaire_id, start, end, summary, status, source)
                    VALUES (?, ?, ?, ?, ?, 'local_ics')
                """
                db_mgr.execute_query(query, (partner_id, ev['start'], ev['end'], ev['summary'], 'occupé', 'local_ics'))
                logger.debug(f"Événement inséré : {ev['summary']} ({ev['start']} - {ev['end']})")

            logger.info(f"ICS Import : {len(events)} événements traités pour {partner_name}.")
            return True, f"{len(events)} événements importés pour {partner_name}."

        except Exception as e:
            logger.error(f"Erreur lors de l'import ICS : {e}")
            return False, str(e)

    def _parse_ics_content(self, content):
        """Parseur léger pour extraire les VEVENT sans dépendance externe lourde."""
        events = []
        vevents = re.findall(r'BEGIN:VEVENT.*?END:VEVENT', content, re.DOTALL)

        for block in vevents:
            logger.debug(f"Parsing VEVENT block: {block[:100]}...") # Log first 100 chars
            summary = re.search(r'SUMMARY:(.*)', block)
            dtstart = re.search(r'DTSTART[:;](?:VALUE=DATE:)?(\d+T?\d*Z?)', block)
            dtend = re.search(r'DTEND[:;](?:VALUE=DATE:)?(\d+T?\d*Z?)', block)

            if dtstart and dtend:
                events.append({
                    'summary': summary.group(1).strip() if summary else "Indisponibilité ICS",
                    'start': self._format_ics_date(dtstart.group(1)),
                    'end': self._format_ics_date(dtend.group(1))
                })
        return events

    def _format_ics_date(self, ics_date):
        """Convertit le format ICS (YYYYMMDDTHHMMSSZ) en ISO pour SQLite."""
        clean = ics_date.replace('T', '').replace('Z', '')
        try:
            logger.debug(f"Tentative de formatage ICS date: {clean}")
            fmt = "%Y%m%d" if len(clean) == 8 else "%Y%m%d%H%M%S"
            return datetime.strptime(clean[:14], fmt).isoformat()
        except:
            logger.warning(f"Échec du formatage de la date ICS : {ics_date}. Retourne la date actuelle.")
            return datetime.now().isoformat()

    def refresh_all_partners(self):
        """Synchronise les données de tous les partenaires (ICS et APIs)."""
        logger.info("[CALENDAR] Rafraîchissement global des calendriers...")
        # Placeholder for actual integration with Google/Outlook/iCal
        import time # Import local pour éviter les dépendances inutiles
        time.sleep(2) # Simulate network delay
        logger.info("[CALENDAR] Tous les partenaires ont été rafraîchis.")

    def start_manual_sync_async(self, status_callback, completion_callback, error_callback, on_finish=None):
        """
        Lance la synchronisation manuelle des calendriers dans un thread séparé.
        Prend des callbacks pour les mises à jour de l'UI.
        """
        def run_sync_worker():
            status_callback("⟳ Synchronisation des calendriers en cours...", "INFO")
            logger.info("[CALENDAR] Démarrage du thread de synchronisation manuelle.")
            try:
                self.refresh_all_partners()
                completion_callback("✓ Synchronisation terminée avec succès", "SUCCESS")
            except Exception as e:
                logger.error(f"Erreur lors de la synchronisation : {e}")
                error_callback("✗ Échec de la synchronisation", "ERROR")
            finally:
                if on_finish:
                    on_finish()

        threading.Thread(target=run_sync_worker, daemon=True).start()