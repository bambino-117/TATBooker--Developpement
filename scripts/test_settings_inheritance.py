import sys
import os

import unittest

# Ajout du chemin racine pour les imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import datas.settings_service as settings_svc
import datas.database_manager as db_mgr
 
class TestSettingsInheritance(unittest.TestCase):
    """
    Vérifie que les utilisateurs "esclaves" héritent correctement des paramètres
    de leur utilisateur "maître" (Company).
    """

    @classmethod
    def setUpClass(cls):
        """Initialise la base de données et récupère les utilisateurs de test."""
        db_mgr.initialize_db()
        # Note: Ce test dépend de l'existence des utilisateurs 'leuji' et 'souké'
        # qui devraient être créés par un script de setup (ex: initialize_testers.py)
        res_m = db_mgr.execute_query("SELECT id FROM users WHERE username = 'leuji'", fetch=True)
        res_s = db_mgr.execute_query("SELECT id FROM users WHERE username = 'souké'", fetch=True)
        
        if not res_m or not res_s:
            raise unittest.SkipTest("Utilisateurs de test 'leuji' ou 'souké' non trouvés. Lancez le script d'initialisation.")
            
        cls.master_id = res_m[0][0]
        cls.slave_id = res_s[0][0]

    def setUp(self):
        """Définit des valeurs de test avant chaque test."""
        self.test_margin = "27.5"
        self.test_currency = "USD"
        settings_svc.save_setting("Company", "agency_margin", self.test_margin, user_id=self.master_id)
        settings_svc.save_setting("Company", "currency_main", self.test_currency, user_id=self.master_id)

    def tearDown(self):
        """Nettoie les paramètres de test après chaque test."""
        db_mgr.execute_query("DELETE FROM configuration WHERE user_id = ?", (self.master_id,))

    def test_slave_inherits_margin(self):
        """Vérifie que l'esclave hérite de la marge de l'agence."""
        read_val = settings_svc.get_setting("Company", "agency_margin", user_id=self.slave_id)
        self.assertEqual(read_val, self.test_margin, "L'esclave n'a pas hérité de la marge correcte.")

    def test_slave_inherits_currency(self):
        """Vérifie que l'esclave hérite de la devise principale."""
        read_curr = settings_svc.get_setting("Company", "currency_main", user_id=self.slave_id)
        self.assertEqual(read_curr, self.test_currency, "L'esclave n'a pas hérité de la devise correcte.")

if __name__ == "__main__":
    unittest.main(verbosity=2)