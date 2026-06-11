import time
import json

def retry_if_fails(retries=3, delay=2):
    """Dekorator, bo lubi czasem wywalić błąd połączenia przy scrapowaniu"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == retries - 1:
                        raise e # jak po x razach dalej nie dziala, to rzucamy błąd
                    print(f"Poślizg na łączu... Próbuje znowu za {delay}s")
                    time.sleep(delay)
        return wrapper
    return decorator

def save_ranking(beers_list, filename="ranking_ipa.json"):
    data = [b.to_dict() for b in beers_list]
    # with samo ogarnie zamkniecie pliku po zapisie
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"\nZapisano wszystko elegancko w {filename}.")