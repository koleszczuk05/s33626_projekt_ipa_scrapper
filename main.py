import sys
import time
from scrapers import fetch_beers, scrape_untappd
from utils import save_ranking
from models import UntappdBanException

__author__ = "Krzysztof Oleszczuk (s33626)"

def show_menu():
    print("\n--- Szukacz dobrych IPA ---")
    print("1. Pobierz piwa i oceny z Untappd")
    print("2. Wyświetl ranking (najlepsze na górze)")
    print("3. Znajdź najlepsze piwo do danej kwoty")
    print("4. Zapisz ranking do JSONa")
    print("5. Wyjście")
    return input("Twój wybór (1-5): ")

def main():
    scraped_beers = []

    while True:
        choice = show_menu()

        if choice == '1':
            print("\nOdpalam scrapera... trzeba trochę poczekać, żeby nie dostać bana na IP.")
            seen_names = set()
            try:
                for b in fetch_beers():
                    if b.name not in seen_names:
                        print(f"Szukam: {b.name} ({b.price} ziko)...", end=" ")

                        score, info = scrape_untappd(b.name)
                        b.rating = score
                        b.match_info = info

                        print(f"-> {score}/5.0 {info}")
                        scraped_beers.append(b)
                        seen_names.add(b.name)
                        time.sleep(2)  # wymuszony delay zeby nie blokowali polaczenia

                print(f"\nKoniec! Mamy {len(scraped_beers)} unikalnych piw.")
            except UntappdBanException as err:
                print(f"\n[KRYTYK] {err}")
            except Exception as e:
                print(f"\n[BŁĄD] Coś się mocno wysypało: {e}")

        elif choice == '2':
            if not scraped_beers:
                print("\nNajpierw musisz coś pobrać (opcja 1).")
                continue

            # sortujemy liste malejaco po ocenach
            sorted_beers = sorted(scraped_beers, key=lambda b: b.rating, reverse=True)
            print("\n--- RANKING ---")
            for i, b in enumerate(sorted_beers, 1):
                if b.rating > 0:
                    print(f"{i}. {b}")

        elif choice == '3':
            if not scraped_beers:
                print("\nBrak danych. Pobierz listę najpierw.")
                continue

            try:
                max_cash = input("\nIle maks chcesz wydać (np. 15.50): ")
                budget = float(max_cash.replace(',', '.'))

                # szybkie filtrowanie piw w podanym budzecie
                affordable = [b for b in scraped_beers if 0 < b.price <= budget and b.rating > 0]

                if affordable:
                    best = max(affordable, key=lambda b: b.rating)
                    print(f"\n🍺 Najlepsza opcja do {budget:.2f} zł:")
                    print(f"-> {best}")
                else:
                    print(f"\nBida, nie ma nic sensownego do {budget:.2f} zł.")
            except ValueError:
                print("\nZła kwota. Wpisuj cyfry.")

        elif choice == '4':
            if not scraped_beers:
                print("\nNie mam co zapisywać.")
            else:
                save_ranking(scraped_beers, "ranking_ipa.json")

        elif choice == '5':
            print("\nZamykam. Na zdrowie!")
            sys.exit(0)
        else:
            print("\nNierozpoznana opcja. Wybierz od 1 do 5.")

if __name__ == "__main__":
    main()