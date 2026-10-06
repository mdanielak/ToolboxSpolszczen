# ProjektSpolszczenAI — OpenCode v2

Lekki toolbox EN→PL: 7 skilli, localizer, 3 scouty tylko do odczytu, /spolszcz i /spolszcz-kontynuuj, notesy 7 silników. Jeden model tłumaczy sekwencyjnie. Bez dodatkowych pluginów, JSONL i frameworka QA.

## Instalacja Linux / Steam Deck

Rozpakuj ZIP, otwórz terminal w ProjektSpolszczenAI:

```sh
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/SteamLibrary/steamapps/common/Nazwa Gry"
```

Argument `--projekt` jest obowiązkowy: wskazuje **istniejący katalog projektu**, w tym workflow katalog gry. Pliki trafiają wyłącznie do `<projekt>/.opencode/{agents,commands,skills}`. Ścieżki względne są liczone od katalogu wywołania; ścieżki ze spacjami ujmij w cudzysłowy. Instalator nie tworzy katalogu projektu, aby literówka nie powodowała instalacji w przypadkowym miejscu.

Nie ma domyślnej instalacji globalnej ani obsługi dawnego argumentu pozycyjnego. Instalator nie zmienia providerów, modeli, pluginów, `AGENTS.md` ani `opencode.json(c)`. Pomoc: `sh ./INSTALUJ-TOOLBOX.sh --help`.

## Instalacja Windows

W PowerShell w rozpakowanym katalogu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Dla PowerShell 7 zamień `powershell` na `pwsh`. Obowiązuje ta sama składnia `--projekt`; dawny `-ConfigDir` nie jest obsługiwany. Bez uprawnień administratora (potrzebny jest zapis w katalogu projektu). Bypass dotyczy tego procesu. Pomoc: `.\INSTALUJ-TOOLBOX.ps1 --help`.

## Bezpieczeństwo, aktualizacje i migracja

- Ponowne uruchomienie **nie nadpisuje** istniejących elementów. Agent/komenda są pomijane jako plik, a skill jako cały katalog — brakujące pliki wewnątrz istniejącego skilla nie są uzupełniane. Podsumowanie pokazuje liczbę skopiowanych i pominiętych elementów.
- Aktualizacja jest ręczna: zrób kopię lokalnych zmian i notatek, porównaj wersje, a następnie świadomie zastąp wybrane pliki. Instalator nie ma opcji wymuszającej nadpisanie.
- Dowiązania symboliczne (w Windows także junction) na `.opencode` i katalogach sekcji są odrzucane, aby nie zapisywać przez nie poza projekt. Dowiązania na istniejących elementach są pomijane. Nie uruchamiaj równolegle dwóch instalatorów na tym samym projekcie.
- Błąd walidacji kończy instalację przed kopiowaniem. Błąd samego kopiowania przerywa pracę z niezerowym kodem; nie ma automatycznego rollbacku, więc przed ponowieniem sprawdź częściowo skopiowany element.
- **Instalacja lokalna nie izoluje OpenCode od ustawień globalnych.** OpenCode nadal ładuje globalnych agentów, skille, instrukcje i konfigurację, a także odpowiednie ustawienia katalogów nadrzędnych. Unikaj instalowania toolboxa we wspólnym katalogu nadrzędnym wielu projektów.
- Instalator nie usuwa starej instalacji globalnej. Jeśli wcześniej instalowałeś toolbox globalnie, zrób jej kopię i ręcznie usuń **tylko rozpoznane pliki tego toolboxa** z aktywnego katalogu konfiguracji (zwykle `~/.config/opencode`). Nie usuwaj całych `agents/`, `commands/` ani `skills/`, bo mogą zawierać inne narzędzia. Sprawdź też własne jawne źródła `skills` w konfiguracji — mogą mieć pierwszeństwo przed kopią projektową.

## Użycie

```sh
cd "/sciezka/do/SteamLibrary/steamapps/common/Nazwa Gry"
opencode
```

Wybierz swój działający model przez /models, następnie wpisz /spolszcz. Przy wznowieniu użyj /spolszcz-kontynuuj. Nie otwieraj drugiej sesji zapisującej ten sam projekt. Skille nie są autonomicznymi procesami: ładuje i wykonuje je localizer. Scouty dziedziczą model, chyba że dodasz ich własne model: provider/id w frontmatter. Localizer nie ma przypiętego modelu, korzysta z wybranego modelu sesji.

Uruchamiaj OpenCode z katalogu podanego jako `--projekt`. Projekt spolszczenia powstaje w katalogu gry: <GameName>_PolishTranslation/. Pozostań w katalogu gry również przy wznowieniu: zagnieżdżone repozytorium spolszczenia może stanowić granicę wykrywania agentów i skilli z nadrzędnego `.opencode`. Oryginały pozostają nietknięte podczas analizy i budowy. Instalację gotowej paczki wykonujesz zgodnie z jej README. Git jest inicjalizowany tylko wewnątrz projektu spolszczenia. Skonfiguruj własną tożsamość Git, jeżeli chcesz automatyczne lokalne commity.

## Pluginy i narzędzia

OMO Slim i tool-linux nie są wymagane. Działające dodatki do Twojego providera (np. Foundry compatibility/auth) mogą nadal być potrzebne dla API, niezależnie od toolboxa. Jeśli plugin przejmuje orkiestrację, używaj /spolszcz z agentem localizer i sprawdź, że nie uruchamia własnych translatorów w tle. Narzędzia silników, np. UnityPy lub UndertaleModTool, dobiera się po analizie; nie są dołączone ani pobierane automatycznie.

Scouty mają domyślny deny dla wszystkich narzędzi, z wyjątkami read/glob/grep; shell również jest zablokowany. Localizer ma shell i edit. To ogranicza narzędzia agentów, nie stanowi sandboxa systemowego dla głównego autora zmian.

## Know-how

Po instalacji aktywne notesy są w `<projekt>/.opencode/skills/game-recon/references/engines/`. Localizer zapisuje doświadczenie gry w `docs/ENGINE-CASE.md` projektu spolszczenia; sprawdzone przypadki może dodać do lokalnego `references/engines/cases/`. Przeniesienie ich do źródłowego toolboxa wymaga osobnej zgody — wiedza nie synchronizuje się automatycznie między projektami. Zachowuj notatki przy aktualizacji.

## Sprawdzenie paczki

Testy instalatorów (Python 3, bez dodatkowych pakietów):

```sh
python3 -B -m unittest discover -s tests -v
```

Testy używają wyłącznie katalogów tymczasowych. Obejmują instalację, ścieżki ze spacjami i nawiasami, błędne argumenty, powtórną instalację, zachowanie lokalnych zmian, konflikty ścieżek, dowiązania i niekompletną paczkę. Sprawdzają też, że testowa konfiguracja globalna pozostała nietknięta. Ten sam zestaw uruchamia się dla PowerShell, jeśli dostępne jest `pwsh` lub `powershell`; inaczej jest jawnie pomijany.

Po zmianie na instalację projektową sprawdzono `sh -n` i 12 testów instalatora Linux — wszystkie przeszły; 12 testów PowerShell pominięto z powodu braku interpretera. Nie uruchomiono OpenCode ani gry. Zgodność lokalizacji plików oparto na dokumentacji V2; konkretne gry wymagają dobrania ekstrakcji/importu.

Dokumentacja: https://opencode.ai/v2/docs/agents · https://opencode.ai/v2/docs/skills · https://opencode.ai/v2/docs/commands · https://opencode.ai/v2/docs/config
