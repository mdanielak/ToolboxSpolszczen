# Lekcja: Metroid Dread (Mercury Engine / SwitchRecomp)

## Gra, silnik i platforma
- **Gra:** Metroid Dread (wersja 2.1.0, Nintendo Switch / SwitchRecomp runtime dla Linux / Steam Deck)
- **Silnik:** Mercury Engine (własny silnik MercurySteam, C++ / RomFS)
- **Paczka:** Bezinwazyjny mod LayeredFS w `Metroid Dread_data/mods/` ładowany przez `load_order.txt`

## Tekst i formaty
- **Format:** MercurySteam Binary Text (`BTXT`, nagłówek `BTXT\x01\x00\x0a\x00`).
  - Rekordy: ciąg ASCII klucza zakończony `\0`, następnie ciąg UTF-16LE wartości zakończony `\0\0`.
  - Format podziału linii: `|` (nowa linia), `||` (nowy akapit).
  - Tagi kolorów: `{c0}`..`{c7}`.
  - Kody przycisków: glify silnika w zakresie mongolskim Unicode `0x1800`–`0x1841` (`᠀`=A, `᠁`=B, `᠂`=X, `᠃`=Y).
- **Pliki:** `romfs/system/localization/us_english.txt` (927 wpisów) oraz `credits.txt` (303 wpisy).

## Fonty
- **Renderer i formaty:**
  - `MFNT` (`occ_20.bfont`, `occ_32.bfont`, `occ_42.bfont`, `occ_52.bfont`).
  - `MUCT` (`occ_glyphtable.buct`, 325 wpisów).
  - `MTXT` (`occ_atlas.bctex`, 2048×1024, DXT5/BC3 z Nintendo Switch Block Swizzle).
- **Poprawka polskich glifów:**
  - Oryginalny font zawiera wyłącznie `ó/Ó`.
  - 18 polskich znaków (`ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ`) wygenerowano przy użyciu FreeType i `greedypacker` (Skyline) na bazie `LexendGiga-Bold.ttf`.
  - Konwersja atlasu PNG <-> BCTEX za pomocą `mtxttool.exe` (Wine / .NET).

## Dwa warianty sterowania (Nintendo vs Xbox Swap)
- **Nintendo Layout:** Klasyczny układ Nintendo (A=prawo, B=dół, X=góra, Y=lewo).
- **Xbox Swap Layout:** Zamiana `᠀` ↔ `᠁` oraz `᠂` ↔ `᠃` w promptach i samouczkach gameplayu, dedykowana pod kontrolery Steam Deck i Xbox.
- **Uwaga na menu w SwitchRecomp:** Wbudowana opcja `menu_buttons=swap` w Recomp przypisuje zatwierdzanie do dolnego przycisku (Xbox A), a zamykanie do prawego (Xbox B). Dlatego etykiety nawigacyjne menu (`GUI_A_ACCEPT`, `GUI_MAPMENU_LABEL_CLOSE`) NIE MOGĄ być odwracane — A musi zatwierdzać, a B zamykać.

## Pułapki silnika i kluczowe lekcje
1. **Sztywny limit 2 linii w banerach HUD (`CAVE_*`, `MAGMA_*`, `QUARANTINE_*`):**
   - Ramka komunikatów samouczka podczas eksploracji mieści bezwzględnie maksymalnie 2 wiersze tekstu po ok. 55–62 znaki.
   - Jeśli linia jest za długa lub brakuje jawnego podziału `|`, tekst zawija się do 3. linii i zostaje ucięty.
   - Wszystkie dłuższe komunikaty należy dzielić znakiem `|` na dwa równe wersy (do ~55 znaków każdy).
2. **Konflikt modów SwitchRecomp (`icon_pack_apply`):**
   - SwitchRecomp z opcją `button_icons=auto` ładuje mod `Switch to XBOX Layout` po wszystkich modach z `load_order.txt`.
   - Mod ten zawiera stary `textures/system/fonts/textures/occ_atlas.bctex`, który nadpisuje polski atlas i powoduje wyświetlanie losowych fragmentów tekstury („krzaczków”).
   - Rozwiązanie: wbudowanie ikon Xbox (`icons_xbox`, z zachowaniem `0x1800`–`0x1803` bez podwójnego swapa) oraz `nxcontrols.bctex` bezpośrednio w `Spolszczenie_Xbox_Swap` (`build/romfs_xbox/`) i usunięcie osobnego `Switch to XBOX Layout` (lub jego `occ_atlas.bctex`) na konsoli.

## Weryfikacja i stan
- **Review:** 4 rundy review (76 poprawek), `review_tools.py validate`: 1230 wierszy, 0 błędów.
- **Testy w grze (Steam Deck, zrzuty ekranu użytkownika):** potwierdzono działanie polskich znaków (po usunięciu konfliktu `occ_atlas.bctex` w `Switch to XBOX Layout`), poprawiono ucinanie banerów HUD i mapowanie A/B w menu; wariant z wbudowanym `nxcontrols.bctex` zbudowany (do weryfikacji na Decku).
