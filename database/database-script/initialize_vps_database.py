import sqlite3
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

def load_environment():
    """Charge les variables d'environnement depuis le fichier .env s'il existe"""
    env_file = Path(".env")
    if env_file.exists():
        load_dotenv(dotenv_path=env_file)
        return True
    return False

# Charger les variables d'environnement avant toute autre opération
env_loaded = load_environment()

# Configuration du logging avec les paramètres du .env
log_level_str = os.environ.get("LOG_LEVEL", "INFO")
log_level = getattr(logging, log_level_str.upper(), logging.INFO)
log_file = os.environ.get("LOG_FILE", "database_init.log")

logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

if env_loaded:
    logger.info("Variables d'environnement chargées depuis .env")
else:
    logger.info("Aucun fichier .env trouvé, utilisation des valeurs par défaut")

def create_database_directory():
    """Crée le répertoire de la base de données s'il n'existe pas"""
    db_dir = Path(os.environ.get("DB_DIRECTORY", "../data"))
    db_dir.mkdir(exist_ok=True)
    return db_dir

def initialize_database(db_path):
    """Crée la structure de la base de données"""
    conn = None
    try:
        logger.info(f"Création de la base de données à {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Création de la table USER
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS USER (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        ''')

        # Création de la table MODEL
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS MODEL (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usernameModel TEXT NOT NULL UNIQUE,
            codeModel TEXT NOT NULL
        )
        ''')

        # Création de la table ACTION
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ACTION (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            top50 BOOLEAN DEFAULT 0,
            sub BOOLEAN DEFAULT 0,
            commentaire BOOLEAN DEFAULT 0,
            gotEm BOOLEAN DEFAULT 0
        )
        ''')

        # Création de la table APPARTENIR
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS APPARTENIR (
            model_id INTEGER,
            user_id INTEGER,
            PRIMARY KEY (model_id, user_id),
            FOREIGN KEY (model_id) REFERENCES MODEL(id),
            FOREIGN KEY (user_id) REFERENCES USER(id)
        )
        ''')

        # Création de la table DECLENCHER
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS DECLENCHER (
            action_id INTEGER,
            model_id INTEGER,
            PRIMARY KEY (action_id, model_id),
            FOREIGN KEY (action_id) REFERENCES ACTION(id),
            FOREIGN KEY (model_id) REFERENCES MODEL(id)
        )
        ''')

        conn.commit()
        logger.info("Structure de la base de données créée avec succès")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la création de la base de données: {e}")
        if conn:
            conn.close()
        sys.exit(1)

def create_admin_user(conn, admin_email, admin_password):
    """Crée un utilisateur administrateur si aucun n'existe"""
    try:
        cursor = conn.cursor()
        
        # Vérifier si un utilisateur admin existe déjà
        cursor.execute("SELECT COUNT(*) FROM USER WHERE email = ?", (admin_email,))
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO USER (email, password) VALUES (?, ?)", 
                          (admin_email, admin_password))
            conn.commit()
            logger.info(f"Utilisateur administrateur {admin_email} créé avec succès")
        else:
            logger.info(f"L'utilisateur administrateur {admin_email} existe déjà")
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la création de l'utilisateur admin: {e}")

def import_models_from_file(conn, file_path):
    """Importe des modèles depuis un fichier formaté"""
    if not os.path.exists(file_path):
        logger.warning(f"Le fichier {file_path} n'existe pas. Aucun modèle importé.")
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            models_data = f.readlines()
        
        cursor = conn.cursor()
        models_added = 0
        
        for line in models_data:
            line = line.strip()
            if ':' in line:
                username, code = line.split(':', 1)
                
                # Vérifier si le modèle existe déjà
                cursor.execute("SELECT COUNT(*) FROM MODEL WHERE usernameModel = ?", (username,))
                if cursor.fetchone()[0] == 0:
                    cursor.execute("INSERT INTO MODEL (usernameModel, codeModel) VALUES (?, ?)", 
                                  (username, code))
                    models_added += 1
        
        conn.commit()
        logger.info(f"{models_added} modèles importés avec succès")
    except Exception as e:
        logger.error(f"Erreur lors de l'importation des modèles: {e}")

def verify_database(conn):
    """Vérifie que la base de données a été correctement initialisée"""
    try:
        cursor = conn.cursor()
        tables = ["USER", "MODEL", "ACTION", "APPARTENIR", "DECLENCHER"]
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            logger.info(f"Table {table}: {count} enregistrements")
        
        return True
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la vérification de la base de données: {e}")
        return False

def main():
    """Fonction principale d'initialisation"""
    try:
        logger.info("Démarrage de l'initialisation de la base de données")
        
        # Créer le répertoire de la base de données
        db_dir = create_database_directory()
        db_filename = os.environ.get("DB_FILENAME", "models_database.db")
        db_path = db_dir / db_filename
        
        # Initialiser la base de données
        conn = initialize_database(str(db_path))
        
        # Créer un utilisateur administrateur
        admin_email = os.environ.get("ADMIN_EMAIL", "admin@example.com")
        admin_password = os.environ.get("ADMIN_PASSWORD", "adminpassword")
        create_admin_user(conn, admin_email, admin_password)
        
        # Importer des modèles si un fichier existe
        models_file = Path(os.environ.get("MODELS_FILE", "formatted_comptes.txt"))
        if models_file.exists():
            import_models_from_file(conn, str(models_file))
        
        # Vérifier l'état de la base de données
        if verify_database(conn):
            logger.info("Initialisation de la base de données terminée avec succès")
        
        conn.close()
    except Exception as e:
        logger.error(f"Erreur non gérée lors de l'initialisation: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 