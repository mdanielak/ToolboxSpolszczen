# Gra Ren'Py #2 — Ren'Py 8.3.7, korekta maszynowego PL z .rpyc, luźne tl/*.rpy + instalator kopiujący

Studio / seria: — (tytuł pominięty).
Silnik: Ren'Py 8.3.7, Windows; `game/archive.rpa` ~9 GB (skrypty i języki w środku), gra spoza Steam.
Tekst: wbudowane maszynowe `tl/<polski>/*.rpyc` (10 plików) — ~13 300 łańcuchów (12 000 dialogów + 1300 UI).
Fonty: TTF z `gui/` wymuszany dla PL przez `force_choice_font()`; braków nie stwierdzono. Glosariusz: brak.
Źródło: projekt lokalny (`docs/ANALIZA.md`, `PAKOWANIE.md`), 2026-11-01. Stan: 1.0-rc1 (testy instalatora na kopiach; runtime NIEPOTWIERDZONE).

## Diagnoza istniejącego tłumaczenia maszynowego (typowe klasy błędów)
- **Rodzaj mówcy:** bohaterka i jej myśli w formach męskich — sprawdzaj ID postaci (`ele`, `inn` itp.).
- **Nazwy własne przetłumaczone jak słowa** (imię-rzeczownik → zwykłe słowo; nazwy statystyk w UI).
- Kalki („pozwól mi pomyśleć”, „brzmi jak”), błędy sensu, ceny `$210` → `210 $`.
- Niespójna terminologia i typografia (`...` vs `…`, ` - ` vs ` – `, „Cię/Twój” w środku zdania).

## Metoda
- Pary EN↔PL odzyskane z AST `.rpyc` (bez uruchamiania gry); poprawki partiami z review.
- **Luźne `game/tl/<język>/*.rpy` + `.rpyc` mają pierwszeństwo przed `archive.rpa`** — archiwum zostaje
  nietknięte, odinstalowanie = usunięcie plików. `.rpyc` kompilowane narzędziem gry (patrz `gra-renpy-1.md`).
- Paczka: szablon `copy-installer` (20 plików `.rpy`+`.rpyc`); bez AppID — rozpoznanie gry po znacznikach
  (EXE + `game/archive.rpa`).
- Mody rozgrywki (np. bonus startowy przez `config.start_callbacks`) trzymaj osobno — nie są tłumaczeniem.
