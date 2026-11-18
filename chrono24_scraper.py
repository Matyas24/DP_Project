import hashlib
import random
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from playwright_stealth.stealth import Stealth

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
BASE_URL_CARTIER = "https://www.chrono24.com/cartier/index-1.htm"

# PASTE YOUR COPIED CF_CLEARANCE COOKIE VALUE HERE:
CF_CLEARANCE_VALUE = "CoqxwZD7pFljzdLk_TeJenSqk7-SxuD0RwE_ET4NjFdL0xx6h8lBc6CeDrSwNoO8F4SKSkd9hqUqGYBB8C2G3BQ-2aPRuEcGYCd832flgVArzQo5iict0gt1qikSlTl6xHPgsc-SieNHWYh2hK4LRQSRVomESzThDI8ep7T0BzNzX_y79aIpjrpJSEtSM_nuamotdjSKjGV5k_zt27YjhjaBmADUKsfSVOVX0oPgOaSAjTQn1cY_1LusBt4ANFsscKy7LVsM2SPgh97zl9EuOiqKDihZtT6-eJardlLwIs7uNODUm-qYqyvGWtWTZF_rs6rPkP3gERq_6NABOp0lADvof1T6bIyB2NbgITB93e1rjdK5ue5nX6pM9SKHQ-6LNsKoS7suRGCT664YG9esOTH-YBURaFYCO7uTDJTfjPK8hSvhbNEOBS9zGXyWqFxuGEa55R-sOAOWCRyjsCOR7vM-OF0sT9F5_9zRC7btzg8saP_wiJ1QnldxpCfip-nTp2TO_dwqzuMCOEi-7sfzhe0D"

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
    name = hashlib.md5(url.encode()).hexdigest()
    return RAW_DIR / f"{name}.html"

def fetch(context, url, max_retries=3):
    path = url_to_path(url)
    if path.exists():
        return path.read_text(encoding="utf-8")

    stealth_obj = Stealth()

    for attempt in range(1, max_retries + 1):
        page = context.new_page()
        stealth_obj.apply_stealth_sync(page)

        try:
            page.goto(url, timeout=30000)
            page.wait_for_selector("div.listing-item-container", timeout=15000)
            html = page.content()
            path.write_text(html, encoding="utf-8")

            time.sleep(random.uniform(4, 8))
            return html

        except Exception as e:
            print(f"⚠️ Attempt {attempt}/{max_retries} failed for {url}: {e}")
            if attempt == max_retries:
                raise e
            time.sleep(random.uniform(3, 6))
        finally:
            page.close()

with sync_playwright() as p:
    session_id = random.randint(10000, 99999)

    proxy_config = {
        "server": "http://gw.dataimpulse.com:10000",
        "username": f"d97edbc218ddbb28d558__sid.session_{session_id}",
        "password": "e81a4adb44d72f23"
    }

    user_data_dir = Path(f"./temp_profile_{session_id}")

    context = p.chromium.launch_persistent_context(
        user_data_dir=user_data_dir,
        headless=False,
        channel="chrome",
        proxy=proxy_config,
        args=["--disable-blink-features=AutomationControlled"]
    )

    # Seed the pre-solved Cloudflare clearance cookie directly into the browser context
    if CF_CLEARANCE_VALUE != "CoqxwZD7pFljzdLk_TeJenSqk7-SxuD0RwE_ET4NjFdL0xx6h8lBc6CeDrSwNoO8F4SKSkd9hqUqGYBB8C2G3BQ-2aPRuEcGYCd832flgVArzQo5iict0gt1qikSlTl6xHPgsc-SieNHWYh2hK4LRQSRVomESzThDI8ep7T0BzNzX_y79aIpjrpJSEtSM_nuamotdjSKjGV5k_zt27YjhjaBmADUKsfSVOVX0oPgOaSAjTQn1cY_1LusBt4ANFsscKy7LVsM2SPgh97zl9EuOiqKDihZtT6-eJardlLwIs7uNODUm-qYqyvGWtWTZF_rs6rPkP3gERq_6NABOp0lADvof1T6bIyB2NbgITB93e1rjdK5ue5nX6pM9SKHQ-6LNsKoS7suRGCT664YG9esOTH-YBURaFYCO7uTDJTfjPK8hSvhbNEOBS9zGXyWqFxuGEa55R-sOAOWCRyjsCOR7vM-OF0sT9F5_9zRC7btzg8saP_wiJ1QnldxpCfip-nTp2TO_dwqzuMCOEi-7sfzhe0D":
        context.add_cookies([{
            "name": "cf_clearance",
            "value": CF_CLEARANCE_VALUE,
            "domain": ".chrono24.com",
            "path": "/",
            "secure": True,
            "httpOnly": True
        }])
        print("🍪 Injected pre-solved Cloudflare clearance cookie.")

    first_was_cached = url_to_path(BASE_URL_CARTIER).exists()
    try:
        first_html = fetch(context, BASE_URL_CARTIER)
    except Exception as e:
        print(f"Stopped at first page: {e}")
        context.close()
        raise SystemExit(1)

    max_page = get_max_page(first_html)
    urls = build_urls("cartier", max_page, 25)
    print(f"Max page found: {max_page}, scraping {len(urls)} pages")

    n_from_network = 0 if first_was_cached else 1
    threshold = random.randint(8, 12)

    for i, url in enumerate(urls, start=1):
        was_cached = url_to_path(url).exists()

        try:
            fetch(context, url)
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

    context.close()


def get_links_details(html):
    urls = []
