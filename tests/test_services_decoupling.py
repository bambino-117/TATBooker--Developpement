import unittest
import os
import sys

# Ajout du chemin racine pour les imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import core.pricing_service as pricing_mgr
import core.validation_service as validation_mgr
import datas.partner_service as ps_mgr

class TestServicesDecoupling(unittest.TestCase):
    """
    Vérifie que les services métiers ne contiennent aucune référence à l'UI (Tkinter/self).
    Objectif 34 - Tests de Non-Régression.
    """

    def test_pricing_service_standalone(self):
        """Vérifie le mapping monétaire sans contexte UI."""
        symbol = pricing_mgr.get_currency_symbol("ZAR")
        self.assertEqual(symbol, "R")
        symbol_unknown = pricing_mgr.get_currency_symbol("XYZ")
        self.assertEqual(symbol_unknown, "XYZ")

    def test_validation_service_standalone(self):
        """Vérifie le mapping géographique sans contexte UI."""
        fmt = validation_mgr.get_registration_format("FR")
        self.assertIn("SIRET", fmt)
        fmt_default = validation_mgr.get_registration_format("UNKNOWN")
        self.assertEqual(fmt_default, "Registration Number")

    def test_locality_normalization(self):
        """Vérifie la robustesse de l'algorithme de normalisation des localités."""
        # Espaces et Casse
        self.assertEqual(validation_mgr.normalize_locality_name("  pariS   "), "Paris")
        self.assertEqual(validation_mgr.normalize_locality_name("port elizabeth"), "Port Elizabeth")
        self.assertEqual(validation_mgr.normalize_locality_name("  NEW   YORK  "), "New York")
        # Noms composés (Tirets)
        self.assertEqual(validation_mgr.normalize_locality_name("saint-denis"), "Saint-Denis")
        # Valeurs limites
        self.assertEqual(validation_mgr.normalize_locality_name(""), "")
        self.assertEqual(validation_mgr.normalize_locality_name(None), "")

    def test_partner_save_logic_decoupling(self):
        """
        Vérifie que la logique de sauvegarde par rôle peut être appelée 
        sans passer par l'instance AppBoboRecrute.
        """
        dummy_data = {
            'nom': 'Test Partner',
            'localisation': 'Test City',
            'contact_phone': '+27821234567',
            'contact_email': 'test@test.com',
            'prix_public': '1000'
        }
        # On teste ici uniquement la validation de la logique de routage, 
        # pas l'insertion réelle (nécessite un mock DB pour un test unitaire pur)
        try:
            # Un appel avec un rôle restreint ne doit pas lever d'erreur UI
            ps_mgr.process_save_by_role(dummy_data, "Employee", editing_name=None)
        except NameError as e:
            self.fail(f"Dépendance UI détectée dans PartnerService : {e}")

if __name__ == '__main__':
    unittest.main()
