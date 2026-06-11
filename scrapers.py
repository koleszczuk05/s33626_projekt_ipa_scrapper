import re
import requests
from bs4 import BeautifulSoup
from difflib import SequenceMatcher
from models import Beer, UntappdBanException
from utils import retry_if_fails

# Szukamy dobrej IPA w sklepie
SHOP_URL = "https://www.piwnemosty.pl/pol_m_PIWO-KRA3FTOWE_STYL_IPA-Pale-Ale-NEIPA-DIPA-APA-172.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

def string_similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def clean_beer_name(name):
    if not name:
        return ""
    # wycinamy smieci typu pojemnosc czy opakowanie, zeby wyszukiwarka na untappd zlapala
    clean = re.sub(r'(?i)\b(puszka|butelka|ml|cl|keg|keykeg)\b', '', name)
    clean = re.sub(r'(?i)\b(\d{3,4}ml|\d,\d+l|\d+l|\d{3,4})\b', '', clean)
    clean = clean.replace(':', ' ')
    return re.sub(r'\s+', ' ', clean).strip().rstrip('-').strip()

def get_price(text):
    # wyciaganie samej kwoty z tekstu
    match = re.search(r'(\d+[.,]\d{2})\s*z', text, re.IGNORECASE)
    if match:
        return float(match.group(1).replace(',', '.'))

    match_fallback = re.search(r'(\d+[.,]\d{2})', text)
    if match_fallback:
        return float(match_fallback.group(1).replace(',', '.'))
    return 0.0

@retry_if_fails(retries=3, delay=2)
def fetch_beers():
    """Generator zaciągający piwa strona po stronie"""
    page_counter = 0
    while True:
        url = SHOP_URL if page_counter == 0 else f"{SHOP_URL}?counter={page_counter}"
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')

        elements = soup.find_all('a', href=re.compile(r'product-pol-'))
        if not elements:
            break  # koniec stron

        added_now = 0
        for el in elements:
            parent_div = el.find_parent('div', attrs={'data-product_id': True})
            if not parent_div or parent_div.get('data-product_disable') == 'true':
                continue  # pomijamy niedostepne

            raw_name = el.get('title') or el.get_text(strip=True)
            price = get_price(parent_div.get_text(separator=" ", strip=True))

            if raw_name and len(raw_name) > 3 and "Pokaż" not in raw_name:
                cleaned = clean_beer_name(raw_name)
                if cleaned:
                    added_now += 1
                    yield Beer(cleaned, price)

        if added_now == 0:
            break
        page_counter += 1

def single_untappd_search(query, original):
    url = f"https://untappd.com/search?q={query.replace(' ', '+')}"
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        if res.status_code in [403, 429]:
            raise UntappdBanException("Limit zapytań! Untappd rzucił 403/429.")

        soup = BeautifulSoup(res.text, 'html.parser')
        items = soup.find_all('div', class_='beer-item')

        if not items:
            return 0.0, ""

        best_match = None
        max_sim = 0.0

        for item in items[:3]:
            n_el = item.find('p', class_='name')
            b_el = item.find('p', class_='brewery')

            if n_el and b_el:
                full = f"{b_el.get_text(strip=True)} {n_el.get_text(strip=True)}"
                sim = string_similarity(original, full)
                if sim > max_sim and sim > 0.35:
                    max_sim = sim
                    best_match = item

        if best_match:
            rating_span = best_match.find('span', class_='num')
            if rating_span:
                val = rating_span.get_text(strip=True).replace('(', '').replace(')', '')
                return float(val), f"(Pewność: {int(max_sim * 100)}%)"

        return 0.0, ""
    except UntappdBanException as e:
        raise e
    except Exception:
        return 0.0, ""

def scrape_untappd(shop_name):
    # probujemy normalnie
    r, info = single_untappd_search(shop_name, shop_name)
    if r > 0: return r, info

    # heurystyki na kooperacje (czesto x psuje wyszukiwanie)
    if ' x ' in shop_name.lower():
        slash_n = re.sub(r'\s+[xX]\s+', ' / ', shop_name)
        r, info = single_untappd_search(slash_n, shop_name)
        if r > 0: return r, f"{info} [Zamiana X -> /]"

    # usuniecie slowa 'browar'
    if "browar" in shop_name.lower():
        shortened = re.sub(r'(?i)browar\s+', '', shop_name).strip()
        r, info = single_untappd_search(shortened, shop_name)
        if r > 0: return r, f"{info} [Wywalamy słowo browar]"

    # ostatecznosc: slepy traf w pierwszy wynik
    try:
        url = f"https://untappd.com/search?q={shop_name.replace(' ', '+')}"
        res = requests.get(url, headers=HEADERS, timeout=10)
        if res.status_code in [403, 429]:
            raise UntappdBanException("Limit!")
        soup = BeautifulSoup(res.text, 'html.parser')
        first_item = soup.find('div', class_='beer-item')
        if first_item:
            r_span = first_item.find('span', class_='num')
            if r_span:
                val = r_span.get_text(strip=True).replace('(', '').replace(')', '')
                return float(val), "[Na ślepo 1. wynik]"
    except UntappdBanException as e:
        raise e
    except Exception:
        pass

    return 0.0, "[Brak ocen]"