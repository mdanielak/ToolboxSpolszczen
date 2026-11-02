# Gra Ren'Py #3 — Ren'Py 8.3.7, przekład od zera (AST + tl/polish), filtr napisów UI, mod startowy

Studio / seria: — (tytuł pominięty).
Silnik: Ren'Py 8.3.7.25031702, Windows (+ `.app` macOS); `game/archive.rpa` RPA-3.0 ~7,4 GB, 14 `.rpyc`, brak luźnych `.rpy` i brak wbudowanego `tl/`.
Tekst: 6102 dialogi (`Say`), 719 unikalnych stringów menu/`_()`, 214 literałów UI bez `_()` (HUD, mapa, galeria), 312 łańcuchów silnika `renpy/common`.
Fonty: Rajdhani Medium/Light z `gui/` mają pełne ąćęłńóśźż oraz „ ” – …; bez pracy nad fontem. Glosariusz: nie tworzono (przypadek bez tytułu).
Źródło: projekt lokalny (`docs/ANALIZA.md`, `EKSTRAKCJA.md`, `PAKOWANIE.md`), 2026-11-02. Stan: 0.1.0-rc1; testy instalatora na atrapie kopii; runtime NIEPOTWIERDZONE.

## Metoda
- ID dialogów odtworzone jak silnik: `md5(block.get_code() + "\r\n")[:8]` przez `renpy.translation.Restructurer` na oryginalnych `.rpyc`; generowane `translate polish <id>:` w luźnych `game/tl/polish/zz_*.rpy` (pierwszeństwo przed RPA).
- Menu/`_()` → jeden `translate polish strings:`; silnik → wygenerowany `common.rpy`. Literały UI bez `_()` → monkeypatch `renpy.text.text.Text.__init__` mapujący EN→PL tylko dla języka PL (`zz_*_pl_ui.rpy`).
- Nazwy wyświetlane postaci nadpisane w `init 999` (`Character.name`) osobno od tłumaczenia; język wymuszony `define config.language = "polish"`.
- Kompilacja i lint narzędziem gry: `<gra>/lib/py3-windows-x86_64/python.exe <Gra>.py <katalog> compile|lint`. Lint: „The polish translation contains 6,102 dialogue blocks”, brak orphan.
- Paczka: `copy-installer`; znaczniki `EXE` + `game/archive.rpa`, `version_check` = EXE + `game/script_version.txt` (mały, stabilny plik wersji silnika).
- Header: key art i osobna warstwa logo wyciągnięte z własnego `archive.rpa` (`gui/main_menu.webp` + `gui_overlay_main_menu.webp`), złożone Pillow; brak sensownych wyników wyszukiwania web.

## Pułapki i poprawki
- **Duplikat tłumaczenia silnika:** 8 stringów występuje i w `common.rpy` (`old "…"`), i w `strings`; kompilacja przerywa `A translation for "X" already exists`. Poprawka: pomiń duplikaty w bloku strings i patchuj `common.rpy` z fallbackiem po tekście `old`, nie po numerze klucza.
- **Płeć mówcy:** przy przekładzie od zera masowo pojawiają się formy męskie u bohaterek. Mapa płci z `data.rpyc` (`define <var> = Character(..., who=...)` + imię) pozwala na automatyczny przegląd 7303 wierszy; znaleziono 76 błędów („uśpiłem”, „chciałbym”, „byłam”). Sprawdzaj narratora osobno (rodzaj zależny od języka).
- `get_code()` nie działa dla `Define` („Not Implemented”) — czytaj `s.code.source` i `s.varname`.
- **Mod startowy:** `config.start_callbacks` uruchamiają się po `renpy.execute_default_statement(True)`, więc modyfikacja domyślnych statystyk działa; ścieżka `load` ich nie uruchamia, a powrót do menu (`full_restart`) tak — zabezpiecz replay przez `getattr(store, "_in_replay", None)`.
- Bonus startowy trzymaj w osobnym pliku `zz_*_mod.rpy[c]`, poza tłumaczeniem; sprawdź w kodzie gry, czy zmienna istnieje (brak systemu waluty = nie da się dodać „kasy”).

## Ograniczenia
- Brak źródeł `.rpy`; import wyłącznie przez kompilację wygenerowanych `translate`.
- Nie uruchamiano gry (zasada projektu) — polski w UI i bonus NIEPOTWIERDZONE.
- Instalator nie usuwa pustego katalogu `game/tl/polish` po odinstalowaniu.
