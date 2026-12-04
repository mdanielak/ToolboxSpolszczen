---
name: package
description: Unity preferuje BepInEx, inne silniki prosty instalator kopiujący; obie paczki z instalatorem i odinstalatorem dla Windows i Linux; delta tylko wyjątkowo.
---

# package

Przed wydaniem RC: jeśli `docs/REVIEW.md` ma zamknięte (nałożone) rundy, zarchiwizuj je `tools/archiwizuj_review.py --wykonaj` (skill `spolszcz-review`), a `docs/POSTEP.md` skróć do stanu bieżącego i 3 ostatnich wpisów.

Wynik: wersjonowany folder i ZIP, źródła budowy oraz krótki zapis rzeczywistych
sprawdzeń. Wspólne zasady zgód i pracy określa `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`).
Ścieżki poniżej są względem tego skilla.

## 1. Wejście

Przeczytaj `ANALIZA.md`, istniejące `docs/POSTEP.md`, `docs/PAKOWANIE.md`, generator
oraz instrukcję ostatniego wydania. Zachowaj poprawki użytkownika i sprawny układ
projektu. Przy zmianie samego instalatora wykorzystaj **ten sam sprawdzony
payload**, bez ponownego tłumaczenia/importu.

Ustal tytuł, stały slug, wersję, platformy, charakterystyczne znaczniki gry,
maks. 3 kluczowe pliki do sprawdzenia wersji, pliki integracji, slot językowy i zakres. Windows pod Protonem nie jest natywnym Linux;
nie mieszaj ich zasobów. Nie dołączaj całej gry, backupów, zapisów ani niepotrzebnych oryginalnych assetów. Projekty pracują na podstawie uzyskanych zgód; nie zatrzymuj budowy na ponownej kontroli licencji i nie dołączaj odrębnego audytu. Przy dystrybucji zachowaj wymagane informacje o komponentach zewnętrznych i zakres udzielonych uprawnień (w szczególności dla binarnych fontów).

Ewentualne ręcznie przygotowane grafiki nagłówkowe zostają w projektowym `package/`,
obok materiałów do publikacji, nie w payloadzie gry.

## 2. Dobór formatu — reguła domyślna

**Unity → BepInEx portable, jeżeli technicznie wykonalne.** Przeczytaj `references/bepinex-portable.md`. Rozpoznaj Mono/IL2CPP, architekturę, platformę (Windows Steam/GOG; Linux native; Windows pod Protonem) i wersję loadera. Buduj **paczkę z instalatorem kopiującym**: w `GameFiles/` odpowiednie pliki startowe BepInEx, `BepInEx/plugins/` z pluginem/zasobami PL, potrzebna konfiguracja i wymagane NOTICE; obok `instaluj`/`odinstaluj` (BAT, PS1, SH), `CZYTAJ_MNIE.txt` i `manifest.json`. Instalator sam znajduje grę, robi kopię nadpisywanych plików (także istniejącego BepInEx innych modów) i odinstalowuje. Nie wymaga od gracza Pythona ani instalacji systemowej. Nie pakuj EXE ani bazowych plików gry. Nie udawaj, że sam BepInEx zamieni już podmienione assets w plugin: jeśli jest potrzebny hook runtime, przygotuj i sprawdź działający plugin. Agent jest wykonawcą także kodu: samodzielnie analizuje grę, pisze projekt źródłowy C# i hooki, dobiera referencje, kompiluje DLL i testuje zachowanie spolszczenia. Brak przygotowanego pluginu nie jest powodem, by prosić użytkownika o napisanie go. Pełny obowiązkowy przebieg opisuje `references/bepinex-plugin-development.md`; wczytaj go PRZED użyciem generatora ZIP. Jeśli wybrany build Unity nie obsługuje stabilnie BepInEx, mimo konkretnych prób nie da się uzyskać bezpiecznego hooka albo wymagana jest wymiana zasobu przed startem, udokumentuj ograniczenie i przejdź do instalatora kopiującego.

Gotowy skrypt `templates/bepinex-portable/build.py` wyłącznie składa paczkę z odpowiedniego wydania BepInEx i DLL **uprzednio napisanej i skompilowanej przez agenta** (instalator bierze z `templates/copy-installer/`). Brak kompilacji w skrypcie nie jest zwolnieniem agenta z napisania pluginu. Skrypt nie zgaduje wersji ani niczego nie pobiera. Własny AssetBundle PL (np. TMP/font), tworzony i ładowany przez plugin, można dołączyć jawnie przez `--allow-pl-bundles`, ale tylko spod `<NazwaModa>/assets/` z DLL w `<NazwaModa>/`. Oryginalne zasoby gry nadal są zabronione. Sprawdzaj kolizje nazw Windows i ochronę istniejących `.zip.part`. Przygotuj oba wejścia lokalnie, a następnie użyj:

```sh
python3 package/installer/bepinex-portable/build.py --bepinex work/BepInEx-runtime \
  --plugin work/BepInEx-plugin --title "Tytuł Gry" --platform win-x64-mono \
  --slug tytul-gry --version 1.0.0-rc1 --markers "TytulGry.exe" "TytulGry_Data" \
  --readme package/CZYTAJ_MNIE.txt --output package/dist/TytulGry_PL_1.0.0-rc1
```

