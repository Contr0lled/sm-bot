import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
import os
import time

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
                if len(parts) >= 4:  # Format: user:password:cookies:csrf_token
                    user, password, cookie_str, csrf_token = parts[:4]
                    cookies = {k: v for k, v in [c.split('=') for c in cookie_str.split('; ')]}
                    users.append({
                        'username': user,
                        'password': password,
                        'cookies': cookies,
                        'csrf_token': csrf_token
                    })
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
            if len(parts) == 4:  # Format: ip:port:user:pass
                ip, port, user, password = parts
                proxies.append({
                    'http': f'http://{user}:{password}@{ip}:{port}',
                    'https': f'http://{user}:{password}@{ip}:{port}'
                })
            elif len(parts) == 2:  # Format: ip:port (sans authentification)
                ip, port = parts
                proxies.append({
                    'http': f'http://{ip}:{port}',
                    'https': f'http://{ip}:{port}'
                })
    return proxies

# Fonction pour effectuer une requête HTTP avec retry
def make_request(url, method, headers, data=None, cookies=None, proxy=None):
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=0.1, status_forcelist=[500, 502, 503, 504])
    session.mount('http://', HTTPAdapter(max_retries=retries))
    session.mount('https://', HTTPAdapter(max_retries=retries))

    try:
        if method == 'GET':
            response = session.get(url, headers=headers, cookies=cookies, proxies=proxy, timeout=15)
        elif method == 'POST':
            response = session.post(url, headers=headers, data=data, cookies=cookies, proxies=proxy, timeout=15)
        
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
    proxy_file = './proxies.txt'
    print(f"Chargement des proxies depuis le fichier : {proxy_file}")
    proxies = load_proxies(proxy_file)
    if not proxies:
        print(f"Aucun proxy trouvé dans '{proxy_file}'.")
        return

    # Headers personnalisés
    headers = {
        "accept": "text/html, application/xml, text/xml, */*",
        "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "sec-ch-ua": "\"Not(A:Brand\";v=\"99\", \"Google Chrome\";v=\"133\", \"Chromium\";v=\"133\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest"
    }

    # URL de la requête
    profile_url = "https://www.sexemodel.com/profiles/rank/2197287/"

    # Traiter chaque utilisateur avec un proxy différent
    proxy_index = 0
    success_count = 0
    
    for user in users:
        proxy = proxies[proxy_index % len(proxies)]
        print(f"Traitement de l'utilisateur: {user['username']} avec proxy {proxy['http']}")

        # Attendre 1 seconde entre chaque requête
        time.sleep(1)

        # Effectuer la requête GET pour le profil
        response = make_request(profile_url, 'GET', headers, cookies=user['cookies'], proxy=proxy)
        
        if response is None:
            # En cas d'erreur, passer au proxy suivant
            proxy_index += 1
            continue

        # Vérifier la réponse
        if response.status_code == 200:
            print(f"SUCCESS: {user['username']} a accédé au profil")
            success_count += 1
            
            # Changer de proxy après chaque succès
            proxy_index += 1
            
            # Si on atteint 50 succès, réinitialiser le compteur et changer de proxy
            if success_count >= 50:
                print("50 succès atteints, changement de proxy")
                success_count = 0
                proxy_index += 1
        else:
            print(f"FAIL: {user['username']} n'a pas pu accéder au profil (code: {response.status_code})")
            # En cas d'échec, passer au proxy suivant
            proxy_index += 1

if __name__ == "__main__":
    main() 