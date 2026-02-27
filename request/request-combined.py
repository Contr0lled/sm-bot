import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import time
import os
import random
import base64
import json
from datetime import datetime

# URL de rotation d'IP proxy 4G
ROTATION_URL = "https://panel.rawproxy.io/api/v1/rotate-by-token/d9b9cedb-11e8-46e7-96ab-e773fd0d8f42"

def rotate_proxy_ip():
    """Appelle l'URL de rotation pour obtenir une nouvelle IP 4G"""
    try:
        response = requests.get(ROTATION_URL, timeout=10)
        data = response.json()
        if data.get("message", {}).get("result") == "success":
            print("[ROTATION] Nouvelle IP obtenue avec succès")
            time.sleep(5)  # Attendre que la nouvelle IP soit active
            return True
        else:
            msg = data.get("message", {}).get("message", "inconnu")
            print(f"[ROTATION] Avertissement: {msg}")
            return False
    except Exception as e:
        print(f"[ROTATION] Erreur: {e}")
        return False

# Fonction pour lire les comptes depuis un fichier
def load_accounts(filename):
    with open(filename, 'r') as file:
        accounts = []
        for line in file:
            if ':' in line:
                parts = line.strip().split(':')
                if len(parts) >= 2:  # On prend seulement les deux premières parties
                    accounts.append((parts[0], parts[1]))
    return accounts

# Fonction pour lire les proxies depuis un fichier
def load_proxies(filename):
    with open(filename, 'r') as file:
        proxies = [line.strip() for line in file if line.strip()]
    return proxies

# Fonction pour formater un proxy authentifié
def format_proxy(proxy):
    parts = proxy.split(':')
    if len(parts) == 4:  # Format: ip:port:username:password
        ip, port, username, password = parts
        return f"http://{username}:{password}@{ip}:{port}"
    elif len(parts) == 2:  # Format: ip:port
        ip, port = parts
        return f"http://{ip}:{port}"
    else:
        raise ValueError(f"Format de proxy invalide : {proxy}")

# Fonction pour effectuer une requête HTTP avec retry en cas de ban
def make_request(url, method, headers, data=None, proxy=None, cookies=None):
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=0.1, status_forcelist=[500, 502, 503, 504])
    session.mount('http://', HTTPAdapter(max_retries=retries))
    session.mount('https://', HTTPAdapter(max_retries=retries))

    try:
        proxies = {"http": proxy, "https": proxy} if proxy else None
        if method == 'GET':
            response = session.get(url, headers=headers, proxies=proxies, timeout=15, cookies=cookies)
        elif method == 'POST':
            response = session.post(url, headers=headers, data=data, proxies=proxies, timeout=15, cookies=cookies)
        
        # Retourner à la fois la réponse et les cookies
        return response, response.cookies
        
    except requests.exceptions.RequestException as e:
        print(f"Erreur de requête avec le proxy {proxy}: {e}")
        return None, None

