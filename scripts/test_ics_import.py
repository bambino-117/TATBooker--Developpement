import os
import sys
from pathlib import Path
import unittest
import tempfile

# Ajout du chemin racine pour les imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from integrations.ics_service import process_dropped_ics

class TestIcsImport(unittest.TestCase):
    """
    Vérifie le service d'importation de fichiers ICS.
    """

    def test_import_with_nonexistent_file(self):
        """Vérifie que le traitement échoue proprement si le fichier n'existe pas."""
        # Simulation d'un chemin avec espaces (format typique TkinterDnD2)
        fake_drop_data = "{C:/path/that/does/not exist.ics}"
        partner_name = "Test Hotel"

        success, message = process_dropped_ics(fake_drop_data, partner_name)

        self.assertFalse(success, "L'import doit échouer pour un fichier inexistant.")
        self.assertIn("Fichier non trouvé", message, "Le message d'erreur doit indiquer que le fichier est introuvable.")

    def test_import_with_valid_file(self):
        """Vérifie que le traitement réussit avec un fichier ICS valide."""
        partner_name = "Test Hotel"
        ics_content = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Test Corp//NONSGML v1.0//EN
BEGIN:VEVENT
UID:12345@test.com
DTSTAMP:20260101T120000Z
DTSTART:20260110T100000Z
DTEND:20260110T110000Z
SUMMARY:Test Event
END:VEVENT
END:VCALENDAR"""

        # Créer un fichier temporaire avec du contenu ICS
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.ics', encoding='utf-8') as tmp_file:
            tmp_file.write(ics_content)
            tmp_file_path = tmp_file.name

        success, message = process_dropped_ics(f"{{{tmp_file_path}}}", partner_name)
        os.remove(tmp_file_path) # Nettoyage

        self.assertTrue(success, "L'import doit réussir pour un fichier valide.")
        self.assertIn("1 événement(s) traité(s)", message, "Le message de succès doit indiquer le nombre d'événements.")

if __name__ == "__main__":
    unittest.main(verbosity=2)