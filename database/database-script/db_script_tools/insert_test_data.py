import sqlite3
import os
from pathlib import Path
from dotenv import load_dotenv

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

# Connexion à la base de données
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Insertion de données de test dans la table USER
users = [
    ('user1@example.com', 'password123'),
    ('user2@example.com', 'securepass456'),
    ('admin@example.com', 'adminpass789')  # Cet utilisateur existe peut-être déjà
]

# Insérer les utilisateurs qui n'existent pas déjà
for email, password in users:
    cursor.execute("SELECT COUNT(*) FROM USER WHERE email = ?", (email,))
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO USER (email, password) VALUES (?, ?)", (email, password))
        print(f"Utilisateur {email} ajouté")
    else:
        print(f"Utilisateur {email} existe déjà, ignoré")

# Insertion de données de test dans la table MODEL
models = [
    ('Angel', 'ANG001'),
    ('Sophia', 'SOP002'),
    ('Victoria', 'VIC003')
]

# Insérer les modèles qui n'existent pas déjà
for username, code in models:
    cursor.execute("SELECT COUNT(*) FROM MODEL WHERE usernameModel = ?", (username,))
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO MODEL (usernameModel, codeModel) VALUES (?, ?)", (username, code))
        print(f"Modèle {username} ajouté")
    else:
        print(f"Modèle {username} existe déjà, ignoré")

# Obtenir les IDs des modèles et utilisateurs pour les relations
cursor.execute("SELECT id, usernameModel FROM MODEL")
model_ids = {username: id for id, username in cursor.fetchall()}

cursor.execute("SELECT id, email FROM USER")
user_ids = {email: id for id, email in cursor.fetchall()}

# Insertion de données de test dans la table ACTION si elle est vide
cursor.execute("SELECT COUNT(*) FROM ACTION")
if cursor.fetchone()[0] == 0:
    actions = [
        (1, 0, 1, 0),  # top50, sub, commentaire, gotEm
        (0, 1, 1, 0),
        (1, 1, 1, 1)
    ]
    cursor.executemany('INSERT INTO ACTION (top50, sub, commentaire, gotEm) VALUES (?, ?, ?, ?)', actions)
    print("Actions ajoutées")
else:
    print("Des actions existent déjà, ignorées")

# Obtenir les IDs des actions pour les relations
cursor.execute("SELECT id FROM ACTION")
action_ids = [row[0] for row in cursor.fetchall()]

# Création de relations APPARTENIR
# Vérifier si les relations existent déjà
appartenir_relations = [
    (model_ids.get('Angel'), user_ids.get('user1@example.com')),
    (model_ids.get('Sophia'), user_ids.get('user1@example.com')),
    (model_ids.get('Victoria'), user_ids.get('user2@example.com'))
]

for model_id, user_id in appartenir_relations:
    if model_id and user_id:  # S'assurer que les IDs existent
        cursor.execute("SELECT COUNT(*) FROM APPARTENIR WHERE model_id = ? AND user_id = ?", 
                      (model_id, user_id))
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO APPARTENIR (model_id, user_id) VALUES (?, ?)", 
                          (model_id, user_id))
            print(f"Relation APPARTENIR ajoutée: modèle {model_id} - utilisateur {user_id}")
        else:
            print(f"Relation APPARTENIR existe déjà: modèle {model_id} - utilisateur {user_id}")

# Création de relations DÉCLENCHER
# Vérifier si les relations existent déjà
if len(action_ids) >= 3 and len(model_ids) >= 3:
    declencher_relations = [
        (action_ids[0], model_ids.get('Angel')),
        (action_ids[1], model_ids.get('Sophia')),
        (action_ids[2], model_ids.get('Victoria'))
    ]

    for action_id, model_id in declencher_relations:
        if model_id:  # S'assurer que l'ID du modèle existe
            cursor.execute("SELECT COUNT(*) FROM DECLENCHER WHERE action_id = ? AND model_id = ?", 
                          (action_id, model_id))
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO DECLENCHER (action_id, model_id) VALUES (?, ?)", 
                              (action_id, model_id))
                print(f"Relation DECLENCHER ajoutée: action {action_id} - modèle {model_id}")
            else:
                print(f"Relation DECLENCHER existe déjà: action {action_id} - modèle {model_id}")

# Validation des changements et fermeture de la connexion
conn.commit()
conn.close()

print("Opération terminée avec succès!") 