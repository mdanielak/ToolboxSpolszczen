# Axiom Verge — MonoGame/FNA (XNB), tekst w ZIP w .NET EXE

Build: Axiom Verge 1.59, Steam AppID 332200 (buildid 19558419). Praca offline na Linux
natywnym (FNA/MonoKickstart). Runtime w grze potwierdzony screenami użytkownika (menu,
polskie znaki, font); pełne przejście fabularne NIEPOTWIERDZONE end-to-end.

## Silnik (dowody)
MonoGame/FNA, aplikacja .NET Framework v4.0 na Mono. Dowody: FNA.dll, FNA3D.dll,
MojoShader.dll, MonoGameJoystick.cfg, AxiomVerge.exe.config (supportedRuntime v4.0),
lib64/libmono-2.0.so. Launcher Linux = MonoKickstart (flibitijibibo), ładuje assembly
o tej samej nazwie bazowej = AxiomVerge.exe. NIE Unity → pakowanie: instalator kopiujący/delta.

## Gdzie jest tekst (nietypowe!)
Tekst gracza NIE leży luzem na dysku. Jest w XML-ach spakowanych w **ZIP osadzony jako
pierwszy manifest resource w AxiomVerge.exe** (.NET resources). Odczyt statyczny parserem
PE/CLR (stdlib struct+zipfile), bez uruchamiania gry. Parser: e_lfanew@0x3c; PE32 magic
0x10b; NumberOfRvaAndSizes@opt+92; CLR dir idx 14; CLR off+8 metadata, off+24 resources.
Pierwszy zasób = 4B length (LE) + strumień PK (zip, 234 wpisy). Katalog Text/ zawiera
per-język: UI/Dialogue/Notes/Intro/Dream/Ending/Items/Messages/Credits_<Lang>.xml.
8 języków (En/Fr/De/It/Ja/Pt/Ru/Es), BRAK Polish. Gra ładuje plik po NAZWIE, nie po
tagu <mLanguage> (UI_Russian ma mLanguage=English a treść cyrylica).
Format: UTF-8 XML. <THTextEntry mKey="K">tekst</THTextEntry>; dla cutscene
THCutsceneXML > THCutsceneData > THCutsceneEvent > THCutscenePage.

