# renpy

Rozpoznanie: renpy/, game/, .rpa/.rpyc. Preferuj wbudowany mechanizm tl/polish i translate. Tłumacz również screeny, menu i stringi UI. Zachowaj [interpolację], tagi {b}, instrukcje i ID bloków. Sprawdź gui fonty oraz fonty dla dialogów; kod i dialogi często dzielą jeden plik.

## Przypadki (indeks: `cases/INDEX.md`)
- `cases/gra-renpy-1.md` — tl `.rpyc` w RPA; dopisanie do archiwum bez przepakowania; lint.
- `cases/gra-renpy-2.md` — luźne `tl/*.rpy` nad RPA; korekta tłumaczenia maszynowego.
- `cases/gra-renpy-3.md` — przekład od zera: ID z Restructurera, duplikaty stringów silnika, filtr literałów UI, płeć mówcy z `data.rpyc`, mod `config.start_callbacks`.
