# Pary pomiarowe

Zdefiniuj pojedynczy wynik i sposób niezależnego sprawdzenia. Ustal przed próbą koszt maksymalny, próg sensownej oszczędności i trudniejszy przypadek. Na prawdziwym procesie sprawdź osobno zimny start, pracę podczas sesji, błąd oraz zakończenie.

## Zbieranie

Dwie sąsiadujące linie JSONL na parę, w faktycznej kolejności wykonania. Nazwa pary jest unikalna w pliku. Zmień ją w każdej kolejnej parze. Jeden plik może zawierać różne warunki, każda grupa otrzyma własny wynik. Na przykładzie poniżej B wystartowało pierwsze. Jedna para wystarcza do sprawdzenia formatu.

```jsonl
{"para":"01","wariant":"B","warunki":"Mac / wejście 7 / zimny","ms":883,"pierwszy_ms":110,"ok":true,"wynik":"wersja-7/1092","kontrole":{"klatki":true,"źródło":true,"sprzątanie":true},"etapy_ms":{"odczyt":90},"zasoby":{"API":1}}
{"para":"01","wariant":"A","warunki":"Mac / wejście 7 / zimny","ms":1230,"pierwszy_ms":200,"ok":true,"wynik":"wersja-7/1092","kontrole":{"klatki":true,"źródło":true,"sprzątanie":true},"etapy_ms":{"odczyt":420},"zasoby":{"API":3}}
```

- `warunki` identyfikują powtarzalny scenariusz, dane i środowisko. Zmiana biblioteki, źródła, sprzętu, równoległego obciążenia lub rozgrzania wymaga nowej grupy. Wersją mierzonej poprawki jest `wariant`. Pomiary muszą pozostać porównywalne.
- `ms` obejmuje całą drogę do ustalonego celu. `pierwszy_ms` jest opcjonalny. `etapy_ms` to czasy odcinków, również zagnieżdżonych. `zasoby` to koszty, np. płatne wywołania, bajty, czas procesora. W jednej grupie zachowaj te same mierniki. Dla każdej kontroli wpisz prawdziwy wynik logiczny.
- `wynik` musi identyfikować równoważny rezultat. Wyprowadź go z pomiaru, np. skrótu zweryfikowanej treści, liczby i kolejności rekordów z wersją źródła albo sprawdzonego zestawu cech. Przy niedeterministycznym wyniku porównaj z niezależnym wzorcem w ustalonej tolerancji. Sam kod wyjścia, napis „OK”, nazwa pliku, PID i identyfikator zadania nie wystarczą. Zapisz sposób sprawdzenia. Porównywarka nie widzi oryginału.
- Przy awarii zachowaj `ok: false`, czas do błędu i niespełnioną kontrolę. Nie usuwaj próby. Bezpiecznie przerwanej serii nie uzupełniaj domysłami. Nie rejestruj sekretów, nazw klientów, treści rozmów ani danych logowania.

### Opcjonalny pomiar bezpośrednio w Pythonie

Dodaj katalog `scripts` tego skilla do `PYTHONPATH` wyłącznie dla własnej próby. [pomiar.py](../scripts/pomiar.py) zapisuje jedną linię również przy wyjątku. W tym przykładzie oba warianty obliczają tę samą sumę. To ćwiczenie z formatu, bez wniosków o pracy użytkownika.

```python
from pomiar import Pomiar

for i, order in enumerate(("AB", "BA", "AB", "BA")):
    for variant in order:
        with Pomiar("sumy.jsonl", f"próba-{i}", variant, "liczby 1..100000") as p:
            with p.etap("suma"):
                n = 100000
                value = sum(range(1, n+1)) if variant == "A" else n*(n+1)//2
            p.pierwszy()
            p.wynik(str(value), kontrole={"wzorzec": value == 5000050000})
```

Użyj pustego pliku dla nowego eksperymentu. Czas biegnie od wejścia do wyjścia z `with`, łącznie z kontrolami. Zmierz czynności spoza procesu również na zewnątrz, jeśli mają znaczenie. Przy pomiarze operacji asynchronicznej odbierz faktyczny wynik w obrębie pomiaru. `p.pierwszy()` zapisuje tylko pierwszy sygnał. `p.wynik` wywołaj raz po zamknięciu etapów. Opcjonalnie dodaj `zasoby={"API": liczba_wywolan}`. Brak wyniku albo fałszywa kontrola kończy próbę błędem.

## Interpretacja

```sh
python3 scripts/porownaj.py pary.jsonl --cel 10 --minimum-ms 250
```

[porownaj.py](../scripts/porownaj.py) wypisuje JSON. Kod 2 oznacza niepoprawne dane, 1 odrzuconą grupę, 0 poprawnie wykonane porównanie. O decyzji mówi `ocena`, nie sam kod 0. Próg 250 ms jest przykładowy.

| Ocena | Co sprawdzić |
|---|---|
| `odrzucone` | Błąd, utracona kontrola albo inny wynik. Znajdź przyczynę przed porównywaniem czasów. |
| `brak_zysku`, `poniżej_progu` | Poszukaj zmiany na ścieżce krytycznej. |
| `do_sprawdzenia` | Przeanalizuj ostrzeżenia i próbę, w której B przegrywa. |
| `zysk_w_próbce` | Sprawdź najtrudniejszy przypadek i działającą instalację. Osobno sprawdź `cel_w_próbce`. |

Przy co najmniej trzech parach pole `bez_największego_zysku` pokazuje kontrolne przeliczenie po pominięciu pary z największą oszczędnością czasu. Pełny wynik zachowuje wszystkie próby. To sprawdzian wrażliwości wniosku na jeden korzystny przypadek.

`budżet_ms` i `brakuje_ms` wskazują czas docelowy i pozostałą oszczędność. W `etapy_ms` szukaj `sam_etap_nie_wystarczy`. Dla każdej próby B skrypt odejmuje czas badanego odcinka od całego czasu tej próby, następnie bierze medianę. To najbardziej optymistyczny wariant usunięcia tego odcinka przy niezmienionej reszcie. Czas równoległej pracy może ograniczyć zysk. Nie sumuj limitów. Gdy wszystkie etapy osobno wypadają za słabo, rozważ zmianę całej drogi do wyniku.

`iloraz_median` to mediana A podzielona przez medianę B. `zysk_mediany_par` to mediana różnic A minus B w poszczególnych parach. Różnica median może dać inną liczbę. Dla co najmniej 10 par pojawia się p90 według najbliższej rangi. Zasada minimum trzech par w obu kolejnościach i poprawy w co najmniej dwóch trzecich par pomaga znaleźć słabe dowody. Nie jest testem istotności statystycznej. Koszt, wydajność i jakość oceniaj łącznie, również gdy nie wszystkie mieszczą się w tych polach.
