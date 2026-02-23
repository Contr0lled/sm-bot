import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
import os
import time
import base64
import json
from datetime import datetime
from bs4 import BeautifulSoup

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

# Fonction pour encoder en base64
def base64toBytesArray(data):
    return base64.b64encode(data.encode('utf-8')).decode('utf-8')

def save_debug_info(username, request_data, response_data):
    # Créer le dossier debug-request s'il n'existe pas
    debug_folder = 'debug-request'
    if not os.path.exists(debug_folder):
        os.makedirs(debug_folder)
    
    # Créer un nom de fichier unique
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{debug_folder}/{username}_{timestamp}.json"
    
    # Préparer les données à enregistrer
    debug_data = {
        'timestamp': timestamp,
        'username': username,
        'request': request_data,
        'response': response_data
    }
    
    # Enregistrer dans le fichier
    with open(filename, 'w') as f:
        json.dump(debug_data, f, indent=4)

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
        "content-length": "113",
        "sec-ch-ua-platform": "\"Windows\"",
        "x-requested-with": "XMLHttpRequest",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
        "accept": "text/html, application/xml, text/xml, */*",
        "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Google Chrome\";v=\"134\"",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "sec-ch-ua-mobile": "?0",
        "origin": "https://www.sexemodel.com",
        "sec-fetch-site": "same-origin",
        "sec-fetch-mode": "cors",
        "sec-fetch-dest": "empty",
        "referer": "https://www.sexemodel.com/escort/Kannyjsex-1857264/",
        "accept-encoding": "gzip, deflate, br, zstd",
        "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "priority": "u=1, i"
    }

    # URL de la requête
    subscription_url = "https://www.sexemodel.com/user_followers/add/1857264"

    # Modifier cette partie
    post_data_encoded = "ZGF0YSU1QmluZm9ybV9hYm91dF9uZXdfcGhvdG9zJTVEPTAmZGF0YSU1QmluZm9ybV9hYm91dF9uZXdfY29tbWVudHMlNUQ9MCZkYXRhJTVCaW5mb3JtX2Fib3V0X3Byb2ZpbGVfdXBkYXRlJTVEPTA="

    # Traiter chaque utilisateur avec un proxy différent
    proxy_index = 0
    success_count = 0
    
    for user in users:
        proxy = proxies[proxy_index % len(proxies)]
        print(f"Traitement de l'utilisateur: {user['username']} avec proxy {proxy['http']}")

        # Attendre 1 seconde entre chaque requête
        time.sleep(1)

        # Vérifier le contenu des cookies
        print(f"Cookies pour {user['username']}: {user['cookies']}")

        # Envoyer la requête POST avec les données encodées
        response = make_request(
            subscription_url, 
            'POST', 
            headers, 
            data=post_data_encoded,  # Utiliser les données encodées en dur
            cookies=user['cookies'],  # Le csrf_token est probablement déjà dans les cookies
            proxy=proxy
        )
        
        if response is None:
            # En cas d'erreur, passer au proxy suivant
            proxy_index += 1
            continue

        # Logger la réponse dans tous les cas
        debug_info = {
            'url': subscription_url,
            'headers': headers,
            'cookies': user['cookies'],
            'proxy': proxy,
            'post_data': post_data_encoded,
            'status_code': response.status_code if response else None,
            'response': {
                'text': response.text if response else None,
                'json': response_data if 'response_data' in locals() else None
            }
        }
        
        save_debug_info(user['username'], debug_info, debug_info['response'])

        # Vérifier la réponse
        try:
            response_data = response.json()
            if response_data.get('success') == True:  # Vérifier le champ 'success' dans la réponse JSON
                print(f"SUCCESS: {user['username']} a réussi l'abonnement")
                success_count += 1
                
                # Changer de proxy après chaque succès
                proxy_index += 1
                
                # Si on atteint 50 succès, réinitialiser le compteur et changer de proxy
                if success_count >= 50:
                    print("50 succès atteints, changement de proxy")
                    success_count = 0
                    proxy_index += 1
            else:
                print(f"FAIL: {user['username']} n'a pas pu s'abonner. Réponse du serveur: {response_data}")
                # En cas d'échec, passer au proxy suivant
                proxy_index += 1
        except ValueError:
            print(f"ERREUR: Réponse invalide du serveur pour {user['username']}. Code: {response.status_code}, Contenu: {response.text}")
            proxy_index += 1

        # Après la première requête
        if response and response.status_code == 200:
            # Analyser le formulaire HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            form = soup.find('form', {'class': 'new-form'})
            
            if form:
                # Extraire les champs du formulaire
                form_data = {}
                for input_tag in form.find_all('input'):
                    if input_tag.get('name'):
                        form_data[input_tag['name']] = input_tag.get('value', '')
                
                for select_tag in form.find_all('select'):
                    if select_tag.get('name'):
                        selected_option = select_tag.find('option', selected=True)
                        if selected_option:
                            form_data[select_tag['name']] = selected_option['value']
                        else:
                            print(f"ATTENTION: Aucune option sélectionnée pour {select_tag['name']}")
                
                # Ajouter le csrf_token si nécessaire
                if 'csrf_token' not in form_data:
                    form_data['csrf_token'] = user['csrf_token']
                
                # Envoyer la deuxième requête pour soumettre le formulaire
                form_url = "https://www.sexemodel.com" + form['action']
                form_response = make_request(
                    form_url,
                    'POST',
                    headers,
                    data=form_data,  # Utiliser les données extraites du formulaire
                    cookies=user['cookies'],
                    proxy=proxy
                )
                
                # Vérifier la réponse finale
                if form_response and form_response.status_code == 200:
                    print(f"SUCCESS: {user['username']} a réussi l'abonnement")
                else:
                    print(f"FAIL: Échec de la soumission du formulaire pour {user['username']}")

if __name__ == "__main__":
    main()
