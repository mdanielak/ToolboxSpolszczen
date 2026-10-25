---
name: package
description: Unity preferuje portable BepInEx, inne silniki instalator delta; plan awaryjny dla gier niezgodnych.
---

# package

Wynik: wersjonowany folder i ZIP, źródła budowy oraz krótki zapis rzeczywistych
sprawdzeń. Wspólne zasady zgód i pracy określa `.agents/workflow.md` (lub `.codex/workflow.md`).
Ścieżki poniżej są względem tego skilla.

## 1. Wejście

Przeczytaj `ANALIZA.md`, istniejące `docs/POSTEP.md`, `docs/PAKOWANIE.md`, generator
oraz instrukcję ostatniego wydania. Zachowaj poprawki użytkownika i sprawny układ
projektu. Przy zmianie samego instalatora wykorzystaj **ten sam sprawdzony
payload**, bez ponownego tłumaczenia/importu.

Ustal tytuł, stały slug, wersję, platformy, AppID, znaczniki gry, procesy, pliki
integracji, slot językowy i zakres. Windows pod Protonem nie jest natywnym Linux;
nie mieszaj ich zasobów. Nie dołączaj całej gry, backupów, zapisów ani niepotrzebnych oryginalnych assetów. Projekty pracują na podstawie uzyskanych zgód; nie zatrzymuj budowy na ponownej kontroli licencji i nie dołączaj odrębnego audytu. Przy dystrybucji zachowaj wymagane informacje o komponentach zewnętrznych i zakres udzielonych uprawnień (w szczególności dla binarnych fontów).

Załaduj `game-header-pl`: istniejące grafiki zachowaj, brak grafiki nie blokuje
ZIP. Headery zostają w projektowym `package/`, obok materiałów do publikacji,
nie w payloadzie gry.

## 2. Dobór formatu — reguła domyślna

**Unity → BepInEx portable, jeżeli technicznie wykonalne.** Przeczytaj `references/bepinex-portable.md`. Rozpoznaj Mono/IL2CPP, architekturę, platformę (Windows Steam/GOG; Linux native; Windows pod Protonem) i wersję loadera. Buduj **nakładkę ZIP do katalogu gry**: odpowiednie pliki startowe BepInEx, `BepInEx/plugins/` z pluginem/zasobami PL, potrzebna konfiguracja, instrukcja i wymagane NOTICE. Nie wymaga od gracza Pythona ani instalacji systemowej. Nie pakuj EXE ani bazowych plików gry. Nie udawaj, że sam BepInEx zamieni już podmienione assets w plugin: jeśli jest potrzebny hook runtime, przygotuj i sprawdź działający plugin. Agent jest wykonawcą także kodu: samodzielnie analizuje grę, pisze projekt źródłowy C# i hooki, dobiera referencje, kompiluje DLL i testuje zachowanie spolszczenia. Brak przygotowanego pluginu nie jest powodem, by prosić użytkownika o napisanie go. Pełny obowiązkowy przebieg opisuje `references/bepinex-plugin-development.md`; wczytaj go PRZED użyciem generatora ZIP. Jeśli wybrany build Unity nie obsługuje stabilnie BepInEx, mimo konkretnych prób nie da się uzyskać bezpiecznego hooka albo wymagana jest wymiana zasobu przed startem, udokumentuj ograniczenie i przejdź do delty lub sprawdzonego instalatora kopiującego.

Gotowy skrypt `templates/bepinex-portable/build.py` wyłącznie składa ZIP z odpowiedniego wydania BepInEx i DLL **uprzednio napisanej i skompilowanej przez agenta**. Brak kompilacji w skrypcie nie jest zwolnieniem agenta z napisania pluginu. Skrypt nie zgaduje wersji ani niczego nie pobiera. Własny AssetBundle PL (np. TMP/font), tworzony i ładowany przez plugin, można dołączyć jawnie przez `--allow-pl-bundles`, ale tylko spod `<NazwaModa>/assets/` z DLL w `<NazwaModa>/`. Oryginalne zasoby gry nadal są zabronione. Sprawdzaj kolizje nazw Windows i ochronę istniejących `.zip.part`. Przygotuj oba wejścia lokalnie, a następnie użyj:

```sh
python3 package/installer/build.py --bepinex work/BepInEx-runtime \
  --plugin work/BepInEx-plugin --title "Tytuł Gry" \
  --platform win-x64-mono --output package/dist/TytulGry_PL_RC1.zip
```

Najpierw skopiuj skrypt z `templates/bepinex-portable/build.py` do `package/installer/build.py` (nie nadpisuj istniejącego generatora bez potrzeby). Opcje platformy i testy są w `references/bepinex-portable.md`. Runtime pobierz z oficjalnego źródła adekwatnego do wersji Unity, jeżeli go potrzebujesz; nie mieszaj wariantów.

**Silnik inny niż Unity → instalator delta jako domyślna metoda.** Przeczytaj `references/deltas.md` i `references/installer-contract.md`. Zbuduj patche na **oryginalnych, potwierdzonych plikach**, ze sprawdzeniem kompletności i końcowych wyników. Dla plików identycznych w całości lub technicznie niedających się odtworzyć deltą wolno użyć fallbacku na pełne pliki, **po ocenie** i z opisem powodu. Nie wyciągaj wniosku „delta działa na każdym buildzie”: niezgodne źródła mają otrzymać konkretny błąd. Gracz nie instaluje Pythona/Go. Instalator ma logować kolejno pliki i wynik, tworzyć backupy, umożliwiać ponowną instalację i odinstalowanie.

