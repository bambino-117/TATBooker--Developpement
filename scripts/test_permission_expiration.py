import sys
import os
from datetime import datetime, timedelta
import unittest
from unittest.mock import patch

# Ajout du chemin racine pour l'import des services
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import infra.permission_service as perms_svc

class TestPermissionExpiration(unittest.TestCase):
    """
    Vérifie la logique d'expiration des permissions granulaires.
    """

    def test_permission_expires_correctly(self):
        """
        Simule le passage du temps pour vérifier qu'une permission expire.
        """
        user_id = 999
        perm_to_test = "ACCESS_PARTNERS"
        start_time = datetime(2026, 1, 1, 12, 0, 0)
        expiry_time = start_time + timedelta(seconds=10)

        # Préparation d'une permission de test qui expire
        test_perms = {
            perm_to_test: {
                "value": True,
                "expires_at": expiry_time.isoformat()
            }
        }

        # On "mock" (simule) la fonction qui récupère les permissions et la date/heure actuelle
        with patch('infra.permission_service.get_user_granular_permissions', return_value=test_perms):
            # Scénario 1: Le temps n'a pas encore expiré
            with patch('infra.permission_service.datetime') as mock_datetime:
                mock_datetime.now.return_value = start_time + timedelta(seconds=5)
                is_allowed_before = perms_svc.is_allowed("Employee", perm_to_test, user_id=user_id)
                self.assertTrue(is_allowed_before, "L'accès doit être autorisé avant l'expiration.")

            # Scénario 2: Le temps a expiré
            with patch('infra.permission_service.datetime') as mock_datetime:
                mock_datetime.now.return_value = start_time + timedelta(seconds=15)
                is_allowed_after = perms_svc.is_allowed("Employee", perm_to_test, user_id=user_id)
                self.assertFalse(is_allowed_after, "L'accès doit être refusé après l'expiration.")


if __name__ == "__main__":
    unittest.main(verbosity=2)