-- Désactivation des clés étrangères pour la migration
PRAGMA foreign_keys=OFF;

BEGIN TRANSACTION;

-- 1. Création de la table avec le nouveau DEFAULT 'Lead'
CREATE TABLE prospects_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    localite TEXT,
    type TEXT DEFAULT 'Logement',
    contact_nom TEXT,
    email TEXT,
    telephone TEXT,
    notes TEXT,
    statut TEXT DEFAULT 'Lead',
    dernier_contact TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Migration des données existantes (on conserve les statuts déjà définis)
INSERT INTO prospects_new (id, nom, localite, type, contact_nom, email, telephone, notes, statut, dernier_contact, created_at)
SELECT id, nom, localite, type, contact_nom, email, telephone, notes, IFNULL(statut, 'Lead'), dernier_contact, created_at FROM prospects;

-- 3. Remplacement de la table
DROP TABLE prospects;
ALTER TABLE prospects_new RENAME TO prospects;

COMMIT;
PRAGMA foreign_keys=ON;