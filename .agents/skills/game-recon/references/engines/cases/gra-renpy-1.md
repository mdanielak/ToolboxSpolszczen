# Gra Ren'Py #1 — Ren'Py 8.3.7, wbudowane tłumaczenie PL w archive.rpa (tylko .rpyc), dopisanie do RPA bez przepakowania

Studio / seria: — (tytuł pominięty).
Silnik: Ren'Py 8.3.7 (`script_version.txt` = (8, 3, 7)), Windows; `game/archive.rpa` ~11 GB (RPA-3.0) z DLC.
Tekst: wbudowane `tl/polish/*.rpyc` (maszynowe) — ~13 000 łańcuchów (dialogi `translate polish <id>` + `strings:`).
Fonty: TTF gry z pełnym PL i typografią „ ” – … — bez pracy nad fontem. Glosariusz: brak.
Źródło: projekt lokalny (lokalne `docs/ENGINE-CASE.md`, `ANALIZA.md`), 2026-10-31. Stan: przekład/korekta ukończone, lint czysty.

## Tekst
- Tłumaczenia leżą w archiwum jako **skompilowane** `.rpyc`, bez źródeł `.rpy` → tekst odzyskuje się
  z AST (`renpy.ast` z `.rpyc`), bez uruchamiania gry.
- RPA-3.0: nagłówek `RPA-3.0 <offset> <key>`, indeks pickle + zlib, offsety/długości XOR z kluczem.
- Puste `""` w oryginale (u nas >2000) to celowe pauzy autora — nie uzupełniać.
- Mówca bywa błędnie przypisany (kwestia postaci oznaczona jako narracja) — tłumacz wg treści,
  unikaj form rodzajowych, gdy mówcy nie da się ustalić.
- Inne języki w archiwum mają własne osierocone wpisy — defekty oryginału.

## Instalacja bez przepakowania archiwum
- Nowe `.rpyc` + nowy indeks **dopisane na końcu RPA**, potem podmiana tylko 29-bajtowego nagłówka
  (offset ma stałą szerokość — plik się nie przesuwa). Weryfikacja: odczyt indeksu i porównanie bajtów.
- Kopia zapasowa: nagłówek + stary indeks (~100 kB), nie całe archiwum.
- Alternatywa: luźne `game/tl/<język>/*.rpy` mają pierwszeństwo przed archiwum (patrz `gra-renpy-2.md`).

## Kompilacja i kontrola
- `<gra>\lib\py3-windows-x86_64\python.exe <gra>\<Gra>.py <katalog> compile` — kompiluje `.rpy`
  z `<katalog>/game`; katalog roboczy poza drzewem gry, jeśli gra jest tylko do odczytu.
- `<Gra>.py <gra> lint` (wyjście na stdout — przekieruj do pliku): „The polish translation contains N
  dialogue blocks” = szybka kontrola kompletności; sekcja „Orphan Translations” = 0 dla PL.

## Pułapki środowiska agenta (Windows, sandbox)
- Zapis tylko tam, gdzie ACL ma wpis SID pakietu `S-1-4-…` — katalog gry go nie miał → `PermissionError`.
  Diagnoza: `icacls` katalogu roboczego vs gry.
- `subprocess.run(capture_output=True)` w piaskownicy → `WinError 5` (zakaz potoków); przekieruj do pliku.
