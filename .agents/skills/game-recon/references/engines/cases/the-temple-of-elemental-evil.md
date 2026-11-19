# The Temple of Elemental Evil — Troika Engine / TemplePlus, VFS Loose Files, fonty TIG (.fnt/.fntart)

Studio / seria: Troika Games / Atari. Silnik: Troika Engine (autorski silnik C++, znany z Arcanum i ToEE) + nowożytna nakładka TemplePlus (temple.exe 8.7MB, moduł ToEESteam).
Tekst: format MES (`{indeks}{tekst}`) oraz drzewa DLG (`.dlg`) w kodowaniu Windows-1250 (CP1250), końce linii CRLF.
Fonty: Troika Interface Graphics (TIG) bitmapy (.bmp + .fnt + .fntart) w 6 krojach (arial-10, arial-12, arial-bold-10, arial-bold-24, priory-12, scurlock-48).
Glosariusz: `../../../../glossary/references/the-temple-of-elemental-evil.md`.
Źródło: `ToEE_PolishTranslation` (oficjalne zasoby CD Projekt z 2003 roku uzupełnione o nowożytne rozszerzenia TemplePlus / Co8), 2026-11-16.
Stan: wydanie 1.0.0; pełny polski dubbing aktorski (4353 pliki .mp3), 186 dialogów, 269 mes, 25 filmów, zintegrowane lokalnie w grze i spakowane w ZIP (337 MB).

## VFS i nakładanie plików (Loose Files Override)
- Wersja Steam wykorzystuje moduł bazowy `ToEESteam_core.dat` oraz moduł przygody `ToEESteam.dat`.
- **Kolejność rejestracji VFS w TemplePlus (`ToEE-TPL.log`):**
  1. `ToEE1.dat` - `ToEE4.dat`, `tig.dat` (oraz `data/`),
  2. `tpldata/tplite.dat`,
  3. `Modules\ToEESteam_core.dat` (archiwum rdzenia modułu Steam!),
  4. `Modules\ToEESteam_core` (katalog luźnych plików modułu rdzenia),
  5. `overrides\*` (katalogi nadrzędnych nakładek, np. `overrides\polish\`),
  6. `Modules\ToEESteam.dat` i `Modules\ToEESteam` (moduł przygody).
- **Kluczowa lekcja VFS:** Ponieważ `ToEESteam_core.dat` jest rejestrowany **po** `data/`, zawarte w nim angielskie pliki interfejsu (`mes/MainMenu.mes`, `party_pool.mes`, `pc_creation.mes` itd.) nadpisują pliki wrzucone wyłącznie do `data/mes/`!
- Aby spolszczenie interfejsu i menu głównego działało poprawnie, pliki `.mes` i `.dlg` muszą znaleźć się w `modules/ToEESteam_core/` lub `overrides/polish/`!
- Nakładka TemplePlus wczytuje dodatki z katalogu `tpldata/` (`tpldata/tpmes/` oraz `tpldata/co8mes/`), które nadpisują ciągi w runtime — ich spolszczenie jest niezbędne, aby nowe atuty i opcje nie pozostały po angielsku.
- Całość spolszczenia działa w 100% bezinwazyjnie bez modyfikacji archiwów `.dat`.

## Tekst i kodowanie
- Wszystkie pliki tekstowe `.mes` oraz `.dlg` MUSZĄ być kodowane w **Windows-1250 (CP1250)**. Silnik operuje na 1-bajtowych znakach ANSI (kod bajtowy minus 0x21 jako indeks tablicy glifów). Zastosowanie UTF-8 skutkuje podwójnymi znakami / krzakami.
- Wewnętrzne tagi silnika: tyldy `~Hasło~[TAG_NAZWA]` służą do hiperłączy w pomocy gry (`help.tab`). Tagi muszą pozostać nienaruszone, a tekst wewnątrz tyld powinien odpowiadać wpisom w bazie wiedzy (np. `~Odskok~[TAG_CLASS_FEATURES_EVASION]`, a nie `Unik`).

## Fonty (TIG Engine)
- Plik `.fnt` zawiera 24-bajtowy nagłówek z polem `num_chars`. Oryginał angielski miał 188 znaków (indeksy do 220), przez co małe litery polskie (230-243) były obcinane. Wersja polska CD Projekt rozszerza tablicę do 223 znaków (do 255), pokrywając pełną stronę kodową CP1250.
- Funkcja renderowania w `temple.dll` (`0x101e9250`) dynamicznie alokuje pamięć na podstawie `num_chars`, dzięki czemu powiększone atlasy `.fntart` działają od razu bez modyfikacji kodu binarnego.
- Biblioteka TIG (`tig.dat`) szuka fontu pod ścieżką `art/arial-10/`, podczas gdy pliki gry pod `art/interface/FONTS/ARIAL/arial-10/`. Należy zapewnić kopię w obu miejscach.

## Pakowanie
- Silnik nie jest Unity, więc preferowany jest instalator kopiujący `templates/copy-installer/`.
- Wykrywanie gry: `markers`: `["temple.exe", "temple.dll", "tio.dll"]`.
- `version_check`: `["temple.dll", "temple.exe"]`.
