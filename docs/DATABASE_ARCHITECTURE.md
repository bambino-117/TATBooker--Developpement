# Architecture de la Base de Données - TATBooker

## Vue d'ensemble

Le gestionnaire de base de données TATBooker utilise un **pattern Factory avec abstraction** pour supporter transparemment à la fois **SQLite** et **PostgreSQL**.

```
┌─────────────────────────────────────────────────────┐
│   Code Application (services, contrôleurs, etc.)     │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
      ┌──────────────────────────────┐
      │   Fonctions Proxy Globales   │
      │ (execute_query, get_conn...)  │
      └──────────────┬───────────────┘
                     │
                     ▼
      ┌──────────────────────────────┐
      │   DatabaseFactory.get_manager │
      │        (Singleton)             │
      └──────────────┬───────────────┘
                     │
         ┌───────────┴──────────────┐
         ▼                          ▼
  ┌────────────────┐        ┌──────────────────┐
  │  SQLiteManager │        │ PostgreSQLManager│
  │  (Concret)     │        │  (Concrete)      │
  └────────────────┘        └──────────────────┘
         │                          │
         └───────────┬──────────────┘
                     ▼
         ┌───────────────────────┐
         │ BaseDatabaseManager   │
         │   (Abstract Interface)│
         └───────────────────────┘
```

## Composants

### 1. **DatabaseConfig**
Configuration centralisée détectant automatiquement le type de base de données.

```python
db_config = DatabaseConfig()
# Détecte PostgreSQL via variables d'environnement
# Sinon utilise SQLite par défaut
```

**Variables d'environnement PostgreSQL :**
```bash
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=motdepasse
DB_NAME=tatbooker
```

### 2. **BaseDatabaseManager (Interface Abstraite)**
Définit le contrat pour tous les gestionnaires de bases de données.

```python
class BaseDatabaseManager(ABC):
    @abstractmethod
    def get_connection(self): ...
    
    @abstractmethod
    def execute_query(query, params, fetch): ...
    
    @abstractmethod
    def execute_script(sql_content): ...
    
    @abstractmethod
    def table_exists(table_name): ...
    
    @abstractmethod
    def get_last_insert_id(): ...
```

### 3. **SQLiteDatabaseManager**
Implémentation concrète pour SQLite.

- Fichier local : `tatbooker.db`
- Mode par défaut
- Léger et sans serveur
- Idéal pour développement et tests

### 4. **PostgreSQLDatabaseManager**
Implémentation concrète pour PostgreSQL.

- Serveur réseau
- Haute performance et scalabilité
- Support multi-utilisateur
- Requiert l'installation de `psycopg2` : `pip install psycopg2-binary`

**Conversion automatique SQLite → PostgreSQL :**
- `?` → `%s` (placeholders)
- `INTEGER PRIMARY KEY AUTOINCREMENT` → `SERIAL PRIMARY KEY`
- `PRAGMA` → ignoré (PostgreSQL)

### 5. **DatabaseFactory**
Pattern Factory créant le gestionnaire approprié.

```python
manager = DatabaseFactory.get_manager()  # Singleton
```

## Utilisation

### Configuration automatique
Le système détecte automatiquement la base de données :

```python
# Par défaut : SQLite
config = DatabaseConfig()
print(config.db_type)  # DatabaseType.SQLITE

# Si variables d'env PostgreSQL sont définies : PostgreSQL
# Pour forcer PostgreSQL, définir les variables d'env et redémarrer
```

### Exécution de requêtes
Les fonctions proxy globales restent identiques :

```python
# Code existant - fonctionne avec SQLite et PostgreSQL
result = execute_query("SELECT * FROM users WHERE id = ?", (1,), fetch=True)

# Insertion
execute_query("INSERT INTO users (username, password) VALUES (?, ?)", 
              ("john", "hashed_pwd"))

# Obtenir le dernier ID inséré
last_id = get_last_insert_rowid()
```

### Vérifier le type de BD en cours
```python
info = get_database_info()
print(info["type"])  # "sqlite" ou "postgresql"
```

