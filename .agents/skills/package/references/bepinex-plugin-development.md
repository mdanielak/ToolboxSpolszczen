# Unity: agent sam pisze i buduje plugin BepInEx

Ten plik jest obowiązkowy przed generowaniem paczki portable Unity. Jeżeli źródłem jest istniejąca paczka z deltami, najpierw uruchom dodatkowy workflow `../../spolszcz-migruj-bepinex/SKILL.md` i wykorzystaj **dotychczas przetłumaczone teksty i poprawki fontu**, nie tłumacz od nowa.
**Odpowiedzialność za działającą DLL leży po stronie agenta Codex CLI, a NIE użytkownika.**
`templates/bepinex-portable/build.py` to tylko archiwizator przygotowanego wydania.
Nie pytaj użytkownika o gotowy plugin, plik `.cs` ani o samodzielną kompilację.

## 1. Zidentyfikuj rzeczywisty punkt integracji

1. Z `ANALIZA.md`, oryginalnej instalacji i gry ustal wersję Unity, Mono/IL2CPP, architekturę, platformę Windows/Linux/Proton, loader i API do tłumaczeń. Nie wyciągaj tych informacji z nazwy katalogu lub niepewnego assetu.
2. Wypisz źródła tekstu: tabele JSON/CSV/XML, TextAsset, Addressables, skrypty, literały C#, interfejs TMP, tekstury i fonty. Zidentyfikuj **moment ich wczytywania** oraz stabilny punkt przechwycenia (API lokalizacji, loader tabel, metoda UI, prefab/komponent lub zdarzenie sceny). Analizuj odpowiednie biblioteki i metadane, nie modyfikuj gry w ciemno.
3. Wybierz najmniej inwazyjny mechanizm: odczyt słownika po PL + API lokalizacji / patch Harmony / hook odpowiedni dla IL2CPP. Zadbaj o menu, dialogi, napisy i fonty. Sama podmiana widocznego `TMP_Text.text` tylko w pierwszej scenie nie wystarcza, jeśli gra nadpisuje teksty lub tworzy nowe obiekty.
4. Dla TMP zweryfikuj źródło glifów, atlas SDF, dynamiczny fallback i UI; nie zakładaj, że dołączony TTF automatycznie naprawi polskie litery.

## 2. Zbuduj prawdziwy projekt C#

1. Utwórz w projekcie gry `work/bepinex-src/` z kodem `.cs`, projektem `.csproj` i skryptem lub instrukcją powtarzalnego builda. Zachowaj źródła w repo projektu (nie w payloadzie użytkownika). Nie dostarczaj samej binarnej DLL bez sposobu jej odtworzenia.
2. Rozróżnij wersje API: dla **BepInEx 5 Unity Mono** punktem startu jest `[BepInPlugin(...)]` + `BaseUnityPlugin`/`Awake`; dla **BepInEx 6 Unity IL2CPP** użyj wersjozgodnego `BasePlugin`/`Load` i bibliotek interop. BepInEx 6 Mono ma własny wariant i referencje. Nie kopiuj przypadkowego przykładu między nimi.
3. Wybierz TFM na podstawie *konkretnej gry*, nie najnowszego SDK. Sprawdź lokalnie dostępność `dotnet`/MSBuild/Mono C# compiler. Korzystaj z oficjalnych szablonów BepInEx, jeśli są dostępne; w przeciwnym razie ręcznie napisz `.csproj` z referencjami do **zgodnych** DLL BepInEx, Harmony i lokalnych bibliotek Unity/gry. Nie wymuszaj `dotnet restore` siecią, jeśli potrzebne zależności są lokalne; gdy rzeczywiście czegoś brakuje, nazwij konkretną blokadę.
4. Napisz faktyczny kod integracji **dla tej gry**: wczytywanie przygotowanych danych PL, wyszukiwanie kluczy, przywracanie placeholderów/formatowania, interceptory we właściwych metodach, bezpieczne fallbacki dla brakujących kluczy, obsługę później tworzonych widoków, fonty i diagnostykę. Unikaj globalnej zamiany każdego napisu, która może zepsuć logikę, save lub nazwy zasobów.
5. Ustal unikalny identyfikator pluginu, rejestruj wersję i logi. Ogranicz hooki do gry i odpinaj własne patche, jeśli implementacja tego wymaga. Nie instaluj ani nie pakuj przypadkowych DLL z sieci.
6. **Skompiluj kod sam** (np. `dotnet build -c Release --no-restore`, jeżeli projekt i zależności przygotowano). Napraw błędy kompilacji i zgodności API; nie deklaruj sukcesu po napisaniu źródeł. W `docs/PAKOWANIE.md` zapisz komendę, wersję kompilatora, referencje, wynik i ścieżkę DLL.

## 3. Udowodnij, że plugin rzeczywiście tłumaczy

1. Najpierw sprawdź zgodność DLL, metadane pluginu, lokalizację słownika i logów; statyczny skan lub kompilacja **nie dowodzą działania w grze**.
2. Na kopii/testowej instalacji wczytaj plugin przez odpowiedni loader, uruchom grę i sprawdź log BepInEx, załadowanie własnego kodu, brak wyjątków, ekran menu, dialogi, zmiany scen, polskie glify i zapis/odczyt. Jeśli środowisko nie umożliwia uruchomienia, jawnie zapisz **test w grze: niewykonany**, nie publikuj jako w pełni potwierdzonego.
3. Testuj warianty Windows Steam/GOG, Linux native i Proton osobno, o ile mają być wspierane. Nie zakładaj, że jedna nakładka ma identyczny bootstrap wszędzie. Jeśli plugin nie działa, popraw kod i ponów test; nie nazywaj pustego szablonu ukończonym pluginem.
4. **Dopiero po kompilacji** przenieś DLL i dane do `work/BepInEx-plugin/` i użyj generatora paczki z instalatorem z `bepinex-portable.md`. Wydany ZIP ma zawierać skompilowany plugin, a źródła + instrukcja odbudowy pozostać u autora.

## 4. Kiedy naprawdę odejść od BepInEx

Nie rezygnuj z BepInEx tylko dlatego, że nie ma gotowej DLL, loader nie jest jeszcze pobrany albo żaden szablon nie pasuje od razu. Agent ma najpierw spróbować opracować kod dla tego buildu. Jeśli mimo konkretnych prób hooki są niestabilne, nie ma wykonalnego API/interop lub gra wymaga modyfikacji assetów **przed uruchomieniem loadera**, przejdź do generatora delta i opisz powód w `docs/PAKOWANIE.md`. Nie produkuj pozornego BepInEx ZIP-a.

## Oficjalne punkty odniesienia

- BepInEx 5 – https://docs.bepinex.dev/v5.4.11/articles/dev_guide/plugin_tutorial/index.html
- BepInEx – przewodnik tworzenia pluginu i dobór frameworka: https://docs.bepinex.dev/articles/dev_guide/plugin_tutorial/2_plugin_start.html
- BepInEx – wersje i warianty Mono/IL2CPP: https://docs.bepinex.dev/master/articles/dev_guide/plugin_tutorial/index.html

Przykłady w dokumentacji pokazują bootstrap, **nie zastępują implementacji hooków specyficznych dla gry**.
