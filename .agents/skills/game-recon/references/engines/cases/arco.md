# Arco

Build: Steam app 2366970, Windows x64, wersja 2025.08.11-01-PC (`arco.exe` 655 939 158 B,
SHA-256 `bd7415a8c9b77e0a1403b769c47467b31e66b9d8f7fc7047d3204d890e5ea057`).
Silnik: **LÖVE 11.4, build fused** — stub PE 22 528 B + archiwum ZIP od offsetu 22 528
(5 864 wpisów, metody 8 i 0, bez ZIP64, bez data descriptorów). Obok exe: `love.dll`,
`lua51.dll`, `luasteam.dll`, `SDL2.dll`, `OpenAL32.dll`, `mpg123.dll`, `msvcp120.dll`,
`msvcr120.dll`, `steam_api64.dll`. Uruchomienie `arco.exe <katalog>` nie podmienia gry —
fused build zawsze montuje dołączone archiwum.

Tekst: `locale/translations.csv` to w rzeczywistości TSV (14 kolumn: location, kontekst,
en, es, es-l, fr, de, zh-s, zh-t, ru, kr, jp, br, **pl**), 11 462 wierszy, 9 888
unikalnych EN. Kolumna `pl` istniała i była pusta. Włączanie języka: `locale/init.lua`
(`DEFAULT_LOCALE`, `LOCALE_OPTIONS()` z zakomentowanym `-- "pl",`), nazwa w `locale/meta.csv`.
Dialoki w `src/journey_dialogue/dialogues/*.lua` **nie** wołają `TS()` — tłumaczenie
odbywa się w `src/entities/ui/dialogue_bubble.lua` (`TS(s:dedent()):trim()`), więc liczba
wywołań `TS()` w kodzie nie mierzy pokrycia; źródłem prawdy jest tabela.
`locale/<utwór>.<kod>.srt` = napisy 4 piosenek (fallback EN).

Eksport/import: własne `tools/arcozip.py` (parser EOCD/CD/LFH + `rebuild()`) przebudowuje
archiwum w exe — stub bez zmian, niezmienione wpisy kopiowane bajtowo, podmieniane
kompresowane `zlib`, dopisywane nowe wpisy przez `additions=`. Kotwica poprawności:
`rebuild(arc, {})` musi dać bajt w bajt oryginał (tu SHA-256 jak wyżej). Wydanie:
instalator delta w PowerShell + C# `Add-Type` (bez .NET SDK), patch ~3 s na 655 MB,
backup `arco.exe.pl-backup`, `-Uninstall` przywraca oryginał.

Fonty: `assets/fonts/grenze/Grenze-Bold.ttf` (663 glify) i `assets/fonts/Silver.ttf`
(13 580) mają pełne PL i polskie cudzysłowy/mydśniki — korekta niepotrzebna. `font_map`
(`src/display.lua:231`) mapuje tylko ru/zh-s/jp; brak wpisu = `default`, więc nowy język
dziedziczy właściwe fonty.

Sprawdzone pułapki:
- EOCD ma dwa liczniki wpisów (offset 8 „na dysku” i 10 „w archiwum”). Po dodaniu wpisów
  trzeba zwiększyć **oba**; PHYSFS odrzuca niespójne archiwum **bez komunikatu** — gra
  startuje jako `love` „NO GAME”, proces ~80 MB zamiast ~1,2 GB.
- Offsety lokalne w katalogu centralnym są zip-relative (pierwszy wpis = 0); `fileLen -
  cdSize - cdOff` = rozmiar stuba (tu 22 528).
- Gra wymaga działającego Steama; do testów `steam_appid.txt` z `2366970` w katalogu exe.
  Dwie instancje naraz dają mylące „NO GAME”. Język startowy bierze z zapisu
  (`%APPDATA%\arco\save\global.sav`, `locale_id`) i ze Steama, więc świeży start bez
  zapisu jest potrzebny do sprawdzenia `DEFAULT_LOCALE`.
- „Nowa gra” nadpisuje `alpha_save/1-auto.sav` — testy tylko na kopii zapisu.
- Pułapki audytu kontekstu i płci (LLM):
  - Postacie drugoplanowe bez wykładników płci w EN (np. *„like I said”*, *„I won!”*, *„I'd rather not”*) modele domyślnie tłumaczą w rodzaju męskim, ignorując płeć mówcy z kodu (np. Chio, Aabroo, Tozi, Tuxán Citizen 2, Łowczyni).
  - W scenach dialogowych rodzeństwa/towarzyszy (np. Afur i Chio) pytania w 2. osobie (*„Didn't you sleep?”*, *„Have you gone mad?!”*) wymagają formy właściwej dla adresata (*„Nie spałaś?”*, *„Oszalałaś?!”*).
  - Błędne metadane silnika: w `dialogue_config.lua` Kaax miał omyłkowo `gender = "She"`, lecz w narracji i dialogach jest jednoznacznie siostrzeńcem (*nephew* / *Lord Two Skies* / *He*). Zawsze weryfikuj faktyczny kontekst sceny przed zmianą rodzaju.

Runtime POTWIERDZONE (2026-11-02): tytuł PL, Opcje PL z „Język → Polski (Polish)”,
karta lokacji „Obozowisko / Karawana pielgrzymia Iyo”, dymki PL („Dawno temu żył sobie
chłopiec.”). Stan: 9 893/9 893 jednostek, 358 285 znaków, 4 pliki `.pl.srt`, 251 nałożonych poprawek (Runda 1 + Runda 2). Wydanie: wersja 1.1 (`Arco_PL_1.1.zip`).
