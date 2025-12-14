import asyncio
from playwright.async_api import async_playwright
import pandas as pd
import os
import random

# URL du produit et template pour les pages de reviews
PRODUCT_URL = "https://www.amazon.com/dp/B0CN1QSH8Q"
REVIEWS_URL_TEMPLATE = (
    "https://www.amazon.com/iJoy-Rechargeable-Wireless-Headphones-Bluetooth/product-reviews/B01HNMTCE2/ref=cm_cr_dp_d_show_all_btm?ie=UTF8&reviewerType=all_reviews&pageNumber={page}"
)

# Liste d'User Agents
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]


# Fonction pour lire les proxies depuis le fichier
def read_proxies(file_path):
    try:
        with open(file_path, 'r') as file:
            proxies = [line.strip() for line in file.readlines() if line.strip()]
        return proxies
    except FileNotFoundError:
        print(f"❌ Erreur : Le fichier proxy {file_path} n'existe pas.")
        return []

# Fonction pour récupérer un proxy aléatoire
def get_random_proxy(proxies):
    if proxies:
        return random.choice(proxies)
    return None  # Aucun proxy disponible

async def scrape_reviews(product_url, max_pages, proxies):
    reviews = []

    async with async_playwright() as p:
        proxy_server = get_random_proxy(proxies)
        browser_options = {"headless": True, "args": ["--ignore-certificate-errors"]}

        if proxy_server:
            browser_options["proxy"] = {"server": proxy_server}
            print(f"🌐 Utilisation du proxy : {proxy_server}")

        browser = await p.chromium.launch(**browser_options)
        context = await browser.new_context(user_agent=random.choice(USER_AGENTS))
        page = await context.new_page()

        for current_page in range(1, max_pages + 1):
            review_url = REVIEWS_URL_TEMPLATE.format(page=current_page)
            print(f"📄 Scraping page {current_page}: {review_url}")

            try:
                await page.goto(review_url, timeout=60000)
                await page.wait_for_load_state('networkidle', timeout=60000)
                print(await page.content())

                # Simuler un comportement humain
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(random.uniform(5, 9))  # délai aléatoire

                # Vérifier si on peut récupérer le contenu de la page
                try:
                    review_elements = await page.query_selector_all("span[data-hook='review-body'] span")
                except Exception as e:
                    print(f"⚠️ Problème avec la récupération des reviews sur la page {current_page}: {e}")
                    continue

                if not review_elements:
                    print(f"⚠️ Aucune review trouvée sur la page {current_page}")
                    continue

                for element in review_elements:
                    review_text = await element.inner_text()
                    reviews.append(review_text.strip())

                print(f"✅ Page {current_page} scrapée avec succès.")

            except Exception as e:
                print(f"❌ Échec du scraping de la page {current_page}: {e}")

        await browser.close()

    return reviews

async def main():
    proxies_file_path = "C:/Users/saife/PycharmProjects/pythonProject/.venv/AmazonProject/proxies/valid_proxies.txt"
    proxies = read_proxies(proxies_file_path)

    if not proxies:
        print("⚠️ Aucun proxy valide trouvé. Le scraping risque d'échouer.")

    max_pages = 5
    reviews = await scrape_reviews(PRODUCT_URL, max_pages, proxies)

    if reviews:
        print(f"📊 Total des reviews scrapées: {len(reviews)}")

        # Sauvegarder les reviews dans un fichier CSV
        chemin_base = os.path.dirname(os.path.abspath(__file__))
        chemin_reviews = os.path.join(chemin_base, "..", "data", "raw_reviews.csv")

        df = pd.DataFrame({'review_text': reviews})
        df.to_csv(chemin_reviews, index=False, encoding='utf-8-sig')

        print(f"✅ Reviews sauvegardées dans : {chemin_reviews}")
    else:
        print("❌ Échec du scraping des reviews.")

if __name__ == '__main__':
    asyncio.run(main())
