def format_comptes():
    # Ouvrir le fichier source
    with open("comptes.txt", "r", encoding="utf-8") as source_file:
        lines = source_file.readlines()
    
    # Préparer la liste formatée
    formatted_accounts = []
    
    # Parcourir chaque ligne
    for line in lines:
        line = line.strip()
        if line.startswith("Username:"):
            # Extraire le nom d'utilisateur et le mot de passe
            parts = line.split(", ")
            if len(parts) >= 3:
                username = parts[0].replace("Username: ", "")
                password = parts[2].replace("Password: ", "")
                # Ajouter au format désiré
                formatted_accounts.append(f"{username}:{password}")
    
    # Écrire dans le fichier de destination
    with open("formatted_comptes.txt", "w", encoding="utf-8") as dest_file:
        dest_file.write("\n".join(formatted_accounts))
    
    print(f"{len(formatted_accounts)} comptes ont été formatés et enregistrés dans formatted_comptes.txt")

if __name__ == "__main__":
    format_comptes() 