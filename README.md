# ProjektSpolszczenAI — OpenCode v2

Lekki toolbox EN→PL: 8 skilli, localizer, 3 scouty tylko do odczytu, `/spolszcz`, `/spolszcz-kontynuuj` i `/spolszcz-lekcje`, notesy 7 silników. Jeden model tłumaczy sekwencyjnie. Bez dodatkowych pluginów, JSONL i frameworka QA.

## Instalacja Linux / Steam Deck

Trzymaj toolbox w stałym katalogu (np. to repozytorium), otwórz w nim terminal:

```sh
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/SteamLibrary/steamapps/common/Nazwa Gry"
```

Argument `--projekt` jest obowiązkowy: wskazuje **istniejący katalog projektu**, w tym workflow katalog gry. Definicje trafiają wyłącznie do `<projekt>/.opencode/{agents,commands,skills}`; obok powstaje wskaźnik źródła `PROJEKTSPOLSZCZENAI.txt`, a przy aktualizacji ewentualny backup. Ścieżki względne są liczone od katalogu wywołania; ścieżki ze spacjami ujmij w cudzysłowy. Instalator nie tworzy katalogu projektu, aby literówka nie powodowała instalacji w przypadkowym miejscu.

Nie ma domyślnej instalacji globalnej ani obsługi dawnego argumentu pozycyjnego. Instalator nie zmienia providerów, modeli, pluginów, `AGENTS.md` ani `opencode.json(c)`. Pomoc: `sh ./INSTALUJ-TOOLBOX.sh --help`.

## Instalacja Windows

W PowerShell w rozpakowanym katalogu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Dla PowerShell 7 zamień `powershell` na `pwsh`. Obowiązuje ta sama składnia `--projekt`; dawny `-ConfigDir` nie jest obsługiwany. Bez uprawnień administratora (potrzebny jest zapis w katalogu projektu). Bypass dotyczy tego procesu. Pomoc: `.\INSTALUJ-TOOLBOX.ps1 --help`.

## Aktualizacja istniejącego projektu

Linux / Steam Deck:

