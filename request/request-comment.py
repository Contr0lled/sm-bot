import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
import os
import json
from datetime import datetime, timedelta

# Fonction pour charger les utilisateurs et cookies depuis le fichier
def load_user_cookies(filename):
    if not os.path.exists(filename):
        print(f"Erreur : Le fichier {filename} n'existe pas.")
        return []
    
    users = []
    with open(filename, 'r') as file:
        for line in file:
            if ':' in line:
                parts = line.strip().split(':')
                if len(parts) >= 4:  # Format: username:password:cookies:csrf_token
                    username, password, cookie_str, csrf_token = parts[:4]
                    # Convertir la chaîne de cookies en dictionnaire
                    cookies = {}
                    for cookie in cookie_str.split('; '):
                        if '=' in cookie:
                            key, value = cookie.split('=', 1)
                            cookies[key] = value
                    users.append({
                        'username': username,
                        'password': password,
                        'cookies': cookies,
                        'csrf_token': csrf_token
                    })
                else:
                    print(f"Format incorrect dans la ligne : {line}")
    return users

# Fonction pour charger les proxies depuis le fichier
def load_proxies(filename):
    if not os.path.exists(filename):
        print(f"Erreur : Le fichier {filename} n'existe pas.")
        return []
    
    proxies = []
    with open(filename, 'r') as file:
        for line in file:
            parts = line.strip().split(':')
            if len(parts) == 4:  # Format: host:port:username:password
                host, port, user, password = parts
                proxies.append({
                    'http': f'http://{user}:{password}@{host}:{port}',
                    'https': f'http://{user}:{password}@{host}:{port}'
                })
            elif len(parts) == 2:  # Format: host:port (sans authentification)
                host, port = parts
                proxies.append({
                    'http': f'http://{host}:{port}',
                    'https': f'http://{host}:{port}'
                })
            else:
                print(f"Format incorrect dans la ligne : {line}")
    return proxies

# Modifier la fonction log_request_response
def log_request_response(response, user, proxy, comment_data):
    print("\n=== LOGS DE LA REQUÊTE ===")
    print(f"Utilisateur: {user['username']}")
    print(f"Proxy utilisé: {proxy}")
    print(f"Données envoyées: {comment_data}")
    
    if response is not None:
        print("\n=== RÉPONSE BRUTE DU SERVEUR ===")
        print(f"Code de statut: {response.status_code}")
        print("Contenu brut de la réponse:")
        print(response.text)  # Affiche directement le contenu brut
    else:
        print("\nAucune réponse reçue (la requête a échoué)")
    print("="*30 + "\n")

# Fonction pour effectuer une requête HTTP avec retry
def make_request(url, method, headers, data=None, cookies=None, proxy=None):
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=0.1, status_forcelist=[500, 502, 503, 504])
    session.mount('http://', HTTPAdapter(max_retries=retries))
    session.mount('https://', HTTPAdapter(max_retries=retries))

    try:
        # Encoder les données en format URL
        if data is not None:
            encoded_data = '&'.join([f"{key}={requests.utils.quote(str(value))}" for key, value in data.items()])
        else:
            encoded_data = None

        if method == 'GET':
            response = session.get(url, headers=headers, cookies=cookies, proxies=proxy, timeout=15)
        elif method == 'POST':
            response = session.post(url, headers=headers, data=encoded_data, cookies=cookies, proxies=proxy, timeout=15)
        
        response.raise_for_status()
        return response
        
    except requests.exceptions.ProxyError as e:
        print(f"Erreur de proxy pour {proxy}: {e}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Erreur de requête: {e}")
        return None

# Fonction principale
def main():
    # Charger les utilisateurs et cookies
    cookie_file = 'user-cookies'
    print(f"Chargement des utilisateurs depuis le fichier : {cookie_file}")
    users = load_user_cookies(cookie_file)
    if not users:
        print(f"Aucun utilisateur trouvé dans '{cookie_file}'.")
        return

    # Charger les proxies
    proxy_file = 'proxies.txt'
    print(f"Chargement des proxies depuis le fichier : {proxy_file}")
    proxies = load_proxies(proxy_file)
    if not proxies:
        print(f"Aucun proxy trouvé dans '{proxy_file}'.")
        return

    # Mise à jour des headers
    headers = {
        "accept": "text/javascript, text/html, application/xml, text/xml, */*",
        "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "priority": "u=1, i",
        "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Google Chrome\";v=\"134\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest",
        "Referer": "https://www.sexemodel.com/escort/Emma_7592-2266214/",
        "Origin": "https://www.sexemodel.com",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
    }

    # URL de la requête
    comment_url = "https://www.sexemodel.com/comments/add/"

    # Données du commentaire
    comment_data = {
        "data[comment]": "J'aimerais gouter a Madame un jour si dieu le veut&nbsp;",
        "data[section]": "profiles",
        "data[section_id]": "Angel_Paris-2290637"
    }

    # Créer le répertoire pour les réponses
    if not os.path.exists('comm-json'):
        os.makedirs('comm-json')

    # Index pour suivre l'utilisation des proxies
    proxy_index = 0

    # Traiter chaque utilisateur avec un proxy différent
    for user in users:
        proxy = proxies[proxy_index % len(proxies)]
        print(f"Traitement de l'utilisateur: {user['username']} avec le proxy: {proxy}")
        
        # Tentative de requête avec proxy
        response = make_request(comment_url, 'POST', headers, data=comment_data, cookies=user['cookies'], proxy=proxy)
        
        # Ajouter le logging ici
        log_request_response(response, user, proxy, comment_data)
        
        if response is None:
            print(f"Échec du proxy pour {user['username']} - Passage à l'utilisateur suivant")
            proxy_index += 1
            continue

        # Vérifier la réponse
        if response.status_code == 200:
            print(f"\nRÉPONSE BRUTE POUR {user['username']}:")
            print(response.text)  # Affiche la réponse brute avant tout traitement
            
            # Analyser le contenu HTML pour détecter les erreurs
            if "Ne peut pas enregistrer les données" in response.text:
                print(f"ÉCHEC: {user['username']} - Le commentaire n'a pas pu être enregistré")
            elif "Vous ne pouvez écrire qu'un seul commentaire" in response.text:
                print(f"ÉCHEC: {user['username']} - Limite de 1 commentaire/24h atteinte")
            elif "Votre commentaire a été posté" in response.text:
                print(f"SUCCESS: {user['username']} - Commentaire posté avec succès (en attente de modération)")
            else:
                print(f"RÉPONSE INCONNUE: {user['username']} - Contenu de la réponse non reconnu")
            
            # Enregistrer la réponse dans un fichier JSON
            now = datetime.utcnow() + timedelta(hours=1)
            timestamp = now.strftime("%Y%m%d-%H%M%S")
            filename = f"comm-json/{user['username']}-{timestamp}.json"
            with open(filename, 'w') as f:
                json.dump({
                    'username': user['username'],
                    'status_code': response.status_code,
                    'headers': dict(response.headers),
                    'content': response.text,
                    'timestamp': now.isoformat()
                }, f, indent=2)
                
            proxy_index += 1  # Passer au proxy suivant après un succès
        else:
            print(f"FAIL: {user['username']} n'a pas pu poster le commentaire (code: {response.status_code})")
            proxy_index += 1  # Passer au proxy suivant même en cas d'échec

if __name__ == "__main__":
    main()