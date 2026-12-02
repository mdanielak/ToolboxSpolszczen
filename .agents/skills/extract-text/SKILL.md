---
name: extract-text
description: Wyciągnij tekst gry do edytowalnych plików bez narzuconego formatu pośredniego.
---

# extract-text

Przed próbką i przekładem skopiuj `../spolszcz-review/templates/review_tools.py`
i `review_adapter.py` do `tools/` i dopasuj raz **adapter** (`tools/review_adapter.py`)
do formatu gry oraz składni tagów i placeholderów; `review_tools.py` zostaw bez zmian.
Posłuży do walidacji partii w translate i do końcowego review. Nie zastępuj gotowego
adaptera przykładem JSON.

Przeczytaj ANALIZA.md i odpowiednie know-how silnika. Wyciągnij tekst dla gracza do translation/ zachowując natywny CSV/JSON/XML/YAML/TXT/PO lub najprostszy format zapewniający poprawny import. Oryginały pozostaw bez zmian; wzorzec EN trzymaj osobno od plików PL. Zachowaj identyfikatory i kontekst pozwalający na import. Nie tłumacz nazw technicznych, ścieżek i metadanych. Narzędzia eksportu/importu trzymaj w tools/. Zapisz krótkie instrukcje powtórzenia w docs/EKSTRAKCJA.md. Nie zakładaj, że wszystkie strings są tekstem dla gracza.

## Unity (Mono) bez typetree

Gdy `read_typetree()` w UnityPy rzuca błędami (assety bez zapisanego typetree), nie zgaduj
offsetów ręcznie: skopiuj `templates/unity_mono_no_typetree.py` do `tools/` projektu i podaj
`--data` jako cały katalog `*_Data` (skrypty MonoScript leżą zwykle w innym pliku niż obiekty).
Szablon najpierw odtwarza typetree z `Managed/*.dll` generatorem UnityPy (TypeTreeGeneratorAPI
z `requirements-tools.txt`), a gdy go brak albo zawiedzie dla obiektu — czyta układ pól
z metadanych `Assembly-CSharp.dll` statycznie. Wynik: kandydaci w `raw_extracted.json` + literały
`#US`; stdout podaje, ile obiektów odczytał generator, a ile parser. Listę `--skip-class` dopasuj
do gry; offsety TMP/UI.Text liczą się tylko bez generatora (sprawdź je na jednym znanym obiekcie).
`--bez-generatora` wymusza sam parser, np. do porównania. Kwalifikacja tekstów jak niżej.

## Tekst w DLL i kodzie gry

Obejmij kontrolą biblioteki wskazane w ANALIZA.md, nie tylko główną tabelę językową:
- .NET/Mono: statyczny odczyt literałów IL `ldstr` i sterty `#US` oraz osadzonych zasobów tekstowych (np. `.resources`); zachowaj odwołanie do typu/metody lub zasobu. Nie używaj `Assembly.Load` ani uruchamiania DLL do ekstrakcji.
- Biblioteki natywne: ciągi ASCII/UTF-8/UTF-16 i zasoby PE jako kandydaci, następnie kontekst użycia. Dla IL2CPP sprawdź również zgodne metadane, a nie samą DLL. `strings` jest tylko wstępnym filtrem, nie pełnym eksportem.
- Wyniki dopisz do docs/EKSTRAKCJA.md: `Plik | Metoda / zasób / offset | Tekst | Kwalifikacja`. Kwalifikacje: tekst gracza / techniczny / do sprawdzenia. Dla dużej listy użyj prostego TSV w translation/ i linku z dokumentacji; offset jest wskazówką dla konkretnego buildu, nie stabilnym ID.
- Wyklucz klucze lokalizacji, ścieżki, nazwy API, formaty zapisu, logi diagnostyczne i biblioteki zewnętrzne bez tekstu gracza. Nie podmieniaj automatycznie wszystkich angielskich stringów. Tylko potwierdzone teksty gracza włącz do EN/PL ze stabilnym kluczem i kontekstem.
- Przed integracją ustal bezpieczny import dla danego formatu; pracuj na kopii i zweryfikuj ponowny odczyt. Nie nadpisuj binarek tekstowym find/replace. Nierozpoznane, zaszyfrowane lub niesprawdzone pliki oznacz jako ograniczenie, nie jako „brak tekstu”.

Użyj dostępnych narzędzi właściwych dla silnika (przy wielu dekompilatach/plikach w Antigravity możesz zlecić statyczne przeszukanie wbudowanemu subagentowi `research`); bez obowiązkowego frameworka, CodeGraph/Graphify ani automatycznej instalacji zależności.
