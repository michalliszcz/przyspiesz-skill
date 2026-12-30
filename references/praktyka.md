# Jak zmieniać hipotezę

## Wnioski z rzeczywistych pomiarów (montaż i automatyzacja)

Wartości poniżej opisują pojedyncze doświadczenia na konkretnej maszynie. Użyj metody pomiaru, a wyniki sprawdź u siebie od nowa.

| Obserwacja | Próba, która rozstrzyga |
|---|---|
| Odczyt karty projektu z pełną synchronizacją trwał 1,55 s, lokalny ok. 78 ms. Po wdrożeniu proporcja zmieniła się z ok. 20× do 17,7×. | Zmierz ponownie na świeżych danych. Porównaj treść i rewizję. Zmień źródło między seriami. Odróżnij pierwszy odczyt, dalszą pracę i moment wymagający ponownego potwierdzenia źródła. |
| Zmiana samego odsłuchu przy zatwierdzonym obrazie zajęła 0,87 s wobec historycznych ok. 36 s na ponowny render i sprawdzenie obrazu. | Ustal, czy obraz można bezpiecznie skopiować. Sprawdź pakiety wideo, kolor, synchronizację próbek i poprawność miksu. Zmień wersję osi i sprawdź odmowę ponownego użycia. Około 42× dotyczy tej ścieżki podglądu, nie całej pracy ani dostawy. |
| Sama odpowiedź systemu o wirtualnym ekranie wyprzedzała rzeczywistą gotowość podglądu. Dodatkowe próby ustawienia mogły trwać dłużej od prostszego rozwiązania. | Oddziel przyjęcie polecenia, identyfikator urządzenia, pierwszą prawidłową klatkę i gotowość do sterowania. Zmierz płynność obrazem kontrolnym. Sprawdź ekran główny, przejęcie klawiatury, starą klatkę, drugiego właściciela i powrót po błędzie. |
| Przy zamkniętym edytorze wideo przygotowanie ekranu skróciło się z 1,68 do 0,93 s, całość do pustego panelu z SDK z 9,15 do 8,26 s. W trzech z czterech par czas wewnątrz samej aplikacji był dłuższy. | Trzymaj tę samą bibliotekę projektów. Rozdziel czas przed startem programu, jego dziennik, panel, serwer API i załadowanie docelowego projektu. Sprawdź ostatnią parę, w której stara wersja była wyjątkowo wolna. Nie obiecuj poprawy w samym silniku. |
| W dodatkowej próbie na drugim ekranie program zawisł przy napisie „Loading Audio Plugins”. Trzy próbki pokazały oczekiwanie 10 wątków podczas łączenia z biblioteką projektów. Powtórka zakończyła się prawidłowo. | Nie ufaj ostatniej etykiecie w logu. Sprawdź, co w tej chwili robi proces. Zachowaj porażkę obok udanej powtórki. Wcześniejsze wykrycie blokady nie oznacza usunięcia przyczyny. |
| Po renderze trwała wysyłka, do której edytor nie był już potrzebny. | Oddziel właścicieli zasobów. Sprawdź zapis, tożsamość wersji, stan procesu i zwolnienie ekranu. Nie przyspieszaj następnej próby zostawieniem aplikacji otwartej wbrew intencji użytkownika. |
| W 44 startach edytora wideo sam silnik z biblioteką sieciową miał twardą podłogę ok. 6,8 s. | Gdy pojedyncze etapy nie dają skoku rzędu wielkości, zmień kolejność pracy: pre-start w tle na początku zlecenia chowa 8 s rozruchu w czasie czytania notatek i planowania, bez zostawiania otwartego programu po renderze. |

## Zastosowanie poza montażem

- **Admin lub CRM.** Przygotuj tę samą listę z tego samego stanu danych. Porównaj odczyty po jednym rekordzie, stronicowanie i pobranie zbiorcze. Zmień stan jednego rekordu, dołóż nowe uprawnienie, błąd strony i duplikat. Sprawdź kolejność, kompletność i granice dostępu. Zmierz płatne wywołania. Nie wysyłaj testowych maili do klientów.
- **Raport cykliczny.** Sprawdź pełną przebudowę i aktualizację tylko zmienionych pozycji. Porównaj okres zamknięty z otwartym. Dodaj spóźnioną korektę lub usunięcie w poprzednim miesiącu. Sprawdź, czy obie drogi dały prawidłowe sumy. Wlicz koszt budowy indeksu i przygotowania danych.
- **Rozmowa z agentem.** Zlicz rundy od prośby do używalnej odpowiedzi. Oznacz ponowne czytanie tych samych instrukcji, uruchamianie interpreterów, zbędne oczekiwania na siebie i oczekiwanie na człowieka. Odtwórz zmianę kontekstu lub wykonawcy. Jeśli szybsza ścieżka opiera się na przestarzałym stanie, potrzebuje ponownego odczytu na granicy zmiany.
- **Długi proces z kolejką.** Oznacz czas przyjęcia, faktycznego rozpoczęcia, wyniku, potwierdzenia i zakończenia sprzątania. Zasymuluj utratę odpowiedzi po zapisie na kopii. Sprawdź identyfikator operacji przed próbą ponowienia. Dwie operacje modyfikujące ten sam obiekt wymagają kontroli kolejności i odtworzenia stanu.
- **Proces między ludźmi.** Sięgnij do znaczników czasu rzeczywistych spraw. Rozdziel godziny robocze, kolejkę, oczekiwanie na materiał i aktywną pracę. Sprawdź pełny cykl łącznie z poprawkami. Gdy nie da się przeplatać prób, dobierz podobne przypadki, opisz różnice i nie przypisuj efektu wyłącznie badanej zmianie.

## Minimalny zapis decyzji

```text
Cel użytkownika i definicja zakończenia
Wersje, warunki, liczba prób, luki w danych
Hipoteza, spodziewany zysk i co ją obali
Co porównano, co odrzucono i dlaczego
Oszczędność całości, etapu, koszt i najgorszy przypadek
Test, który faktycznie wyłapał błąd, oraz próba poza próbką
Aktywna wersja, odtworzenie i cofnięcie
Największe pozostałe oczekiwanie i co uzasadni kolejny test
```