## Sprawdzona metoda eksport/import
- Podmiana JEDNEGO slotu językowego (tu: Italian) na polski. Tłumaczymy komplet
  Text/*_Italian.xml + etykieta OPTIONS_ITALIAN -> "Polski". Gracz wybiera w Opcjach.
- repack: przepisz ZIP (max deflate), wstaw do slotu zasobu, **dopełnij zerami do
  oryginalnej długości slotu** → układ PE BAJTOWO zachowany, bez przeliczania nagłówków.
  Payload PL < oryginał (zapas ~18KB). Rozmiar EXE identyczny.
- Cutscene (dużo markup sprite/timing): tłumaczyć TYLKO treść THCutscenePage przez
  string-replace na kopii EN (count-aware dla duplikatów). THTextEntry pliki pisane ręcznie.

## Font (kluczowa pułapka)
Menu rysuje klasa THFont: bitmapa Font.xnb/Font6x6.xnb (XNB Texture2D, 16x16 komórek,
kształt w kanale ALPHA, RGB biały) + Encoding **CP437**. CP437 nie ma polskich liter
→ "JĘZYK" renderuje się jako "JEZYK". Dyspozytor czcionek wg języka: lang 6(Ru)->Unicode
SpriteFont, 7(Jp)->CJK, ELSE->CP437 (stąd polski w slocie It = CP437).
NIEUDANE próby: (a) przekierować gettery na mUnicodeFont16x16=Moire16 SpriteFont -
za duży, napisy nachodzą; (b) na mUnicodeFont8x8=LucidaConsole - nierówny render / złe
wyrównanie przy graftcie glifów. ODRZUCONE.
SPRAWDZONA POPRAWKA (zachowuje oryginalny font menu):
1. Patch IL: Encoding.GetEncoding(437)->(1250) w THFont.ctor @fileoff 0x74c61
   (ldc.i4: b5 01 00 00 -> e2 04 00 00). 4 bajty, bez zmiany rozmiaru. CP1250 jest w
   DOŁĄCZONYM I18N.West.dll (zweryfikowane: CP1250/ENCwindows_1250) - nie trzeba nic dokładać.
   Jedna ctor wspólna dla Font8x8 i Font6x6.
2. Dorysuj 18 polskich glifów do Font.xnb i Font6x6.xnb w komórkach wg bajtu CP1250
   (col=byte%16, row=byte//16), kanał alpha. Komponuj z liter bazowych tego samego fontu
   + diakryt. W 8x8 WIELKIE litery wypełniają wysokość → dla acute/dot ściśnij literę do
   rzędów 1-6 (dół=baseline, rząd 0 wolny na znak), inaczej Ź==Ż nierozróżnialne; ogonek
   (Ę,Ą) w rzędzie 7; małe litery mają wolne rzędy 0-1. ASCII 0x20-0x7E zostaw NIETKNIĘTE
   (0 zmian - weryfikuj). KOSZT: inne języki łacińskie tracą akcenty Latin-1 (nieistotne dla PL).

## Dekoder XNB
XNB v5 platforma 'w', flaga 0x81 = HiDef+LZX. Dekompresja: czysty-Python port LZX z
MonoGame (okno 16-bit, bloki: 0xFF->ramka 16-bit, else ramka 0x8000). libmspack NIE
eksportuje lzxd_* (tylko CAB API) - nie da się użyć. Zdekompresowany strumień = pełna
długość z nagłówka (NIE -14). SpriteFont: char map jako pojedyncze bajty UTF-8 (ASCII=1B).
Zapis XNB jako NIESKOMPRESOWANY (flaga 0x00, nagłówek 10B + body) - FNA czyta.

## Platformy / pakowanie
Payload = 3 pliki (AxiomVerge.exe + Font.xnb + Font6x6.xnb, ~2.5MB). Delta nieopłacalna
(EXE mocno przebudowany) → copy-installer z pełnymi plikami (wzorzec Beacon Pines).
Markery: AxiomVerge.exe + FNA.dll. Procesy: AxiomVerge.exe/AxiomVerge/AxiomVerge.bin.x86_64.
Testy sandbox /tmp: install/reinstall(Bez zmian)/uninstall(restore) OK na Linux.
Windows PS1/BAT NIEWYKONANE (brak Windows). Uwaga: aktualizacja Steam może przywrócić
oryginalny EXE → ponowna instalacja.

## Narzędzia (wersje)
Python 3.12.3; Pillow 12.3.0; stdlib (struct, zipfile, codecs). Bez fontTools/UnityPy
(niepotrzebne - XNB parsowane ręcznie). Kluczowe skrypty projektu: av_resource.py
(parser PE/CLR + repack-text), lzx_decoder.py (LZX), font8x8_cp1250.py (glify),
av_encoding_patch.py (437->1250), validate_pl.py.

## Review-text (adapter dla XNB/XML)
Format gry = 9 plikow XML (THTextEntry + THCutscenePage + Credits mTitle), klucze mKey
powtarzaja sie miedzy plikami. Adapter review_tools.py:
- load() zwraca [klucz, EN, PL] z UNIKALNYM kluczem syntetycznym "plik#typ#indeks#mKey"
  (dopasowanie EN<->PL po kolejnosci wystapien segmentow, bo pliki maja identyczna strukture).
- render() sklada {sciezka: bajty} podmieniajac segmenty OD KONCA (zachowanie offsetow),
  zwraca wszystkie 9 plikow. Round-trip render(load())==pliki MUSI byc bajtowo identyczny
  przed uzyciem apply (zweryfikowane) - inaczej apply uszkodzi nietkniete segmenty.
- TOKENS/TAG regex z szablonu obsluguja tagi XML bez zmian. completeness: 75 PL==EN to
  nazwy wlasne/okrzyki (Trace, Athetos, DEMON, GHAAA) - swiadome, nie bledy.
Wynik przegladu calosci (871 segm.): jakosc wysoka, 2 bledy gramatyczne (rodzaj
przymiotnika "krotkozasiegowe wyladowanie"; rodzaj zenski postaci "Katrahaska dopadla").
Oba zalecane, naniesione, RC2.

## Finalizacja / Git
Repo git w <gra>/<Gra>_PolishTranslation. .gitignore wyklucza binarki (*.exe/*.xnb/*.zip/
*.bak), work/, package/dist/ - commituj TYLKO zrodla (docs, tools, translation EN+PL,
package skrypty+config+headery). 54 pliki, ~14k linii, bez binarek. gh dostepne
(auth mdanielak, scope repo). Repo utworzone jako PRYWATNE domyslnie (fan translation,
prawa wydawcy) - uzytkownik moze zmienic na public. Commit/push tylko na wyrazne polecenie.

## Pulapki ogolne (do notesu silnika XNA/FNA, gdyby powstal)
- MonoKickstart binarka natywna Linux ma te sama nazwe bazowa co .exe; laduje assembly .NET.
- Tekst XNA czesto w .NET resources (ldstr/embedded zip), nie w plikach - szukaj staticznie.
- Gra moze ladowac lokalizacje po NAZWIE pliku, ignorujac wewnetrzny tag jezyka.
- THFont/bitmap font przez code-page (CP437) - polskie znaki wymagaja zmiany encodingu
  (CP1250, jesli jest w I18N.West.dll) + glifow w atlasie, nie tylko tekstu.
- Repack zasobu .NET: trzymaj payload <= slot i dopelnij, by nie przeliczac naglowkow PE.

## Aktualizacja RC4–RC5, Windows, 2026-11-01

- THFont ma stałe komórki 8×8/6×6; pełny korpus i oddzielony akcent nie mieszczą się w komórce.
- Ściśnięcie korpusu wielkich liter zostało odrzucone przez użytkownika.
- Sam redirect do LucidaConsole daje nierówne odstępy (advance ASCII 4–11 px w 8).
- Przygotowano SpriteFont XNB z bitmapami ASCII gry, pełnymi PL i stałym advance 8/6.
- Akcenty wychodzą ponad korpus przez ujemny crop Y; trzeba sprawdzić interlinię w runtime.
- Własne pola fontów i gałęzie slotu Italian=PL dodano przez dnlib 4.5 / .NET 10.
- Gettery z argumentem sprawdzają argument i aktualny język; lista języków nadal używa CJK.
- Zapisane XNB ponownie odczytano; mapy, metryki i nietknięte glify porównano.
- Podglądy 8×8 i 6×6 v3 zaakceptowano; RC4 zainstalowano przez PowerShell.
- Screen gracza potwierdził działanie mapy; pełne przejście i clipping dialogów NIEPOTWIERDZONE.
- Oryginalne i/l w Font6x6 są identyczne i bez kropki. RC4 zachowało ich piksele.
- RC5 dodaje przerwę pod kropką i: zmiana jednego piksela alfy, metryki bez zmian.
- e/ę muszą mieć identyczny korpus na tej samej linii; ogonek wychodzi poniżej.
- ZIP lokalizacji może przekroczyć dotychczasowy rozmiar zasobu nawet o 19 B.
- Wówczas zastąp EmbeddedResource przez dnlib; nie rozszerzaj go bez przeliczenia PE/CLR.
- Przebudowa zmienia offsety IL: stare patche o stałych offsetach przestają pasować.
- Porównaj po zapisie dziewięć XML z ZIP oraz pozostałe zasoby i ścieżki non-PL.
- Instalator kopiujący zachowany; sześć jawnych plików, backup i uninstall.
- Windows ZIP validation wymaga Path.as_posix(), bo wpisy ZIP używają /.
- RC4 install/uninstall i upgrade sprawdzono na kopii Windows, potem rzeczywista instalacja.
- Review 871 segmentów znalazło jeszcze siedem błędów; PL==EN wymaga ręcznej oceny.
- Źródła: tools/font_spritefont_probe.py, font_pl_slot_patch.cs, av_replace_resource.cs.


## RC6 — belka `Ź` znikała w runtime, 2026-11-01

- Użytkownik zauważył brak dolnej belki w `Ź` („WYJDŹ Z GRY”), mimo że atlas XNB zawierał piksel, a `Z` renderowało się poprawnie.
- Samo poprawienie kąta akcentu nie zmieniło objawu. Minimalna poprawka, którą użytkownik potwierdził w prawdziwej grze, wydłuża rect glifu `Ź` w `Polish8XNA.xnb` z 10 do 11 px. Dodatkowy wiersz atlasu jest przezroczysty; tekstura, crop i kerning pozostają bez zmian.
- Mechanizm zaniku piksela w rendererze nie został ustalony. Traktuj padding jako sprawdzoną poprawkę empiryczną dla tego runtime, nie jako ogólną regułę FNA/XNA.
- Generator i dowód: `tools/font8_z_lastrow.py`, `docs/FONT.md`; użytkownik zaakceptował wynik po teście runtime. Wydanie: RC6.
