---
name: przyspiesz
description: "Znajduje i usuwa opóźnienia w dowolnym procesie, wdraża usprawnienia w granicach zgody i próbuje obalić własny wynik. Użyj na „przyspiesz”, „20x szybciej”, „50 razy szybciej”, „ma być instant”, „dlaczego tak długo”, „skróć czas oczekiwania”, „poszukaj jeszcze innej drogi” w kontekście wydajności. Obejmuje start aplikacji, pracę agentów, skrypty, API, montaż, oczekiwanie i przekazania między ludźmi. NIE myl ze zmianą tempa filmu."
---

# Przyspiesz

Zacznij od zdania „Od … do …, użytkownik czeka …, wynik musi zachować …”. Ustal to z prośby, działającego systemu i poprzednich prób. Gdy brakuje pomiaru, wykonaj go. Wybierz jeden cel użytkownika. Jeśli prosi o analizę bez zmian, pozostaw poprawki w próbie lokalnej.

Gdy użytkownik chce przejść wspólnie przez usprawnienie własnego workflow bez technicznego żargonu („pomóż mi przyspieszyć mój proces”, „przejdźmy przez mój workflow”), prowadź rozmowę etap po etapie według [warsztatu z użytkownikiem](references/warsztat-z-uzytkownikiem.md) - zachowując wszystkie poniższe wymogi pomiaru, szukania alternatyw i próby obalenia własnego wyniku.

## 1. Zmierz to, co ma się skończyć

- Odtwórz ostatnie rzeczywiste wykonanie. Dla rozmowy przejrzyj także kolejki, narzędzia, powtórki, oczekiwanie na model i moment, w którym człowiek mógł wrócić do pracy. Zapisz odsetek objętej historii i luki. Nie dopowiadaj czasów na podstawie liczby wywołań.
- Z góry wybierz świadectwo poprawności, dopuszczalny koszt, minimalny odczuwalny zysk i przypadek odłożony do ostatniej próby. Zapisz, co każe Ci wycofać zmianę. Przy częstej operacji policz oszczędność na dzień z rzeczywistej częstości. Założenia oznacz.
- Rozdziel pierwszą odpowiedź, użyteczny wynik i domknięcie pracy w tle. Dolicz rozruch, oczekiwanie, ponowienia, kontrolę jakości i sprzątanie tam, gdzie należą do celu. Sprawdź również wpływ na następne wywołanie. Ustal stan wejścia, wersje, zakres danych, maszynę, obciążenie i rodzaj pamięci podręcznej.
- Mierz zegarem monotonicznym. Jeśli masz dostęp do kodu, wstaw punkty pomiarowe na granicach operacji. Po profilowaniu zrób pomiar bez profilera. Dla pracy równoległej wyznacz ciąg zależności, który kończy się ostatni. Nie sumuj nakładających się czasów.

## 2. Zakwestionuj konstrukcję procesu

Zanim poprawisz kod, wskaż najdroższe oczekiwanie. Przy czasie całkowitym `T` i usuwalnym czasie `s` na ścieżce krytycznej optymistyczny limit to `T/(T-s)`, gdy reszta zostaje bez zmian i `s < T`. Dla celu `k×` trzeba zdjąć co najmniej `T·(1−1/k)`. Jeśli to za mało, zmień zakres hipotezy. Cel 20× wymaga usunięcia 95% oczekiwania, 50× wymaga 98%.

Porównaj co najmniej dwie różne drogi. Dla każdej zapisz „zmieniam …, odzyskam około …, odrzucę to, jeśli …”. Najpierw przetestuj tani sposób rozstrzygnięcia.

1. Czy można w ogóle ominąć kosztowny etap dla tej prośby? Czy poprawny fragment wyniku już istnieje? Jak rozpoznasz zmianę źródła, unieważnienie albo inną wersję?
2. Czy można skrócić drogę do danych? Jeden odczyt pod blokadą, operacja zbiorcza, lokalny indeks z kontrolą wersji, zdarzenie zamiast stałej pauzy, oficjalne API zamiast sterowania oknami.
3. Co można wykonać jednocześnie, bez dwóch właścicieli zasobu, dodatkowej zgody ani przeniesienia pracy poza pomiar? Czy wcześniejsza odpowiedź naprawdę odblokowuje człowieka?
4. Czy da się zmienić algorytm, format, kolejność pracy, miejsce obliczeń lub sposób przekazania? Sprawdź dostępne narzędzia, lokalną dokumentację i bieżące źródła producenta. Przy barierze sprawdź rozwiązanie z innej kategorii. Zmierz je na małej reprezentatywnej próbce.