# Fonction pour extraire le token CSRF
def extract_csrf_token(html_content):
    """
    Extrait le token CSRF du contenu HTML
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrf_token'})  # ou le nom du champ CSRF
    if csrf_token:
        return csrf_token.get('value')
    return None

# Fonction pour encoder en base64
def base64toBytesArray(data):
    return base64.b64encode(data.encode('utf-8')).decode('utf-8')

# Fonction pour sauvegarder les informations de débogage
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

# Fonction pour envoyer une requête top 50
def send_top50_request(username, password, cookies, csrf_token, proxy):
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

    # URL de la requête top 50
    profile_url = "https://m.sexemodel.com/profiles/rank/2290637/"

    # Effectuer la requête GET pour le profil
    response, _ = make_request(profile_url, 'GET', headers, cookies=cookies, proxy=proxy)
    
    if response is None:
        print(f"TOP50 FAIL: {username} - Échec de la requête top 50")
        return False
    
    # Vérifier la réponse
    if response.status_code == 200:
        print(f"TOP50 SUCCESS: {username} a accédé au profil")
        return True
    else:
        print(f"TOP50 FAIL: {username} n'a pas pu accéder au profil (code: {response.status_code})")
        return False

# Fonction pour envoyer une requête d'abonnement
def send_subscription_request(username, password, cookies, csrf_token, proxy):
    # Headers personnalisés pour la requête d'abonnement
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
        "referer": "https://www.sexemodel.com/escort/Angel_Paris-2290637/",
        "accept-encoding": "gzip, deflate, br, zstd",
        "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "priority": "u=1, i"
    }

    # URL de la requête d'abonnement
    subscription_url = "https://www.sexemodel.com/user_followers/add/2290637"

    # Données encodées en base64 pour la requête
    post_data_encoded = "ZGF0YSU1QmluZm9ybV9hYm91dF9uZXdfcGhvdG9zJTVEPTAmZGF0YSU1QmluZm9ybV9hYm91dF9uZXdfY29tbWVudHMlNUQ9MCZkYXRhJTVCaW5mb3JtX2Fib3V0X3Byb2ZpbGVfdXBkYXRlJTVEPTA="

    # Effectuer la requête POST pour l'abonnement
    response, _ = make_request(subscription_url, 'POST', headers, data=post_data_encoded, cookies=cookies, proxy=proxy)
    
    if response is None:
        print(f"SUBSCRIPTION FAIL: {username} - Échec de la requête d'abonnement")
        return False
    
    # Logger la réponse dans tous les cas
    debug_info = {
        'url': subscription_url,
        'headers': headers,
        'cookies': cookies,
        'proxy': proxy,
        'post_data': post_data_encoded,
        'status_code': response.status_code if response else None,
        'response': {
            'text': response.text if response else None,
            'json': None  # Sera rempli plus tard si possible
        }
    }
    
    # Vérifier la réponse
    try:
        response_data = response.json()
        debug_info['response']['json'] = response_data
        
        if response_data.get('success') == True:
            print(f"SUBSCRIPTION SUCCESS: {username} a réussi l'abonnement")
            save_debug_info(username, debug_info, debug_info['response'])
            return True
        else:
            print(f"SUBSCRIPTION FAIL: {username} n'a pas pu s'abonner. Réponse du serveur: {response_data}")
            save_debug_info(username, debug_info, debug_info['response'])
            return False
    except ValueError:
        print(f"SUBSCRIPTION ERROR: Réponse invalide du serveur pour {username}. Code: {response.status_code}, Contenu: {response.text}")
        save_debug_info(username, debug_info, debug_info['response'])
        
        # Vérifier si c'est une réponse HTML (formulaire)
        if response.status_code == 200:
            # Analyser le formulaire HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            form = soup.find('form', {'class': 'new-form'})
            
            if form:
                print(f"SUBSCRIPTION: Formulaire détecté pour {username}, tentative de soumission...")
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
                    form_data['csrf_token'] = csrf_token
                
                # Envoyer la deuxième requête pour soumettre le formulaire
                form_url = "https://www.sexemodel.com" + form['action']
                form_response, _ = make_request(
                    form_url,
                    'POST',
                    headers,
                    data=form_data,
                    cookies=cookies,
                    proxy=proxy
                )
                
                # Vérifier la réponse finale
                if form_response and form_response.status_code == 200:
                    print(f"SUBSCRIPTION SUCCESS (via formulaire): {username} a réussi l'abonnement")
                    return True
                else:
                    print(f"SUBSCRIPTION FAIL (via formulaire): Échec de la soumission du formulaire pour {username}")
                    return False
        
        return False

# Fonction principale
def main():
    # Charger les comptes depuis un fichier
    accounts = load_accounts('comptes.txt')
    if not accounts:
        print("Aucun compte trouvé dans 'comptes.txt'.")
        return

    # Charger les proxies depuis un fichier
    proxies = load_proxies('proxies.txt')
    if not proxies:
        print("Aucun proxy trouvé dans 'proxies.txt'.")
        return

    # Headers personnalisés
    headers = {
        "accept": "text/html,application/xml,text/xml,*/*",
        "accept-language": "fr,fr-FR;q=0.9,en-US;q=0.8,en;q=0.7",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "sec-ch-ua": "\"Not(A:Brand\";v=\"99\", \"Google Chrome\";v=\"133\", \"Chromium\";v=\"133\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest",
        "referer": "https://www.sexemodel.com/"
    }

    # URL de connexion
    login_url = "https://www.sexemodel.com/users/login/"

    # Créer ou vider le fichier user-cookies
    with open('user-cookies', 'w') as f:
        pass

    # Créer le dossier debug-request s'il n'existe pas
    debug_folder = 'debug-request'
    if not os.path.exists(debug_folder):
        os.makedirs(debug_folder)

    # Traiter chaque compte
    i = 0
    skip_next_delay = False  # Nouvelle variable pour contrôler le délai suivant
    
    while i < len(accounts):
        username, password = accounts[i]
        
        # Ajouter un délai entre 3 et 8 minutes entre chaque compte (sauf pour le premier)
        if i > 0 and not skip_next_delay:
            delay_seconds = random.randint(180, 480)  # 3-8 minutes en secondes
            print(f"Attente de {delay_seconds} secondes ({delay_seconds/60:.1f} minutes) avant de traiter le compte suivant...")
            time.sleep(delay_seconds)
        
        # Réinitialiser le flag pour le prochain compte
        skip_next_delay = False

        # Rotation d'IP proxy 4G avant chaque compte
        print(f"[ROTATION] Rotation de l'IP proxy avant le compte {i+1}...")
        rotate_proxy_ip()
            
        proxy_index = 0
        cookies = None  # Initialiser les cookies
        
        while True:
            if proxy_index >= len(proxies):
                print(f"Plus de proxies disponibles pour {username}:{password}.")
                break

            proxy = proxies[proxy_index]
            proxy_index += 1

            try:
                formatted_proxy = format_proxy(proxy)
            except ValueError as e:
                print(f"Erreur de format de proxy : {e}")
                continue

            # Effectuer la requête GET initiale
            response, cookies = make_request(login_url, 'GET', headers, proxy=formatted_proxy, cookies=cookies)
            if response is None:
                continue

            # Effectuer la requête POST de connexion
            data = {
                "data[user]": username,
                "data[passwd]": password,
                "data[autologin]": "on"
            }
            response, cookies = make_request(login_url, 'POST', headers, data=data, proxy=formatted_proxy, cookies=cookies)
            if response is None:
                continue

            # Vérifier la réponse
            if response.status_code == 200:
                if "Nom d'utilisateur ou mot de passe invalide!" in response.text:
                    print(f"FAIL: {username}:{password}")
                    break
                elif "https://www.sexemodel.com/profiles/dash/" in response.url or "https://www.sexemodel.com/member_dashes/index/" in response.url or True:
                    # Déterminer le type de compte
                    if "https://www.sexemodel.com/profiles/dash/" in response.url:
                        account_type = "PREMIUM"
                    elif "https://www.sexemodel.com/member_dashes/index/" in response.url:
                        account_type = "NON PREMIUM"
                    else:
                        account_type = "REDIRECTION INCONNUE"
                    
                    print(f"SUCCESS ({account_type}): {username}:{password}")
                    
                    # Vérifier et extraire le token CSRF après une connexion réussie
                    csrf_token = extract_csrf_token(response.text)
                    if csrf_token:
                        print(f"[DEBUG] Token CSRF trouvé pour {username}: {csrf_token}")
                    else:
                        print(f"[WARNING] Aucun token CSRF trouvé pour {username}")
                    
                    # Vérifier si les cookies ne sont pas vides
                    if cookies and cookies.get_dict():
                        print(f"[DEBUG] Cookies HTTP pour {username}: {cookies.get_dict()}")
                        # Sauvegarder les cookies et le token CSRF
                        cookie_str = '; '.join([f"{k}={v}" for k, v in cookies.get_dict().items()])
                        with open('user-cookies', 'a') as f:
                            f.write(f"{username}:{password}:{cookie_str}:{csrf_token}\n")
                        
                        # Envoyer immédiatement une requête top 50
                        print(f"Envoi d'une requête top 50 pour {username}...")
                        time.sleep(1)  # Attendre 1 seconde avant d'envoyer la requête top 50
                        top50_success = send_top50_request(username, password, cookies.get_dict(), csrf_token, formatted_proxy)
                        
                        # Ajouter un délai aléatoire entre 30 et 100 secondes entre top 50 et abonnement
                        sub_delay = random.randint(30, 100)
                        print(f"Attente de {sub_delay} secondes avant d'envoyer la requête d'abonnement...")
                        time.sleep(sub_delay)
                        
                        # Envoyer une requête d'abonnement
                        print(f"Envoi d'une requête d'abonnement pour {username}...")
                        subscription_success = send_subscription_request(username, password, cookies.get_dict(), csrf_token, formatted_proxy)
                        
                        print(f"Résumé pour {username}: TOP50={'SUCCESS' if top50_success else 'FAIL'}, SUBSCRIPTION={'SUCCESS' if subscription_success else 'FAIL'}")
                    else:
                        print(f"SUCCESS ({account_type}) MAIS SANS COOKIES: {username}:{password} - Non enregistré")
                        # Passer immédiatement à l'utilisateur suivant sans attendre le délai
                        print("Passage immédiat à l'utilisateur suivant...")
                        skip_next_delay = True  # Indiquer qu'il faut sauter le délai pour le prochain compte
                    break
            elif "Vous n'avez pas rempli le code de sécurité" in response.text:
                print(f"BAN: {username}:{password} - Changement de proxy")
                continue  # Nouvelle tentative avec un autre proxy
            else:
                print(f"BAN: {username}:{password} - Changement de proxy")
                continue  # Nouvelle tentative avec un autre proxy

        # Passer à l'utilisateur suivant
        i += 1

if __name__ == "__main__":
    main()
