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

Proste paczki używają gotowego [szablonu instalatora](.opencode/skills/package/templates/copy-installer/README.md): automatyczne nadpisanie bez blokady wersji/hashów gry, backupy, komunikaty „Instaluję / Zainstalowano” dla plików i log. Kontrole integralności paczki i backupów pozostają; nie gwarantuje to zgodności zasobów Steam/GOG ani różnych buildów. Python jest potrzebny tylko autorowi do budowy ZIP, która ma własny log; gracz używa PowerShella (Windows) lub Basha (Linux/Deck). Delty są osobną ścieżką. Commit i push wyłącznie na polecenie.

Rekonesans, ekstrakcja i końcowy review obejmują również kontrolę tekstów w DLL/kodzie gry. Wyniki trafiają do istniejących dokumentów; nie ma automatycznej podmiany wszystkich stringów. CodeGraph/Graphify pozostają opcjonalną pomocą autora — toolbox nie wymaga ich ani nie uruchamia automatycznie.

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

## 4. Wysyłanie paczki na Steam Deck

Pomocnik autora (Bash + SSH/scp), nie instalator toolboxa ani część ZIP-a gracza:

```sh
bash ./WYSLIJ-NA-DECK.sh "/ścieżka/do/folderu-wydania" --host deck@ADRES_DECKA --install
```

Folder musi zawierać `instaluj.sh`; ZIP najpierw rozpakuj. Bez `--install` następuje
wyłącznie transfer. Opcjonalne `--game "/ścieżka/gry/na/Decku"` wskazuje grę zamiast
autodetekcji. Każdy transfer ma osobny katalog na Decku i lokalny log; błąd scp
blokuje instalację. Nie ma automatycznego usuwania starych wydań.

Domyślny host to alias SSH `steamdeck` (lub `DECK_HOST`). Własny adres, konfigurację
aliasu i opcjonalne logowanie kluczem opisuje [deck.txt](deck.txt). Helper niczego
nie konfiguruje sam i nie wymaga Pythona. Testy offline nie potwierdzają działania
na rzeczywistym Decku.

## Windows

W PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Przy aktualizacji dopisz `--aktualizuj`. Następnie przejdź do katalogu gry i uruchom `opencode`; komendy `/spolszcz`, `/spolszcz-kontynuuj`, `/spolszcz-review` i `/spolszcz-lekcje` są takie same.
