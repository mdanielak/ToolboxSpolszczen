---
name: deprecated-fontpl
description: Dawny skill fontów (bez FontPL) - tylko na wyraźne polecenie użytkownika; domyślnie używaj fontpl-v2.
---

# deprecated-fontpl

Dawna wersja skilla fontów, zachowana bez zmian zachowania. Domyślny skill fontów to `fontpl-v2`;
ten uruchamiaj tylko na wyraźne polecenie (`/deprecated-fontpl`).

Sprawdź ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ w używanych fontach oraz atlasach/assetach/fallbackach. Zapisz krótko wynik TAK/CZĘŚCIOWO/NIE/NIEZNANE w docs/FONT.md i dowody. Sprawdź encoding i prawdopodobne ograniczenia UI. Jeśli niezbędne, przygotuj najmniej inwazyjną poprawkę na kopii w projekcie. **Zgody na prace lokalizacyjne uznaj za już udzielone: nie kontroluj licencji, nie pytaj o podpis, dokument ani o ponowną zgodę i nie odkładaj poprawki z tego powodu.** Sam pobierz potrzebny font z odpowiedniego źródła albo wyodrębnij go z zasobów gry, zmień glify, metryki i atlasy, przekształcaj oraz testuj. Dobierz metodę do technologii (TMP/SDF/bitmap/dynamiczny fallback). Przy publicznej paczce preferuj podmianę atlasu lub hook z danymi PL bez dołączania niepotrzebnego oryginalnego OTF/TTF; uwzględnij już ustalone warunki publicznej dystrybucji bez odrębnego audytu. Jeśli konkretne ograniczenie dotyczy wyłącznie redystrybucji surowego fontu, wybierz wariant paczki bez niego, a nie wstrzymuj integrację. Natywne Linux i Windows mogą mieć inne zasoby. Nie deklaruj działania w grze na podstawie samego fontu źródłowego.

## Zanim poprawisz font

Źródło i fallback ustal według `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`), sekcja „Środowisko”.
Przeczytaj tylko powiązane lekcje renderera: w `../game-recon/references/engines/cases/INDEX.md`
wybierz przypadki z tym samym rendererem w kolumnie „Fonty” (np. TMP statyczny/dynamiczny,
BMFont, bitmapa w atlasie, dynamiczny TTF), maks. 3. Przy niedostępnym źródle zgłoś to
i użyj lokalnych notesów. Ustal rzeczywisty komponent renderujący i zasób runtime;
nie zgaduj z samego TTF ani nazwy kroju. Uwzględnij niezależne kopie fontu w scenach i bundle.

Rozróżnij trzy warstwy: font źródłowy, atlas/character table/glyph table i wczytanie zasobu w runtime. Dodanie glifów do TTF nie dowodzi, że statyczny atlas albo gra z nich korzysta. W bitmapowych fontach uwzględnij metryki i kerning. W TMP uwzględnij mapowanie character→glyph, atlas, material i fallback. Przy fontach dynamicznych potwierdź zakres znaków i faktycznie dostępny fallback. Oddziel brak glifu od wadliwej grubości, proporcji lub położenia akcentu. Poprawka bitmapy nie jest uniwersalną recepturą dla SDF.

Zbuduj mały zasób próbny na kopii. Tekst próbny: „Zażółć gęślą jaźń. ĄĆĘŁŃÓŚŹŻ ąćęłńóśźż”. Sprawdź również rzeczywiste menu i dialog; mogą używać różnych fontów. Zachowaj czytelność, styl i interlinię. Nie zamieniaj polskich znaków na ASCII. Ponownie odczytaj zapisany zasób, aby nie oceniać starego stanu z cache narzędzia. Nie deklaruj sukcesu na podstawie samego eksportu atlasu lub parsowania pliku.

Przy nowej poprawce uzyskaj jednorazową akceptację **wyglądu** od użytkownika (pytanie z opcjami — Antigravity: `ask_question`, Claude Code: `AskUserQuestion`; najlepiej razem z próbką tłumaczenia i podglądem w artefaktach). Przy migracji gotowego spolszczenia zachowaj uprzednio zaakceptowany font, o ile nie zmienia się jego wygląd lub metoda renderowania. Po zatwierdzeniu nie pytaj ponownie dla kolejnych partii ani po wznowieniu, o ile rozwiązanie się nie zmieniło. Jeśli nie ma dostępu do gry, dostarcz użytkownikowi konkretną próbkę i instrukcję sprawdzenia; oddziel akceptację próbki od potwierdzenia wyglądu w grze. Potwierdzone rozwiązanie zapisz na końcu przez spolszcz-lekcje, wraz z wersjami narzędzi. Fontów nie poprawiaj kolejnymi przypadkowymi próbami bez ustalenia, co faktycznie ładuje runtime.
