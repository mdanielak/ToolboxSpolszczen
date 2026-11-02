# Gra Flash (SWF) #1 — Flash / ActionScript 2 (AVM1), SWF + FFDec, fonty osadzone w SWF, runtime Ruffle

Studio / seria: — (tytuł pominięty).
Silnik: Adobe Flash, ActionScript 2 / AVM1 (brak tagów `DoABC`), SWF CWS (zlib) wersje 15–17, kilka plików SWF (gra, zakończenia, galerie).
Tekst: tablica rekordów dialogu w AS2 + pola `DefineEditText`/`DefineText` + literały AS2 (~3640 jednostek).
Fonty: osadzone w SWF (DefineFont), podmieniane na wersje PL przed importem tekstu. Glosariusz: brak.
Źródło: projekt lokalny użytkownika, 2026-11-01. Stan: RC1 spakowane; test uruchomienia wykonuje użytkownik (NIEPOTWIERDZONE).

## Narzędzia i metoda
- **FFDec (JPEXS) 26.4.0 CLI:** `-export script,text`; import na kopii SWF przez `-importScript` / `-importText`.
  Walidacja: eksport → import → ponowny eksport i porównanie liczników/ID.
- Runtime: **Ruffle 0.7.1** (AVM1) jako domyślny, Adobe Flash Projector 32 jako opcjonalny fallback;
  dystrybucja = przenośny folder z launcherem + SWF-y PL (pełne pliki, bez instalatora).
- Stare uruchamianie przez `flashplayer_*_sa` / strony HTML z wtyczką Flash jest martwe — trzeba dostarczyć runtime.

## Tekst — pułapki formatu
- Dialog jako ciąg `id/frame/kind/speaker/textA/textB/…` dzielony po `/` → **tekst PL nie może zawierać `/`**.
- Wiele rekordów `DefineEditText` w jednym pliku eksportu rozdziela dokładnie
  `\r\n--- RECORDSEPARATOR ---\r\n` (CRLF wymagany przy imporcie).
- Literały AS2 sklejane z wyrażeniami → szablon z `{0}`, `{1}`; `\n` to escape w literale.
- Encje HTML (`&apos;`) w części pól — zachować 1:1. Sprawdź szerokości pól `DefineText` po zmianie.
- Tekst wypalony w bitmapach (tła, galerie) poza zakresem importu.

## Fonty
- **FFDec przycina importowany tekst do glifów fontu tagu** (`SEVERE: Selected source font does not contain
  character`) → najpierw podmień fonty, potem importuj tekst (kolejność w skrypcie budowy).
- Zamienniki PL budowane z konturów tego samego kroju (pełne ASCII, 18 liter PL, „ ” – — … • ’);
  font z 16 glifami (tylko kilka liter tytułu) zastąpiony podobnym krojem display z kompletem PL.
- Weryfikacja zrzutami z Ruffle i testowym SWF z „Zażółć gęślą jaźń” bez ostrzeżeń o brakach.
