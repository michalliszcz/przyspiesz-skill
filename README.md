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
