# ToolboxSpolszczen

Toolbox do tworzenia spolszczeń gier (EN→PL) przez agentów AI: wspólne skille, konfiguracje providerów i baza lekcji z ukończonych gier.

## Miejsca

**Toolbox**:
To repozytorium, jedyne źródło skilli, konfiguracji providerów i bazy lekcji; do gier trafiają jego kopie.
_Avoid_: projekt, repo narzędzi (bez dookreślenia)

**Katalog gry**:
Instalacja gry z oryginalnymi plikami, do której instaluje się toolbox; oryginałów się nie zmienia, a Gita się w nim nie zakłada.
_Avoid_: projekt, folder projektu

**Projekt spolszczenia**:
Repozytorium `<Gra>_PolishTranslation` z pracą nad jedną grą: tłumaczeniem, dokumentami procesu i plikami roboczymi.
_Avoid_: projekt (bez dookreślenia), repo gry

## Proces

**Spolszczenie**:
Pełny proces przekładu jednej gry od rekonesansu do oceny wydania, prowadzony skillem `spolszcz`.

**Kalibracja**:
Przekład 5–10% gry (interfejs i początek) wraz z review, który ustala glosariusz, tabelę postaci i styl przed przekładem reszty gry.
_Avoid_: próbka, pilotaż

**Bramka**:
Punkt procesu, w którym praca stoi do decyzji autora; są dwie: po kalibracji i po review całości.
_Avoid_: checkpoint, akceptacja

**Glosariusz**:
Tabela terminów EN→PL jednej gry, ustalana w kalibracji i zachowywana w bazie lekcji dla kolejnych części serii.
_Avoid_: słownik (to słowo zarezerwowane dla tego pliku)

**Review**:
Przegląd przekładu EN↔PL z tabelą proponowanych poprawek, o których decyduje autor na bramce.

**Ocena**:
Liczbowa ocena gotowego spolszczenia w skali 1–10, na próbce albo na całości przekładu.
_Avoid_: review (to osobny krok)

## Wydanie

**Paczka**:
Archiwum ZIP dla gracza, zawierające spolszczenie i instalator gracza.
_Avoid_: release, build

**Wydanie**:
Konkretna, nazwana wersja paczki (np. `Gra_PL_RC1`).
_Avoid_: paczka (gdy chodzi o wersję)

**Instalator gracza**:
Skrypty `instaluj.*` w paczce, które znajdują grę, zachowują oryginały i wgrywają spolszczenie.
_Avoid_: instalator (bez dookreślenia)

**Instalator toolboxa**:
Skrypty `instaluj-toolbox.*`, które kopiują toolbox do katalogu gry dla wybranych providerów.
_Avoid_: instalator (bez dookreślenia)

**Plugin BepInEx**:
Zawartość paczki dla gier na Unity, podmieniająca teksty i fonty w czasie działania gry; nie jest osobnym rodzajem wydania.

## Agenci

**Provider**:
Narzędzie agentowe, w którym prowadzi się spolszczenie: Antigravity, Codex CLI albo Claude Code.
_Avoid_: model, agent (gdy chodzi o narzędzie)

**Rola**:
Stały zakres odpowiedzialności w procesie: `translator`, `fonts`, `expert`, `reviewer` albo `helper`.
_Avoid_: agent (gdy chodzi o definicję)

**Subagent**:
Uruchomiona instancja roli albo wbudowany subagent providera (np. `research`, `Explore`), który nie jest rolą toolboxa.

**Orchestrator**:
Główna sesja providera, która prowadzi spolszczenie, uruchamia subagentów i otwiera bramki.
_Avoid_: główny agent, koordynator

## Baza lekcji

**Lekcja**:
Pojedyncza sprawdzona obserwacja z gry: metoda, pułapka albo poprawka, z zaznaczeniem, czy potwierdzono ją w grze.

**Lekcja lokalna**:
Lekcja zapisana w projekcie spolszczenia w trakcie pracy nad grą, która czeka na przeniesienie do toolboxa.
_Avoid_: notatka w grze

**Kopia toolboxa w grze**:
Zainstalowana w katalogu gry kopia skilli i bazy lekcji; służy wyłącznie do odczytu, a lekcje nigdy nie są w niej zapisywane.
_Avoid_: toolbox (bez dookreślenia), lokalny toolbox

**Wykorzystane lekcje**:
Zapis na starcie gry, które przypadki i glosariusze z bazy lekcji dopasowano, co z nich przejęto i czego nie przenosić.

**Przypadek**:
Zapis jednej gry w bazie lekcji, zbierający jej lekcje; gra zablokowana też jest przypadkiem, z takim wynikiem.
_Avoid_: case study, notatka gry

**Notes silnika**:
Wiedza o jednym silniku gier, wskazująca wszystkie przypadki na tym silniku.
_Avoid_: notatka silnika, dokumentacja silnika

**Seria**:
Gry, które dzielą świat, postacie lub terminologię: kolejne części, prequele, spin-offy oraz demo i pełna wersja tej samej gry. Nowa gra serii zaczyna od lekcji i glosariusza poprzednich.
_Avoid_: uniwersum, franczyza

**Indeks przypadków**:
Lista wszystkich przypadków, z której agent dopasowuje podobne gry na starcie nowego spolszczenia.

**Wnioski z review**:
Lekcje o jakości przekładu z review gry; trafiają do przypadku dopiero przez `spolszcz-lekcje`.