Najpierw skopiuj **oba** katalogi `templates/bepinex-portable/` i `templates/copy-installer/` do `package/installer/` (obok siebie; nie nadpisuj istniejącego generatora bez potrzeby). Dawna goła nakładka do ręcznego rozpakowania: `--nakladka-zip` — tylko na wyraźne życzenie użytkownika. Opcje platformy i testy są w `references/bepinex-portable.md`. Runtime pobierz z oficjalnego źródła adekwatnego do wersji Unity, jeżeli go potrzebujesz; nie mieszaj wariantów.

**Silnik inny niż Unity → instalator kopiujący jako domyślna metoda.** Użyj gotowego `templates/copy-installer/` (README tamże) i `references/installer-contract.md`; nie pisz instalatora od nowa. Działa z każdą wersją gry (Steam, GOG, Epic): kopiuje pełne pliki spolszczenia, robi kopię oryginałów i umożliwia odinstalowanie. Wybierz charakterystyczne `markers` (jeśli gra ma demo lub inne wydanie z tymi samymi plikami, odrzuć je przez `exclude_markers`) i maks. 3 pliki `version_check` (np. EXE, główny plik danych), a `--originals` wskaż czystą grę.

**Delta tylko wyjątkowo** — gdy pełne pliki są nieracjonalnie duże. Wtedy `references/deltas.md` (ten sam kontrakt dla gracza, agent pisze generator i instalator). Zapisz powód w `docs/PAKOWANIE.md`.

**Gdy użytkownik chce przepisać gotowe spolszczenie Unity z instalatora delta na BepInEx**, wykonaj `../spolszcz-migruj-bepinex/SKILL.md` oraz `references/bepinex-plugin-development.md`. Nie wykorzystuj powyższej uwagi o zachowaniu starej metody jako pretekstu do odmowy podjęcia migracji. Zachowaj stare, działające wydanie jako bezpieczny fallback i buduj nowe obok; raportuj realną niewykonalność dopiero po analizie i próbach. Przy innych istniejących projektach zachowaj obecną, działającą metodę, jeśli migracja grozi regresją; nowe domyślne preferencje stosuj przy nowych projektach i świadomych przebudowach wydania. Nagłówki pozostają obok paczki, nie w payloadzie. Generator BepInEx i instalator kopiujący to różne workflow; nie uruchamiaj budowy copy-installer dla ZIP-a BepInEx.

## 3. Obsługa bez zbędnych pytań

Instalator kopiujący i delta zachowują się zgodnie z `references/installer-contract.md`:
sam szuka gry, pyta o ścieżkę tylko gdy jej nie znajdzie, przy innej wersji gry
pyta `[T/n]` i ostrzega na pomarańczowo, pokazuje postęp, kończy zielonym/czerwonym
wynikiem i zapisuje log przy instalatorze. Nie dodawaj blokad, rollbacku, sum
payloadu ani dodatkowych pytań.

Paczka BepInEx używa tego samego instalatora (kopie, odinstalowanie), ale wersji gry
nie sprawdza — mod nie zależy od plików gry. Po instalacji w Bashu gracz dostaje
instrukcję ustawienia opcji uruchamiania dla Linuxa lub Protona. Gotowe teksty
do CZYTAJ_MNIE są w `references/czytaj-mnie.md`.

## 4. Sprawdź wydawany ZIP

Przed opublikowaniem testuj rozpakowany końcowy ZIP na kopii gry, nie na właściwej
grze. Instalator kopiujący/delta: instalacja → ponowna instalacja → inna wersja gry
(`n` i `T`) → odinstalowanie bez `GameFiles`; ścieżka ze spacjami i polskimi znakami.
Instalator kopiujący i BepInEx: także odinstalowanie plikiem `odinstaluj-spolszczenie-*` z folderu
gry po usunięciu rozpakowanej paczki.
BepInEx: instalacja → odinstalowanie na kopii gry z innym modem BepInEx, potem uruchomienie gry i log
loadera/pluginu. Brak PowerShell/Windows oznacza **niewykonane**, nie „działa”;
instalacja plików nie dowodzi działania spolszczenia w grze.

## 5. Zakończenie

CZYTAJ_MNIE: jeden szablon `templates/CZYTAJ_MNIE.txt` dla obu rodzajów paczki;
zasady i gotowe sformułowania pól w `references/czytaj-mnie.md` — przeczytaj przed
wypełnieniem. Budowa odrzuca plik z `{{`, bez stopki, bez sekcji
„Znane ograniczenia/decyzje” albo z Markdownem.

W `docs/PAKOWANIE.md`: komenda, źródło payloadu, wersja narzędzi,
ZIP/rozmiar, wykonane i niewykonane testy, ograniczenia oraz stan prawdziwej gry.

`docs/POSTEP.md` zapisuj w punktach określonych przez `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`).
Nie zapisuj nieudanej budowy jako wydania ani nie twórz fikcyjnego RC.
