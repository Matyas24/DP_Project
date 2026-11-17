import hashlib
import random
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup


RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
BASE_URL_CARTIER = "https://www.chrono24.com/cartier/index-1.htm"

def get_max_page(html):
    soup = BeautifulSoup(html, "html.parser")
    lis = soup.select("li.d-flex.align-items-center.flex-shrink-0")
    list_li = []
    for li in lis:
        if li.get_text(strip=True).isdigit():
            list_li.append(int(li.get_text(strip=True)))
    if not list_li:
        return 1
    return max(list_li)

def build_urls(brand, max_page, max_pages_desired):
    urls = []
    for i in range(1, min(max_page + 1, max_pages_desired + 1)):
        urls.append(f"https://www.chrono24.com/{brand}/index-{i}.htm")
    return urls

def url_to_path(url):
    name = hashlib.md5(url.encode()).hexdigest()  # e.g. 'a3f9...'
    return RAW_DIR / f"{name}.html"

def is_blocked(page):
    title = page.title().lower()
    signs = ["just a moment", "attention required"]
    for sign in signs:
        if sign in title:
            return True
    return False

def fetch(page, url):
    """Return HTML from cache if available, otherwise download and cache it."""
    path = url_to_path(url)
    if path.exists():                           #Cache hit: no browser, no sleep
        return path.read_text(encoding="utf-8")
    page.goto(url, timeout=30000)
    if is_blocked(page):
        input("Cloudflare check: solve it in the window, then press Enter...")
    page.wait_for_selector("div.listing-item-container", timeout=15000)
    html = page.content()
    path.write_text(html, encoding="utf-8")     #Save, then pause before the next request

    time.sleep(random.uniform(4, 8))
    return html

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    # Page 1 first: we need its HTML to find the max page number
    first_was_cached = url_to_path(BASE_URL_CARTIER).exists()
    try:
        first_html = fetch(page, BASE_URL_CARTIER)
    except Exception as e:
        print(f"Stopped at first page: {e}")
        browser.close()
        raise SystemExit(1)

    max_page = get_max_page(first_html)
    urls = build_urls("cartier", max_page, 10)
    print(f"Max page found: {max_page}, scraping {len(urls)} pages")

    n_from_network = 0 if first_was_cached else 1
    threshold = random.randint(8, 12)

    for i, url in enumerate(urls, start=1):
        was_cached = url_to_path(url).exists()

        try:
            fetch(page, url)
        except Exception as e:
            print(f"Stopped at {url}: {e}")
            break

        print(f"{i}/{len(urls)} {'cache' if was_cached else 'downloaded'}")

        if not was_cached:
            n_from_network += 1
            if n_from_network >= threshold:
                time.sleep(random.uniform(19, 42))
                threshold = random.randint(8, 12)
                n_from_network = 0

    browser.close()
