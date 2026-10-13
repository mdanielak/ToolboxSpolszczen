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

**Po zmianie nazwy/przeniesieniu toolboxa:** uruchom instalator z nowego katalogu z `--aktualizuj`. Pokaże zastane i nową ścieżkę oraz zapyta `Nadpisać? [t/N]`, jeśli wymagają podmiany. Wpisz `t`, aby zmienić wskaźnik `<gra>/.opencode/TOOLBOXSPOLSZCZEN.txt` i kontynuować aktualizację; każdy podmieniany wskaźnik trafi do backupu. Enter, `n` lub brak odpowiedzi przerywa bez zmian. Nie przenosi to wiedzy ze starego toolboxa.

**Migracja nazwy wskaźnika:** nowe instalacje tworzą `TOOLBOXSPOLSZCZEN.txt`.
Aktualizacja starszej instalacji dodaje nowy plik i zachowuje istniejący
`PROJEKTSPOLSZCZENAI.txt` dla dawnych instrukcji; w razie zmiany źródła ujednolica
oba po potwierdzeniu. Agent szuka najbliższego katalogu `.opencode` z jedną z tych
nazw. W tym katalogu preferuje nową, a starej używa tylko przy braku nowej — nie
jako obejścia błędnej nowej ścieżki. Rozbieżne ścieżki napraw instalatorem,
nie usuwaj wskaźników w ciemno.

## 3. Learn — zebranie lekcji

W OpenCode uruchomionym w katalogu gry:

```text
/spolszcz-lekcje
```

Lub wskaż konkretny projekt spolszczenia:

```text
/spolszcz-lekcje "/sciezka/do/gry/Nazwa_PolishTranslation"
```

Komenda analizuje projekt bez tłumaczenia i zmieniania gry. Zapisuje lekcje w `<toolbox>/.opencode/skills/game-recon/references/engines/cases/` i w notesie silnika. Źródło zna z `<gra>/.opencode/TOOLBOXSPOLSZCZEN.txt` (stara nazwa jako fallback według sekcji 2); możesz też wskazać je jawnie:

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

## 5. Wspólne narzędzia autora (opcjonalne)

Jeden `<toolbox>/.venv` może obsługiwać wiele projektów: **Pillow** do obróbki
obrazów, **fontTools** do odczytu/kontroli fontów i **UnityPy** do zasobów Unity.
Dokładne wersje, także zależności UnityPy, zapisuje
[`requirements-tools.txt`](requirements-tools.txt). Lista preferuje gotowe wheels;
wyjątek `tpk-ar` pozwala zbudować jego pakiet źródłowy (lub użyć lokalnego cache).
Nie obejmuje Unity Editora, narzędzi systemowych ani generowania tła AI. Venv
korzysta z zainstalowanego Pythona, nie dostarcza przenośnej instalacji interpretera.
Narzędzia korzystające tylko z biblioteki standardowej nie wymagają venv.

Utworzenie na Linux/Steam Deck (sprawdzone z Pythonem 3.12), z katalogu toolboxa,
**jeśli `.venv` jeszcze nie istnieje**:

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements-tools.txt
./.venv/bin/python -m pip check
```

Windows — odpowiednik w PowerShell (wymagany zainstalowany Python 3.12):

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-tools.txt
& .\.venv\Scripts\python.exe -m pip check
```

Nie trzeba aktywować venv. Przykład uruchomienia narzędzia **z katalogu projektu
spolszczenia**, bez zmiany jego ścieżek roboczych:

```sh
"/sciezka/do/ToolboxSpolszczen/.venv/bin/python" tools/moje_narzedzie.py
```

Agent odnajduje toolbox przez `.opencode/TOOLBOXSPOLSZCZEN.txt`, ze starą nazwą
jako fallback według sekcji 2. Ten sam wskaźnik służy lekcjom i narzędziom — venv
nie potrzebuje osobnego pliku ze ścieżką. Istniejące projekty otrzymują nową nazwę
oraz instrukcje przez `sh INSTALUJ-TOOLBOX.sh --projekt "..." --aktualizuj`
(Windows: odpowiednik PS1). Instalator kopiuje instrukcje, nie venv, i nie
instaluje zależności.

- UnityPy można współdzielić; zachowaj jednak sprawdzone środowiska istniejących
  projektów. Osobny venv jest potrzebny przy konfliktujących wersjach lub innych
  zależnościach. Nie przepinaj automatycznie skryptów i nie mieszaj środowisk przez
  `PYTHONPATH`. Zapis UnityPy sprawdzaj na kopiach przez ponowne otwarcie wyniku.
- Instalacja/aktualizacja wspólnych pakietów wymaga zgody; projekty nie powinny
  samodzielnie zmieniać środowiska używanego przez inne gry. Nie aktualizuj go
  podczas korzystania z niego w innych sesjach. Zmiany wersji zapisz w wymaganiach
  i sprawdź przed wznowieniem pracy projektów.
- Brak venv nie blokuje całego workflow: użyj zgodnego środowiska projektu lub
  zgłoś brak zależności. Nie instaluj niczego automatycznie ani w systemowym Pythonie.
- `.venv` jest ignorowany przez Git, nie trafia do paczek toolboxa ani spolszczeń.
  Gracz nadal nie potrzebuje Pythona. Przy ręcznym tworzeniu ZIP-a toolboxa wyklucz
  `.venv`, zamiast archiwizować cały katalog bez filtrów.
- Po przeniesieniu toolboxa lub zmianie systemu/interpretera odtwórz venv z listy
  wymagań w nowej lokalizacji (istniejącego nie nadpisuj bez sprawdzenia).
  Wskaźniki projektów po przeniesieniu popraw instalatorem zgodnie z sekcją 2.

## Windows

W PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Przy aktualizacji dopisz `--aktualizuj`. Następnie przejdź do katalogu gry i uruchom `opencode`; komendy `/spolszcz`, `/spolszcz-kontynuuj`, `/spolszcz-review` i `/spolszcz-lekcje` są takie same.