[Przykłady z montażu i innych procesów](references/praktyka.md) pomagają wybrać próbę, gdy pierwszy sposób zawodzi.

## 3. Spróbuj udowodnić, że usprawnienie jest pozorne

Uruchom tę rundę po pierwszym sukcesie i po każdej istotnej zmianie. Zacznij od najsilniejszego zarzutu wobec własnego wyniku.

- **Czy test potrafi wykryć błąd?** Na kopii podaj celowo nieaktualny wynik, przerwane zadanie lub błędną odpowiedź. Jeśli pomiar nadal pokazuje sukces, napraw test. Sprawdź też najprostszy konkurencyjny wariant, np. usuń kosztowną część własnej poprawki i ponów próbę.
- **Czy efekt znika po zamianie kolejności?** A oznacza wersję wyjściową, B kandydatkę. Mierz parami AB, BA przy tym samym wejściu. Odtwórz stan między próbami, rozdziel pierwsze i kolejne uruchomienia. Zachowaj najwolniejszą próbę, błędy i powód każdego przerwania. Przy płatnych operacjach, wysyłce lub edycji danych użyj kopii, odtworzenia zdarzeń albo naturalnych prób. Nie powtarzaj skutku dla statystyki.
- **Kto zapłacił za szybszy wynik?** Porównaj jakość, responsywność w trakcie, zużycie zasobów, koszty, kolejki, powrót po błędzie, stan końcowy i zachowanie innych użytkowników. Sprawdź utratę uprawnień, równoległego właściciela, niedostępną usługę i zmianę danych stosownie do ryzyka.
- **Czy to działa poza próbką?** Powtórz na odłożonym przypadku lub niezależnym odczycie. Jeżeli obala wniosek, wróć do pomiaru, zawęź zastosowanie lub wycofaj zmianę. Nie dostrajaj rozwiązania w kółko do tego samego testu.
- **Co teraz trwa najdłużej?** Zbuduj ponownie rozkład czasu. Dopóki jest realna, bezpieczna hipoteza istotnej poprawy, przetestuj ją teraz. Samo osiągnięcie mnożnika, pierwsza przeszkoda i zapewnienie producenta nie zamykają badania.

## 4. Zachowaj wynik, który da się sprawdzić

Skorzystaj z [formatu pomiaru i rejestratora](references/pomiary.md). Porównywarka działa bez dodatkowych pakietów i nie uruchamia mierzonego procesu.

```sh
python3 scripts/porownaj.py pary.jsonl --cel 20
```

Podaj osobno zmianę czasu całości, etapu i pierwszej odpowiedzi. Porównaj mediany, różnice w parach, rozrzut i błędy. Przy małej próbce podaj wszystkie wyniki. Zysk etapu nie dowodzi zysku całej operacji. Sprawdź wynik skryptu na jednej parze ręcznie. Rozbieżność wyjaśnij przed wdrożeniem.

W granicach zlecenia wprowadź najprostszą zmianę zachowującą zysk, z kontrolą poprawności, powrotem do poprzedniego wariantu i testem regresji. Zweryfikuj rzeczywiście używaną wersję po instalacji. Wykonaj pełną drogę do sprawdzonego wyniku, łącznie z zakończeniem. Wskaż, czego nie sprawdzono.

Zostaw krótki raport z wejściem, wersjami, komendą odtworzenia, surowymi pomiarami bez sekretów, próbami podważenia, odrzuconymi rozwiązaniami i ograniczeniem. Zakończ, gdy pozostałe drogi nie dają istotnego zysku, łamią warunki albo wymagają konkretnej niedostępnej decyzji lub zależności. Zapisz, jaka zmiana danych, wersji lub kosztu uzasadni kolejny test. Przy kolejnym wywołaniu odczytaj raport, sprawdź stan bieżący, podważ poprzednie założenie i sprawdź nową możliwość. Nie twórz cyklicznego zadania.
