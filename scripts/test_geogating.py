import sys
import os
import unittest

# Ajout du chemin racine pour l'import des services
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import infra.permission_service as perms_svc
import core.validation_service as val_svc
 
class TestGeoGating(unittest.TestCase):
    """
    Vérifie le bridage des permissions RGPD basé sur la géolocalisation.
    """

    def setUp(self):
        """Sauvegarde l'état original du cache avant chaque test."""
        self.original_cache_state = val_svc._is_eu_cache

    def tearDown(self):
        """Restaure l'état original du cache après chaque test."""
        val_svc._is_eu_cache = self.original_cache_state

    def test_permissions_for_eu_user(self):
        """Vérifie que les permissions sont restreintes pour un utilisateur en Europe (RGPD)."""
        val_svc._is_eu_cache = True  # Simulation d'un utilisateur en UE
        self.assertTrue(perms_svc.can_monitor_status('Admin'), "L'admin doit toujours pouvoir monitorer.")
        self.assertFalse(perms_svc.can_monitor_status('Company'), "Company ne doit pas pouvoir monitorer en UE.")
        self.assertFalse(perms_svc.can_monitor_status('Employee'), "Employee ne doit pas pouvoir monitorer en UE.")

    def test_permissions_for_non_eu_user(self):
        """Vérifie que les permissions sont complètes pour un utilisateur hors Europe."""
        val_svc._is_eu_cache = False  # Simulation d'un utilisateur hors UE
        self.assertTrue(perms_svc.can_monitor_status('Admin'), "L'admin doit toujours pouvoir monitorer.")
        self.assertTrue(perms_svc.can_monitor_status('Company'), "Company doit pouvoir monitorer hors UE.")
        self.assertTrue(perms_svc.can_monitor_status('Employee'), "Employee doit pouvoir monitorer hors UE.")

if __name__ == "__main__":
    unittest.main(verbosity=2)