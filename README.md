# Projekt: Szukacz dobrych IPA
Autor: Krzysztof Oleszczuk (s33626)

O co w tym chodzi:
Napisałem skrypt, który wchodzi na stronę sklepu Piwne Mosty, zaciąga stamtąd aktualną ofertę piw w stylu IPA, a potem leci na Untappd i szuka dla nich ocen. Program pozwala wyświetlić ranking od najlepszego, poszukać najciekawszej opcji w konkretnym budżecie i zapisać to wszystko do pliku.

Z wymagań projektowych wrzuciłem tutaj następujące rzeczy:
1. Klasy: Mam model Beer, który przechowuje wszystkie dane o konkretnym piwie i sam się ładnie formatuje.
2. Własny wyjątek: Zrobiłem klasę UntappdBanException, która wywala błąd, jak serwer nas zablokuje za zbyt szybkie wysyłanie zapytań.
3. Wyrażenia regularne (regex): Używam ich mocno do wyciągania cen z tekstu i czyszczenia nazw piw (żeby wywalić słowa typu puszka, butelka, pojemności, bo to psuje wyszukiwanie).
4. Własny dekorator: Napisałem @retry_if_fails, który automatycznie powtarza żądanie, jak nagle zerwie połączenie podczas scrapowania.
5. Generator: Pobieranie piw ze sklepu używa yield, żeby działać w locie strona po stronie.
6. Comprehensions i lambdy: Użyłem ich do szybkiego przefiltrowania piw, na które nas stać, oraz do sortowania całego rankingu po ocenach.
7. Context manager (with) i serializacja: Zapisywanie rankingu do pliku JSON używa bloku with, żeby bezpiecznie zamknąć plik.

Jak to uruchomić:
Krok pierwszy to zainstalowanie dwóch zewnętrznych bibliotek, bez których scraper nie ruszy. Wpisz w terminalu: pip install requests beautifulsoup4
Krok drugi to odpalenie w terminalu głównego pliku wpisując: python main.py
Krok trzeci to po prostu używanie menu. Najpierw wybierz opcję numer 1, żeby skrypt pobrał wszystkie dane (celowo ustawiłem wymuszone przerwy w kodzie, więc to chwilę potrwa, inaczej Untappd od razu daje bana na IP). Jak już skończy mielić, można używać reszty opcji.


