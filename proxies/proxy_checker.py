import threading
import queue
import requests
import os

q = queue.Queue()
valid_proxies = []
lock = threading.Lock()

TEST_URL = "https://www.amazon.com/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

chemin_base = os.path.dirname(__file__)
chemin_proxies = os.path.join(chemin_base, "proxies.txt")

with open(chemin_proxies, "r") as f:
    for p in f.read().splitlines():
        q.put(p)

def check_proxy():
    while not q.empty():
        proxy = q.get()
        try:
            res = requests.get(
                TEST_URL,
                headers=HEADERS,
                proxies={"http": proxy, "https": proxy},
                timeout=5
            )

            if res.status_code == 200 and "Amazon" in res.text:
                with lock:
                    valid_proxies.append(proxy)
                print(f"✅ Amazon OK : {proxy}")

        except:
            pass

threads = []
for _ in range(10):
    t = threading.Thread(target=check_proxy)
    t.start()
    threads.append(t)

for t in threads:
    t.join()

chemin_valid = os.path.join(chemin_base, "valid_proxies.txt")
with open(chemin_valid, "w") as f:
    for p in valid_proxies:
        f.write(p + "\n")

print(f"🔥 {len(valid_proxies)} proxies valides pour Amazon")
