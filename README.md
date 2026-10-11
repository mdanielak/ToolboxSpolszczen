# ToolboxSpolszczen — szybki start

Wymagane: działający OpenCode z wybranym modelem. Projekt to **istniejący katalog gry**. Toolbox trzymaj w stałym miejscu; instalacja jest lokalna, do `<gra>/.opencode/`.

## 1. Instalacja i uruchomienie

W terminalu (Linux / Steam Deck), podmień ścieżki:

```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry"
cd "/sciezka/do/gry"
opencode
```

W OpenCode wpisz:

```text
/spolszcz
```

Wznowienie istniejącego spolszczenia: `/spolszcz-kontynuuj`.

Przed pakowaniem `game-header-pl` przygotowuje w `package/` header oryginalny i kwadratowy `_header_PL.jpeg` z polską flagą. Same grafiki, bez budowy paczki: `/spolszcz-header-jpg` (opcjonalnie dopisz ścieżkę projektu lub wskazówki). Kolejne RC korzystają z gotowych grafik.

Przegląd gotowego tłumaczenia: `/spolszcz-review`. Najpierw zapisuje w `docs/REVIEW.md` tabele propozycji z oceną **zalecana** / **do decyzji**, niczego nie zmieniając. Po lekturze podaj decyzje, np. `/spolszcz-review przyjmij zalecane; z do decyzji tylko partia 3; odrzuć Scout → Skaut`. Wtedy nakłada przyjęte poprawki i buduje nową paczkę RC.

## 2. Aktualizacja toolboxa w projekcie

Po uaktualnieniu plików źródłowego toolboxa uruchom w terminalu:

```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry" --aktualizuj
```

Zastępowane instrukcje mają backup w `<gra>/.opencode/toolbox-backup-*`; własne notesy silników i przypadki gier pozostają. To aktualizacja narzędzi, **nie spolszczenia w grze**. Następnie uruchom OpenCode z katalogu gry jak wyżej.

**Po zmianie nazwy/przeniesieniu toolboxa:** uruchom instalator z nowego katalogu z `--aktualizuj`. Pokaże starą i nową ścieżkę oraz zapyta `Nadpisać? [t/N]`. Wpisz `t`, aby zmienić wskaźnik `<gra>/.opencode/PROJEKTSPOLSZCZENAI.txt` i kontynuować aktualizację; poprzedni wskaźnik trafi do backupu. Enter, `n` lub brak odpowiedzi przerywa bez zmian. Nie przenosi to wiedzy ze starego toolboxa. Historyczna nazwa pliku pozostaje dla zgodności.

## 3. Learn — zebranie lekcji

W OpenCode uruchomionym w katalogu gry:

```text
/spolszcz-lekcje
```

Lub wskaż konkretny projekt spolszczenia:

```text
/spolszcz-lekcje "/sciezka/do/gry/Nazwa_PolishTranslation"
```

Komenda analizuje projekt bez tłumaczenia i zmieniania gry. Zapisuje lekcje w `<toolbox>/.opencode/skills/game-recon/references/engines/cases/` i w notesie silnika. Źródło zna z `<gra>/.opencode/PROJEKTSPOLSZCZENAI.txt`; po aktualizacji instrukcji możesz też wskazać je jawnie:

```text
/spolszcz-lekcje --toolbox "/sciezka/do/ToolboxSpolszczen"
```

Gdy centralny zapis jest niemożliwy, zostawia lokalne `docs/ENGINE-CASE.md` i informuje o tym — to nie oznacza dodania lekcji do toolboxa.

## Windows

W PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Przy aktualizacji dopisz `--aktualizuj`. Następnie przejdź do katalogu gry i uruchom `opencode`; komendy `/spolszcz`, `/spolszcz-kontynuuj`, `/spolszcz-review` i `/spolszcz-lekcje` są takie same.
