# ProjektSpolszczenAI — szybki start

Wymagane: działający OpenCode z wybranym modelem. Projekt to **istniejący katalog gry**. Toolbox trzymaj w stałym miejscu; instalacja jest lokalna, do `<gra>/.opencode/`.

## 1. Instalacja i uruchomienie

W terminalu (Linux / Steam Deck), podmień ścieżki:

```sh
cd "/sciezka/do/ProjektSpolszczenAI"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry"
cd "/sciezka/do/gry"
opencode
```

W OpenCode wpisz:

```text
/spolszcz
```

Wznowienie istniejącego spolszczenia: `/spolszcz-kontynuuj`.

Przegląd gotowego tłumaczenia: `/spolszcz-review`. Najpierw zapisuje w `docs/REVIEW.md` tabele propozycji z oceną **zalecana** / **do decyzji**, niczego nie zmieniając. Po lekturze podaj decyzje, np. `/spolszcz-review przyjmij zalecane; z do decyzji tylko partia 3; odrzuć Scout → Skaut`. Wtedy nakłada przyjęte poprawki i buduje nową paczkę RC.

## 2. Aktualizacja toolboxa w projekcie

Po uaktualnieniu plików źródłowego toolboxa uruchom w terminalu:

```sh
cd "/sciezka/do/ProjektSpolszczenAI"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry" --aktualizuj
```

Zastępowane instrukcje mają backup w `<gra>/.opencode/toolbox-backup-*`; własne notesy silników i przypadki gier pozostają. To aktualizacja narzędzi, **nie spolszczenia w grze**. Następnie uruchom OpenCode z katalogu gry jak wyżej.

## 3. Learn — zebranie lekcji

W OpenCode uruchomionym w katalogu gry:

```text
/spolszcz-lekcje
```

Lub wskaż konkretny projekt spolszczenia:

```text
/spolszcz-lekcje "/sciezka/do/gry/Nazwa_PolishTranslation"
```

Komenda analizuje projekt bez tłumaczenia i zmieniania gry. Zapisuje doświadczenia w źródłowym toolboxie wskazanym przez `<gra>/.opencode/PROJEKTSPOLSZCZENAI.txt`. Gdy centralny zapis jest niemożliwy, zostawia lokalne `docs/ENGINE-CASE.md` i informuje o tym.

## Windows

W PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Przy aktualizacji dopisz `--aktualizuj`. Następnie przejdź do katalogu gry i uruchom `opencode`; komendy `/spolszcz`, `/spolszcz-kontynuuj`, `/spolszcz-review` i `/spolszcz-lekcje` są takie same.
