import threading
import queue
import requests
import os

q = queue.Queue()
valid_proxies = []

# Charger les proxies à partir du fichier
chemin_base = os.path.dirname(__file__)
chemin_proxies = os.path.join(chemin_base, "proxies.txt")

with open(chemin_proxies, "r") as f:
    proxies = f.read().splitlines()
    for p in proxies:
        q.put(p)

def check_proxies():
    global q
    while not q.empty():
        proxy = q.get()
        try:
            res = requests.get("http://ipinfo.io/json",
                               proxies={"http": proxy, "https": proxy},
                               timeout=3)  # Délai d'expiration réduit à 3 secondes
            if res.status_code == 200:
                print(f"Valid proxy: {proxy}")
                valid_proxies.append(proxy)
        except:
            continue

# Lancer des threads pour vérifier les proxies
threads = []
for _ in range(20):  # Augmenter le nombre de threads à 20 pour une meilleure parallélisation
    t = threading.Thread(target=check_proxies)
    t.start()
    threads.append(t)

# Attendre que tous les threads se terminent
for t in threads:
    t.join()

# Écrire les proxies valides dans le fichier
chemin_valid_proxies = os.path.join(chemin_base, "valid_proxies.txt")
with open(chemin_valid_proxies, "w") as f:
    for proxy in valid_proxies:
        f.write(proxy + "\n")

print("Valid proxies saved to valid_proxies.txt")