**Fallback kopiujący (nie domyślny):** `templates/copy-installer/` + `references/installer-contract.md`. Użyj gdy BepInEx/delta są technicznie nieadekwatne albo istniejący sprawdzony instalator jest bezpieczniejszy. Zapisz decyzję w `docs/PAKOWANIE.md`.

**Gdy użytkownik chce przepisać gotowe spolszczenie Unity z instalatora delta na BepInEx**, wykonaj `../migrate-bepinex/SKILL.md` oraz `references/bepinex-plugin-development.md`. Nie wykorzystuj powyższej uwagi o zachowaniu starej metody jako pretekstu do odmowy podjęcia migracji. Zachowaj stare, działające wydanie jako bezpieczny fallback i buduj nowe obok; raportuj realną niewykonalność dopiero po analizie i próbach. Przy innych istniejących projektach zachowaj obecną, działającą metodę, jeśli migracja grozi regresją; nowe domyślne preferencje stosuj przy nowych projektach i świadomych przebudowach wydania. Nagłówki pozostają obok paczki, nie w payloadzie. Generator BepInEx i generator delta to różne workflow; nie uruchamiaj budowy copy-installer dla ZIP-a BepInEx.

## 3. Obsługa bez zbędnych pytań

**Ta sekcja dotyczy instalatorów delta i kopiujących, a nie nakładki portable BepInEx.** Dla BepInEx przygotuj instrukcję rozpakowania i selektywnego cofnięcia; nie twierdź, że ZIP wykonuje backupy, nadpisuje automatycznie lub ma automatyczny uninstaller.

Jedna wykryta gra → backup, nadpisanie, kontrola i wynik. Nie pytaj o zamknięcie
gry ani o wersję spolszczenia. Wykryty proces blokuje zapis bez zabijania gry.
Brak/wiele katalogów → konkretny komunikat z argumentem ręcznej ścieżki, nie wybór
na chybił trafił. Pełne pliki nadpisują także nieznany zastany stan, po backupie;
zgodności z dowolnym buildem gry nie obiecuj. Uszkodzona paczka nadal jest błędem.

Etapy i licznik na ekranie i w logu; dla każdego pliku „Instaluję: …”, po kontroli
„Zainstalowano: …” (identyczny plik: „Bez zmian”). Log od początku, na końcu wyraźny zielony sukces albo
czerwony błąd (sam tekst wystarcza bez kolorów), ścieżka logu i prawdziwy kod wyjścia.
Pierwszy backup to **stan zastany**, nie zawsze oryginał. Kolejne operacje zachowują
kopie do cofania. Odinstalowanie nie usuwa obcych późniejszych zmian ani zapisów gry.

## 4. Sprawdź wydawany ZIP

Przed opublikowaniem testuj rozpakowany końcowy ZIP na sztucznym/tymczasowym drzewie,
nie na właściwej grze. Dla BepInEx sprawdź manifest, strukturę nakładki i zgodność plików, a następnie osobno uruchom grę i skontroluj log loadera/pluginu. Dla instalatora delta lub kopiującego wystarczy mały skrypt i log:

- składnia i uruchomienie na dostępnych platformach; kody błędu także przez wrappery;
- instalacja → ponowienie → inna wersja/nieznany plik → odinstalowanie;
- ścieżki ze spacjami i PL, plik dodany przez mod, zmieniona lista plików wydania;
- brak/uszkodzony/dodatkowy payload, dowiązania, uszkodzony backup, blokada;
- błąd podczas podmian i sprawdzone cofnięcie; brak fałszywego sukcesu, log także błędu;
- wykrywanie Steam na kontrolowanych danych: dodatkowa biblioteka, inny installdir,
  zero/jedna/wiele instalacji; bez odczytu/zapisu prawdziwej gry.

Porównaj wszystkie wyniki i pierwsze kopie. Brak PowerShell/Windows oznacza
**niewykonane**, nie „działa”. Linux nie dowodzi Windows, symulacja nie dowodzi
Steam Deck/Flatpak, instalacja plików nie dowodzi działania gry. Nie obiecuj
odporności na utratę zasilania na podstawie próby błędu zapisu.

## 5. Zakończenie

CZYTAJ_MNIE: krótki opis i zakres, prawdziwy status, Windows, Linux/Deck,
odinstalowanie (w portable: instrukcja przywrócenia stanu), backupy jeśli są stosowane i istotne ograniczenia. Zachowaj prostotę Beacon Pines /
Crypt Custodian. W `docs/PAKOWANIE.md`: komenda, źródło payloadu, wersja narzędzi,
ZIP/rozmiar, wykonane i niewykonane testy, ograniczenia oraz stan prawdziwej gry.

`docs/POSTEP.md` zapisuj w punktach określonych przez `.agents/workflow.md` (lub `.codex/workflow.md`).
Nie zapisuj nieudanej budowy jako wydania ani nie twórz fikcyjnego RC.
