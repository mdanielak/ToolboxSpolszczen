---
name: font-check
description: Sprawdź polskie znaki i przygotuj konieczną poprawkę fontów gry.
---

# font-check

Sprawdź ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ w używanych fontach oraz atlasach/assetach/fallbackach. Zapisz krótko wynik TAK/CZĘŚCIOWO/NIE/NIEZNANE w docs/FONT.md i dowody. Sprawdź encoding i prawdopodobne ograniczenia UI. Jeśli niezbędne, przygotuj najmniej inwazyjną poprawkę na kopii w projekcie, uwzględniając licencję fontu. Natywne Linux i Windows mogą mieć inne zasoby. Nie deklaruj działania w grze na podstawie samego fontu źródłowego.

## Zanim poprawisz font

Przeczytaj powiązane lekcje z centralnego toolboxa wskazanego przez `.opencode/TOOLBOXSPOLSZCZEN.txt` (historyczny `PROJEKTSPOLSZCZENAI.txt` tylko przy braku nowego), zgodnie z regułą najbliższego katalogu w game-recon; gdy źródło jest niedostępne, zgłoś to i użyj lokalnych notesów. Ustal rzeczywisty komponent renderujący tekst i konkretny zasób używany w grze; nie zgaduj na podstawie samego TTF ani nazwy kroju. Uwzględnij niezależne kopie fontu w scenach i bundle.

Rozróżnij trzy warstwy: font źródłowy, atlas/character table/glyph table i wczytanie zasobu w runtime. Dodanie glifów do TTF nie dowodzi, że statyczny atlas albo gra z nich korzysta. W bitmapowych fontach uwzględnij metryki i kerning. W TMP uwzględnij mapowanie character→glyph, atlas, material i fallback. Przy fontach dynamicznych potwierdź zakres znaków i faktycznie dostępny fallback. Oddziel brak glifu od wadliwej grubości, proporcji lub położenia akcentu. Poprawka bitmapy nie jest uniwersalną recepturą dla SDF.

Zbuduj mały zasób próbny na kopii. Tekst próbny: „Zażółć gęślą jaźń. ĄĆĘŁŃÓŚŹŻ ąćęłńóśźż”. Sprawdź również rzeczywiste menu i dialog; mogą używać różnych fontów. Zachowaj czytelność, styl i interlinię. Nie zamieniaj polskich znaków na ASCII. Ponownie odczytaj zapisany zasób, aby nie oceniać starego stanu z cache narzędzia. Nie deklaruj sukcesu na podstawie samego eksportu atlasu lub parsowania pliku.

Uzyskaj akceptację wyglądu od użytkownika, najlepiej razem z próbką tłumaczenia. Po zatwierdzeniu nie pytaj ponownie dla kolejnych partii ani po wznowieniu, o ile rozwiązanie się nie zmieniło. Jeśli nie ma dostępu do gry, dostarcz użytkownikowi konkretną próbkę i instrukcję sprawdzenia; oddziel akceptację próbki od potwierdzenia wyglądu w grze. Potwierdzone rozwiązanie zapisz na końcu przez learn-project, wraz z wersjami narzędzi. Fontów nie poprawiaj kolejnymi przypadkowymi próbami bez ustalenia, co faktycznie ładuje runtime.