## Migration SQLite → PostgreSQL

### Étape 1 : Installer PostgreSQL
```bash
# Windows : Télécharger depuis https://www.postgresql.org/download/windows/
# macOS : brew install postgresql
# Linux : sudo apt-get install postgresql
```

### Étape 2 : Installer le pilote Python
```bash
pip install psycopg2-binary
```

### Étape 3 : Créer la base de données
```sql
-- Sur PostgreSQL
CREATE DATABASE tatbooker;
CREATE USER tatbooker_user WITH PASSWORD 'secure_password';
ALTER ROLE tatbooker_user SET client_encoding TO 'utf8';
GRANT ALL PRIVILEGES ON DATABASE tatbooker TO tatbooker_user;
```

### Étape 4 : Configurer les variables d'environnement
```bash
# .env ou variables système
DB_HOST=localhost
DB_PORT=5432
DB_USER=tatbooker_user
DB_PASSWORD=secure_password
DB_NAME=tatbooker
```

### Étape 5 : Redémarrer l'application
```bash
python main_webapp.py
# Le système détectera PostgreSQL et basculera automatiquement
```

### Étape 6 : Exporter les données de SQLite (optionnel)
```python
# Utiliser un outil comme pgloader
pgloader sqlite:///tatbooker.db postgresql://user:pwd@host:5432/tatbooker
```

## Rétro-compatibilité

Toutes les fonctions existantes continuent de fonctionner :

```python
# Fonctions globales proxy
get_connection()              # ✓ Compatible
execute_query(...)            # ✓ Compatible  
get_last_insert_rowid()       # ✓ Compatible
run_sql_script(...)           # ✓ Compatible
sanitize_input(...)           # ✓ Compatible
list_backups()                # ✓ SQLite uniquement
restore_backup(...)           # ✓ SQLite uniquement
check_system_integrity()      # ✓ Compatible
initialize_db()               # ✓ Compatible (adaptée aux 2 BD)
```

## Meilleures pratiques

### ✓ À faire
```python
# Utiliser les fonctions proxy globales
execute_query(query, params, fetch=True)

# Pour PostgreSQL, utiliser RETURNING pour récupérer les IDs
if db_config.db_type == DatabaseType.POSTGRESQL:
    query = "INSERT INTO users (...) VALUES (...) RETURNING id"
    result = execute_query(query, params, fetch=True)
    id = result[0][0]  # PostgreSQL retourne les IDs
```

### ✗ À éviter
```python
# Ne pas importer sqlite3 directement (ne fonctionne que pour SQLite)
import sqlite3  # ✗ Mauvais

# Utiliser les fonctions du gestionnaire à la place
from datas.database_manager import get_connection
conn = get_connection()  # ✓ Bon - fonctionne pour SQLite ET PostgreSQL
```

## Tester les deux bases de données

### Tester avec SQLite (par défaut)
```bash
python main_webapp.py
# Utilise tatbooker.db automatiquement
```

### Tester avec PostgreSQL
```bash
# Définir les variables d'env
export DB_HOST=localhost
export DB_PORT=5432
export DB_USER=postgres
export DB_PASSWORD=password
export DB_NAME=tatbooker

# Lancer l'app
python main_webapp.py
```

## Dépannage

### PostgreSQL : `psycopg2 not installed`
```bash
pip install psycopg2-binary
```

### PostgreSQL : `connection refused`
Vérifier que le serveur PostgreSQL est lancé et accessible avec les credentials correctes.

### PostgreSQL : `column not found`
Vérifier la conversion SQLite → PostgreSQL pour les placeholders (? → %s).

### SQLite : `database is locked`
Réduire le timeout ou utiliser WAL mode (Write-Ahead Logging).

## Architecture future

- [ ] Support MySQL/MariaDB
- [ ] Connection pooling (pgbouncer pour PostgreSQL)
- [ ] Migration automatique des données
- [ ] Outils d'export/import
- [ ] Performance monitoring
