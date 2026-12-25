# The Colonists — 1.0.0-rc1, Steam Windows x64
Codebyfire, AppID 677340, build 27075688, Unity 2021.3.45f2 Mono.
Testowana na uruchomionej kopii przez BepInEx 5.4.23.2 i Harmony.
Glosariusz w glossary/references/the-colonists.md.

## Źródła i wybór języka
Game.dll zawiera rzeczywistą logikę gry. Sprawdzono ILSpy i UnityPy 1.25.4.
I2.asmdef.dll + Lexicon.ResetToBase wczytuje bazę CSV w trybie Replace.
StreamingAssets/Localisation/base_translation.csv zawiera powtórzone klucze.
Do eksportu użyto ostatniego niepustego pola EN, pomijając puste ID i znaczniki wyłączeń.
tools/localize.py export tworzy oddzielne CSV. build sprawdza tagi i buduje nakładki.
W tym buildzie I2 nie usuwało cudzysłowów w ostatniej kolumnie przy CRLF.
Rozwiązaniem było LF między rekordami. TryGetTranslation wywołuje dodatkowo Trim().
W dwóch etykietach wtyczka przywraca spację po dwukropku.
Przed filtrem InitLocalization dodać pl do ChooseLanguageWindow.validLanguageCodes.
Po każdym ResetToBase i UseLocalizationCSV scalić Key,Polski [pl] przez Merge.
Własny translations.csv użytkownika jest ładowany w trybie Replace.
Zapamiętać I2 Language wcześniej niż CoreManager.Awake i odtworzyć wybór po inicjalizacji.
11 modułów ma 54 wpisy. Ten sam klucz może oznaczać inny produkt w każdej misji.
Łączyć polskie dane po imporcie z odpowiedniego ModEntry.
Dla 125 komunikatów IL powiązano tekst z typem i metodą, bez zapisu bibliotek gry.
Przy składaniu sprawdzać sufiksy liczby mnogiej, odstępy i ToString() wyliczeń.

## Fonty i testy
Główne kontrolki wykorzystują warianty Exo 2 Extra Padding, menu 41280, dialog 41281.
FontPL, narzędzie tools/font_payload.py i Fonts.cs dodają strony SDF w pamięci.
Siedem atlasów z 18/18 PL, 1212 odziedziczonych par kerningu.
Próba przez ClickOptions, ClickChooseLanguage i Click w wierszu języka.
Potwierdzono wybór spośród 14 pozycji i restart po polsku, następnie powrót do EN.
3100 wpisów głównych porównano po uwzględnieniu zasad Trim i podstawień pluginu.
Instalator i odinstalowanie z folderu gry przeszły na kopii z drugim pluginem.
Pełna kampania, sesja sieciowa, Proton, wszystkie ekrany i zapisy NIEPOTWIERDZONE.
