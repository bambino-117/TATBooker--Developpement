CREATE TABLE Partenaires (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom VARCHAR(255) NOT NULL,
    type VARCHAR(100), -- "hébergement", "activité", "transport"
    outil_calendrier VARCHAR(100), -- "Excel", "Google Calendar", "PMS_X"
    localisation VARCHAR(100), -- Ville principale
    adresse TEXT,
    quartier VARCHAR(100),
    map_link TEXT,
    description TEXT,
    logo_url TEXT,
    note_moyenne REAL DEFAULT 0.0,
    volume_booke INTEGER DEFAULT 0,
    prix_public REAL,
    prix_tat REAL,
    hashtags TEXT,
    registration_number TEXT,
    contact_nom TEXT,
    contact_statut TEXT,
    contact_phone TEXT,
    contact_email TEXT,
    social_links TEXT,
    api_google_maps TEXT,
    api_outlook_calendar TEXT,
    api_google_calendar TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Disponibilités (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    partenaire_id INTEGER REFERENCES Partenaires(id),
    date_debut TIMESTAMP NOT NULL,
    date_fin TIMESTAMP NOT NULL,
    statut VARCHAR(50) DEFAULT 'disponible', -- "disponible", "réservé", "maintenance"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);