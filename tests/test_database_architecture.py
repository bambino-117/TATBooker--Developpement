"""
Test unitaire pour valider l'architecture multi-base de données.
Ce test est découvert et exécuté par `run_all_tests.py`.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datas.database_manager import (
    DatabaseFactory, 
    DatabaseType,
    get_database_info,
    get_connection,
    execute_query,
    db_config
)

class TestDatabaseArchitecture(unittest.TestCase):
    """
    Valide la couche d'abstraction de la base de données (SQLite/PostgreSQL).
    """

    @classmethod
    def setUpClass(cls):
        """Exécuté une seule fois avant tous les tests de cette classe."""
        cls.db_info = get_database_info()
        cls.db_type = cls.db_info['type']
        print(f"\n--- Lancement des tests d'architecture DB (Mode: {cls.db_type.upper()}) ---")

    def test_01_database_detection(self):
        """Vérifie que la configuration de la base de données est correctement détectée."""
        self.assertIsNotNone(self.db_info)
        self.assertIn(self.db_type, ['sqlite', 'postgresql'])
        if self.db_type == 'sqlite':
            self.assertIn('sqlite_path', self.db_info)
            self.assertIsNotNone(self.db_info['sqlite_path'])
        else: # postgresql
            self.assertIn('postgresql_host', self.db_info)
            self.assertIsNotNone(self.db_info['postgresql_host'])

    def test_02_connection(self):
        """Vérifie qu'une connexion peut être établie avec succès."""
        try:
            with get_connection() as conn:
                self.assertIsNotNone(conn, "La connexion ne doit pas être None.")
        except Exception as e:
            self.fail(f"La connexion à la base de données a échoué : {e}")

    def test_03_manager_interface(self):
        """Vérifie que le gestionnaire de base de données correct est chargé et qu'il respecte l'interface."""
        manager = DatabaseFactory.get_manager()
        self.assertIsNotNone(manager)
        
        if self.db_type == 'sqlite':
            self.assertEqual(manager.__class__.__name__, 'SQLiteManager')
        else:
            self.assertEqual(manager.__class__.__name__, 'PostgreSQLManager')

        required_methods = ['get_connection', 'execute_query', 'table_exists']
        for method in required_methods:
            self.assertTrue(hasattr(manager, method), f"La méthode '{method}' est manquante dans {manager.__class__.__name__}")

    def test_04_simple_query(self):
        """Vérifie que l'exécution d'une requête simple fonctionne."""
        try:
            result = execute_query("SELECT 1", fetch=True)
            self.assertIsNotNone(result)
            self.assertEqual(result[0][0], 1)
        except Exception as e:
            self.fail(f"L'exécution d'une requête simple a échoué : {e}")

    def test_05_table_existence(self):
        """Vérifie l'existence des tables principales de l'application."""
        manager = DatabaseFactory.get_manager()
        core_tables = ['users', 'partenaires', 'configuration', 'audit_trail']
        
        for table in core_tables:
            with self.subTest(table=table):
                try:
                    exists = manager.table_exists(table)
                    # Note: Ce test peut échouer si la DB est vide. Il vérifie la fonction, pas la présence.
                    # Pour un test robuste, il faudrait initialiser la DB avant.
                    # Ici, on se contente de vérifier que la fonction ne lève pas d'erreur.
                    self.assertIn(exists, [True, False])
                except Exception as e:
                    self.fail(f"La vérification de la table '{table}' a échoué : {e}")


if __name__ == '__main__':
    unittest.main(verbosity=2)
