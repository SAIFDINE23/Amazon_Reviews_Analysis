import asyncio
import random
import os
import pandas as pd
from playwright.async_api import async_playwright

# =========================
# CONFIGURATION
# =========================

ASIN = "B0CHFDWF3L"   # 🔥 UN SEUL ASIN (source de vérité)
MAX_PAGES = 5

REVIEWS_URL_TEMPLATE = (
    f"https://www.amazon.com/product-reviews/{ASIN}/"
    "?ie=UTF8&reviewerType=all_reviews&pageNumber={page}"
)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

PROXIES_FILE = (
    "C:/Users/saife/PycharmProjects/pythonProject/.venv/"
    "AmazonProject/proxies/valid_proxies.txt"
)

# =========================
# PROXIES
# =========================

def read_proxies(file_path):
    try:
        with open(file_path, "r") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("⚠️ Fichier proxy introuvable")
        return []

def get_random_proxy(proxies):
    return random.choice(proxies) if proxies else None

# =========================
# SCRAPER
# =========================

async def scrape_reviews(max_pages, proxies):
    reviews = []

    async with async_playwright() as p:
        proxy = get_random_proxy(proxies)

        browser_options = {
            "headless": True,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--ignore-certificate-errors"
            ]
        }

        if proxy:
            browser_options["proxy"] = {"server": proxy}
            print(f"🌐 Proxy utilisé : {proxy}")

        browser = await p.chromium.launch(**browser_options)

        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1280, "height": 800},
            locale="en-US"
        )

        page = await context.new_page()

        for current_page in range(1, max_pages + 1):
            url = REVIEWS_URL_TEMPLATE.format(page=current_page)
            print(f"📄 Page {current_page} → {url}")

            try:
                await page.goto(url, timeout=60000)

                # 🔥 attendre les reviews explicitement
                await page.wait_for_selector(
                    "span[data-hook='review-body']",
                    timeout=60000
                )

                # Scroll humain
                await page.mouse.wheel(0, 4000)
                await asyncio.sleep(random.uniform(3, 6))

                review_elements = await page.query_selector_all(
                    "span[data-hook='review-body']"
                )

                if not review_elements:
                    print("⚠️ Aucune review détectée")
                    continue

                for element in review_elements:
                    text = await element.inner_text()
                    text = text.replace("\n", " ").strip()
                    if text:
                        reviews.append(text)

                print(f"✅ {len(review_elements)} reviews récupérées")

            except Exception as e:
                print(f"❌ Erreur page {current_page} : {e}")

            # Délai anti-ban
            await asyncio.sleep(random.uniform(5, 9))

        await browser.close()

    return reviews

# =========================
# MAIN
# =========================

async def main():
    proxies = read_proxies(PROXIES_FILE)

    if not proxies:
        print("⚠️ Aucun proxy chargé (ça peut marcher, mais risque captcha)")

    reviews = await scrape_reviews(MAX_PAGES, proxies)

    if not reviews:
        print("❌ Aucune review récupérée")
        return

    print(f"📊 Total reviews : {len(reviews)}")

    # Sauvegarde CSV
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_dir, "..", "data", "raw_reviews.csv")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df = pd.DataFrame({"review_text": reviews})
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"✅ Reviews sauvegardées dans : {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
