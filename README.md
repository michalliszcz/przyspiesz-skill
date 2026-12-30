# przyspiesz

Skill dla asystentów AI (Claude, Codex, Antigravity), który szuka opóźnień w Twoim procesie,
porównuje różne drogi zamiast łatać starą i po pierwszym sukcesie próbuje obalić własny wynik.

Zrobiłem go po tym, jak kolejne „przyspiesz to” kończyły się drobnym szlifem o 10% albo
obietnicą, która znikała przy drugiej próbie. W jeden dzień pracy z tym skillem podmiana
samego dźwięku na gotowym obrazie spadła z 36 sekund do 0,87 sekundy, bo przestała otwierać
program montażowy i kodować obraz od nowa. Odczyt karty projektu spadł z 1,55 sekundy do 78 ms.
A przy 44 startach DaVinci Resolve wyszło, że sam program z bazą w chmurze ma twardą podłogę
6,8 sekundy, więc zamiast dalej szlifować milisekundy, schowałem start w tle w czasie czytania
notatek.

## Chcesz najpierw sprawdzić bez instalacji? (Solo prompt)

Jeśli chcesz przetestować metodę od razu w dowolnym czacie (ChatGPT, Claude, Gemini) bez
pobierania czegokolwiek, skopiuj ten prompt i wklej do nowej rozmowy:

```text
Pomóż mi przyspieszyć mój proces. Nie proponuj od razu kosmetycznych poprawek. Prowadź mnie krok po kroku, zadając po jednym prostym pytaniu na etap, bez technicznego żargonu:

1. Ustal jedno powtarzalne zadanie, na które realnie czekam, ile dokładnie trwa od startu do gotowego wyniku i jedną rzecz, której nie wolno zepsuć. Zapisz to jednym zdaniem: „Od ... do ..., czekam ..., wynik musi zachować ...”.
2. Rozbij czekanie na 3-5 prostych klocków od najdłuższego do najkrótszego i wskaż ten jeden, który zjada najwięcej czasu.
3. Zanim zaczniesz łatać stary krok, sprawdź 3 zupełnie inne drogi: ominięcie etapu, zrobienie go w tle równolegle oraz skrócenie drogi do danych. Dla każdej napisz, ile czasu odzyskam i kiedy tę drogę odrzucimy.
4. Po wyborze najlepszej drogi pomóż mi ją przetestować, a potem spróbuj obalić własny wynik: czy naprawdę czekam krócej, czy nic się nie zepsuło po cichu, kto zapłacił za szybkość (koszt, pamięć, dodatkowe kliknięcia) i co teraz jest najwolniejsze.
5. Na koniec zamknij to w prostym schemacie do powtarzania, z liczbami przed i po oraz sposobem powrotu do starej wersji.

Zacznij od pierwszego pytania.
```

## Jak zainstalować bez znajomości terminala

Nie musisz wpisywać komend z ręki. Otwórz aplikację, w której pracujesz z asystentem
(Claude w zakładce Code, Codex albo Antigravity) i napisz jedno zdanie:

> Zainstaluj u mnie skill z https://github.com/michalliszcz/przyspiesz-skill tak, żeby działał jako /przyspiesz

Asystent sam pobierze pliki do właściwego folderu skilli (`~/.claude/skills/przyspiesz`,
`~/.codex/skills/przyspiesz` albo `~/.gemini/skills/przyspiesz`).

Jeśli wolisz zrobić to sam jedną komendą w terminalu:

```bash
git clone https://github.com/michalliszcz/przyspiesz-skill ~/.claude/skills/przyspiesz
```

(Dla Codexa podmień końcówkę na `~/.codex/skills/przyspiesz`.)

## Jak tego używać

Masz dwa tryby.

1. **Tryb rozmowy bez technicznego żargonu** - napisz:
   `Użyj /przyspiesz i pomóż mi przyspieszyć mój proces`
   Asystent poprowadzi Cię przez 5 prostych kroków: jedno zadanie, prawdziwy czas czekania,
   3 różne drogi, próba obalenia wyniku i zapisanie nowego schematu.
2. **Tryb techniczny** (kod, skrypty, API, automatyzacje, start aplikacji) - napisz:
   `/przyspiesz [co trwa za długo]`
   Asystent zmierzy całość, policzy teoretyczny sufit zysku, porówna co najmniej dwie różne
   drogi parami AB i BA, sprawdzi, czy test wykrywa błędy, i odda krótki raport z liczbami.

## Co jest w środku

| Plik | Do czego służy |
|---|---|
| `SKILL.md` | główna procedura w 4 krokach: pomiar, zmiana drogi, obalanie wyniku, zapis |
| `references/warsztat-z-uzytkownikiem.md` | wersja rozmowy krok po kroku bez żargonu technicznego |
| `references/praktyka.md` | przykłady zmiany hipotezy z montażu, CRM, raportów i pracy ludzi |
| `references/pomiary.md` | format par pomiarowych AB/BA i zasady interpretacji |
| `scripts/pomiar.py` | rejestrator pomiarów w czystym Pythonie (zero dodatkowych pakietów) |
| `scripts/porownaj.py` | porównywarka par JSONL, która odrzuca pozorne zyski |
| `scripts/test_porownaj.py` | testy porównywarki i rejestratora |

## Trzy zasady, które robią różnicę

1. **Mierzysz czekanie człowieka, nie jednego etapu.** Przyspieszenie kroku o 20 razy nic nie
   daje, jeśli cały proces nadal stoi w innym miejscu.
2. **Zawsze co najmniej dwie różne drogi.** Najpierw sprawdzasz, czy kosztowny etap da się
   w ogóle ominąć, schować w tle albo skrócić drogę do danych.
3. **Po pierwszym sukcesie próbujesz go obalić.** Odwracasz kolejność prób (AB i BA), celowo
   podajesz błędny wynik, żeby sprawdzić, czy test go wyłapie, i patrzysz, czy oszczędność
   nie zniknęła po odrzuceniu jednej najszczęśliwszej próby.

Pełny opis po polsku wrzuciłem też na [michalliszcz.pl](https://michalliszcz.pl/notatki/skill-przyspiesz-jak-go-zainstalowac/).

Licencja MIT. Bierz i przerabiaj pod siebie.
