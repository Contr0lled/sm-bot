import sqlite3
import os
from pathlib import Path
from dotenv import load_dotenv

def query_database():
    # Charger les variables d'environnement depuis .env
    env_file = Path(".env")
    if env_file.exists():
        load_dotenv(dotenv_path=env_file)
        print("Variables d'environnement chargées depuis .env")

    # Récupérer le chemin de la base de données depuis les variables d'environnement
    db_directory = os.environ.get("DB_DIRECTORY", "../data")
    db_filename = os.environ.get("DB_FILENAME", "models_database.db")
    db_path = Path(db_directory) / db_filename

    print(f"Connexion à la base de données: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=== UTILISATEURS ===")
    cursor.execute("SELECT * FROM USER")
    for row in cursor.fetchall():
        print(row)
    
    print("\n=== MODÈLES ===")
    cursor.execute("SELECT * FROM MODEL")
    for row in cursor.fetchall():
        print(row)
    
    print("\n=== ACTIONS ===")
    cursor.execute("SELECT * FROM ACTION")
    for row in cursor.fetchall():
        print(row)
    
    print("\n=== MODÈLES PAR UTILISATEUR ===")
    cursor.execute("""
        SELECT u.email, m.usernameModel 
        FROM USER u
        JOIN APPARTENIR a ON u.id = a.user_id
        JOIN MODEL m ON m.id = a.model_id
    """)
    for row in cursor.fetchall():
        print(row)
    
    print("\n=== ACTIONS PAR MODÈLE ===")
    cursor.execute("""
        SELECT m.usernameModel, a.top50, a.sub, a.commentaire, a.gotEm
        FROM MODEL m
        JOIN DECLENCHER d ON m.id = d.model_id
        JOIN ACTION a ON a.id = d.action_id
    """)
    for row in cursor.fetchall():
        print(row)
    
    conn.close()

if __name__ == "__main__":
    query_database() 