```sh
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/katalogu/gry" --aktualizuj
```

Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry" --aktualizuj
```

- Bez `--aktualizuj` istniejące elementy nadal są pomijane: agent/komenda jako plik, skill jako cały katalog. To nie aktualizuje instrukcji wcześniej zainstalowanego skilla.
- Z `--aktualizuj` zmienione pliki paczki zastępują lokalne wersje, a ich poprzednia zawartość trafia do nowego `<projekt>/.opencode/toolbox-backup-*`. **Dotyczy to również własnych zmian w agentach i `SKILL.md`** — po aktualizacji porównaj je z backupem.
- Istniejące notesy silników i `cases/` pod `skills/game-recon/references/engines/` nie są nadpisywane. Brakujące pliki są dodawane. Własne pliki nieobecne w paczce nie są usuwane.
- Identyczne pliki są pomijane; pusta aktualizacja nie tworzy backupu. Nowe pliki nie potrzebują backupu. Podsumowanie aktualizacji podaje liczbę dodanych, zmienionych i pominiętych plików.
- Aktualizacja z wcześniejszej wersji bez wskaźnika źródła jest obsługiwana. Źródło wiedzy zapisuje się w `<projekt>/.opencode/PROJEKTSPOLSZCZENAI.txt` (opis niżej).

## Bezpieczeństwo i migracja

- Dowiązania symboliczne (w Windows także junction) na `.opencode` i katalogach sekcji są odrzucane. Przy zwykłej instalacji linki na istniejących elementach są pomijane. Aktualizacja odrzuca dowiązania w całym docelowym drzewie agentów/komend/skilli; obydwa tryby odrzucają je w kopiowanym źródle.
- Konflikty plik/katalog i niezgodny wskaźnik toolboxa są sprawdzane przed pierwszym zapisem. Zmieniany plik jest zastępowany przez plik tymczasowy, zamiast modyfikowania jego istniejącego inode/hardlinka.
- To **nie jest transakcja całej instalacji**. Błąd kopiowania przerywa pracę z niezerowym kodem, a wykonane kopie i backup pozostają. Nie ma automatycznego rollbacku; przed ponowieniem sprawdź częściowo skopiowane elementy. Nie uruchamiaj równolegle instalatorów ani edytora zmieniającego to samo drzewo.
- **Instalacja lokalna nie izoluje OpenCode od ustawień globalnych.** OpenCode nadal ładuje globalnych agentów, skille, instrukcje i konfigurację, a także odpowiednie ustawienia katalogów nadrzędnych. Unikaj instalowania toolboxa we wspólnym katalogu nadrzędnym wielu projektów.
- Instalator nie usuwa starej instalacji globalnej. Jeśli wcześniej instalowałeś toolbox globalnie, zrób jej kopię i ręcznie usuń **tylko rozpoznane pliki tego toolboxa** z aktywnego katalogu konfiguracji (zwykle `~/.config/opencode`). Nie usuwaj całych `agents/`, `commands/` ani `skills/`, bo mogą zawierać inne narzędzia. Sprawdź też własne jawne źródła `skills` w konfiguracji — mogą mieć pierwszeństwo przed kopią projektową.

## Użycie

```sh
cd "/sciezka/do/SteamLibrary/steamapps/common/Nazwa Gry"
opencode
```

Wybierz swój działający model przez `/models`, następnie wpisz `/spolszcz`. Przy wznowieniu użyj `/spolszcz-kontynuuj`. Nie otwieraj drugiej sesji zapisującej ten sam projekt. Skille nie są autonomicznymi procesami: ładuje i wykonuje je localizer. Scouty dziedziczą model, chyba że dodasz ich własne `model: provider/id` w frontmatter. Localizer nie ma przypiętego modelu, korzysta z wybranego modelu sesji.

Przed pełnym tłumaczeniem zatwierdzasz małą próbkę eksport→PL→import i wygląd fontu, najlepiej razem. Potem agent ma kontynuować do końca **bez pytań o kolejne partie i bez zatrzymywania się po każdym etapie**. Przy wznowieniu respektuje wcześniejsze zatwierdzenie. `docs/POSTEP.md` jest krótkim punktem kontrolnym zapisywanym przed przerwą lub zmianą kontekstu **oraz po utworzeniu pierwszej paczki RC i pierwszej pełnej paczki**. Przy wydaniu zawiera wersję, ścieżkę paczki, zakres, faktyczne testy, ograniczenia i następny krok. Przejście z RC do pełnego wydania oznacza drugi zapis; kolejne przebudowy nie wymagają osobnego raportu. Bez dziennika partii, również w innych plikach, i bez zatrzymywania pracy z powodu samego zapisu. Wyniki pracy, glossary i istotne ustalenia nadal są zapisywane.

Rzeczywista blokada, nowa decyzja lub nieudzielona wymagana zgoda nadal może wymagać pytania. Akceptacja fontu nie zastępuje uprawnień wymaganych przez OpenCode i instrukcje sesji, np. do instalacji, commitów czy zapisu poza projektem. Sam brak testu w grze nie musi zatrzymywać prac na kopiach, ale pozostaje jawnym ograniczeniem.

Font-check rozróżnia font źródłowy, atlas/mapowanie glifów i faktycznie używany zasób w grze. Sprawdza też grubość, metryki i różne fonty menu/dialogów. Korzysta z notesów i przypadków, w tym zachowanych lekcji z Bloomtown. To lepsza procedura diagnozy, **nie uniwersalny generator fontów ani gwarancja działania w grze**. Akceptacja próbki atlasu i test runtime to osobne dowody.

Uruchamiaj OpenCode z katalogu podanego jako `--projekt`. Projekt spolszczenia powstaje w katalogu gry: <GameName>_PolishTranslation/. Pozostań w katalogu gry również przy wznowieniu: zagnieżdżone repozytorium spolszczenia może stanowić granicę wykrywania agentów i skilli z nadrzędnego `.opencode`. Oryginały pozostają nietknięte podczas analizy i budowy. Instalację gotowej paczki wykonujesz zgodnie z jej README. Git jest inicjalizowany tylko wewnątrz projektu spolszczenia. Skonfiguruj własną tożsamość Git, jeżeli chcesz automatyczne lokalne commity.

## Powtarzalne paczki spolszczeń

Skill `package` (`.opencode/skills/package/SKILL.md`) opisuje pełną procedurę na podstawie Bloomtown RC6: wersjonowany folder i ZIP, `GameFiles/`, `instaluj`/`odinstaluj` dla Windows oraz Linux/Steam Deck, wykrywanie bibliotek Steam i ręczną ścieżkę non-Steam. Profil z deltami używa systemowego PowerShella na Windows i dołączonego statycznego helpera na Linuxie — bez Pythona/Go u odbiorcy. Dla prostego kopiowania plików helper nie jest wymagany.

Wywołaj `@package` albo poproś: „Przygotuj paczkę spolszczenia według skilla package, na wzór Bloomtown”. Localizer ładuje go także w zwykłym toku `/spolszcz`. Skill zawiera kontrakt ochrony pierwszych backupów, kompletności payloadu i ponowień, checklistę testów z końcowego ZIP oraz szablon `CZYTAJ_MNIE.txt`. To instrukcja przygotowania generatora dopasowanego do gry, **nie gotowy uniwersalny patcher**. Ograniczenia i niewykonane testy historycznego Bloomtown opisano osobno; nie są gwarancją obsługi innych gier/platform.

Aktualizacja toolboxa dodaje również materiały `package/references/` i `package/templates/`. W istniejącym projekcie użyj opisanej wyżej instalacji z `--aktualizuj`; bez niej cały istniejący skill jest pomijany. Sama zmiana centralnego toolboxa nie aktualizuje zainstalowanych kopii. Budowa paczki nie oznacza instalacji w grze ani zgody na publikację.

## Pluginy i narzędzia

OMO Slim i tool-linux nie są wymagane. Działające dodatki do Twojego providera (np. Foundry compatibility/auth) mogą nadal być potrzebne dla API, niezależnie od toolboxa. Jeśli plugin przejmuje orkiestrację, używaj /spolszcz z agentem localizer i sprawdź, że nie uruchamia własnych translatorów w tle. Narzędzia silników, np. UnityPy lub UndertaleModTool, dobiera się po analizie; nie są dołączone ani pobierane automatycznie.

Scouty mają domyślny deny dla wszystkich narzędzi, z wyjątkami read/glob/grep; shell również jest zablokowany. Localizer ma shell i edit. To ogranicza narzędzia agentów, nie stanowi sandboxa systemowego dla głównego autora zmian.

## Wspólna wiedza i lekcje

Instalator zapisuje absolutną ścieżkę źródłowego toolboxa w `<projekt>/.opencode/PROJEKTSPOLSZCZENAI.txt`. To plik danych, nie skrypt. W każdym projekcie instaluj z tego samego stałego katalogu, aby korzystać ze wspólnej wiedzy. **Nie oznacza to globalnej instalacji agentów ani skilli.** Kopie wykonawcze nadal są projektowe.

Rekonesans i font-check czytają odpowiednie notesy z `<toolbox>/.opencode/skills/game-recon/references/engines/`. Gdy źródło jest niedostępne, korzystają z lokalnej kopii skilla. Jawny niezgodny wskaźnik blokuje instalator: jeśli przeniesiesz toolbox, najpierw zachowaj jego notesy i `cases/`, potem świadomie popraw pierwszą linię wskaźnika w projektach. Nie commituj lokalnych absolutnych ścieżek ani backupów do repozytorium gry.

Aby zebrać wiedzę z wcześniejszego projektu, uruchom w katalogu gry:

```text
/spolszcz-lekcje
```

Możesz wskazać repo spolszczenia w argumentach:

```text
/spolszcz-lekcje /sciezka/do/Nazwa_PolishTranslation
```

Komenda ładuje `learn-project`: przegląda istniejące narzędzia i dowody, aktualizuje krótki przypadek w centralnym `references/engines/cases/` oraz warunkowe wnioski w notesie silnika. Nie uruchamia tłumaczenia i nie zmienia gry. Po zakończeniu nowego spolszczenia localizer wykonuje ten sam etap bez osobnej komendy.

Zapis poza projektem respektuje wymagane zgody. Jeśli źródło jest niedostępne lub brakuje zgody na zapis, lekcja pozostaje w `docs/ENGINE-CASE.md` projektu, z informacją, że **nie trafiła centralnie**. Nie ma automatycznego commita ani synchronizacji Git toolboxa. Wspólne notatki trzeba scalać bez nadpisywania pracy innych sesji; zachowuj je przy aktualizacjach. Nieprzetestowane rozwiązanie pozostaje oznaczone jako niepotwierdzone.

## Sprawdzenie paczki

Testy instalatorów (Python 3, bez dodatkowych pakietów):

```sh
python3 -B -m unittest discover -s tests -v
```

Testy używają wyłącznie katalogów tymczasowych. Obejmują instalację i aktualizację, backupy i ich powtórzenia, zachowanie notesów, pliki ukryte, ścieżki ze spacjami/nawiasami, błędne argumenty, wskaźnik źródła, głębokie konflikty typów, dowiązania, hardlinki i niekompletną paczkę. Sprawdzają też, że testowa konfiguracja globalna pozostała nietknięta. Ten sam zestaw uruchamia się dla PowerShell, jeśli dostępne jest `pwsh` lub `powershell`; inaczej jest jawnie pomijany.

Po scaleniu wydania 2 sprawdzono `sh -n` i 26 testów instalatora Linux — wszystkie przeszły; 26 testów PowerShell pominięto z powodu braku interpretera. PowerShell przejrzano statycznie, bez potwierdzenia wykonania na Windows. Nie uruchomiono OpenCode ani gry. Zgodność lokalizacji plików oparto na dokumentacji V2; konkretne gry wymagają dobrania ekstrakcji/importu.

Dokumentacja: https://opencode.ai/v2/docs/agents · https://opencode.ai/v2/docs/skills · https://opencode.ai/v2/docs/commands · https://opencode.ai/v2/docs/config
