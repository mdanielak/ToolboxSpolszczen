# Batman: The Enemy Within — Telltale Tool T3

## Warunki i wynik
- Steam AppID 675260, build 4499028, Windows x64, Batman2.exe, DX11.
- Projekt: Batman The Enemy Within_PolishTranslation; instalacja RC9, 23 archiwa.
- Docelowy slot: English. Nie zmieniać go na French jako obejścia problemów integracji.
- Użytkownik potwierdził działające PL, naprawione menu, ekran startowy i po RC9 Batjaskinię (2026-10-31).
- To dowód dla sprawdzonych ekranów; pełne przejście pięciu odcinków nie zostało potwierdzone.

## Ekstrakcja i rzeczywisty zakres
- Zasoby .ttarch2 (oryginały ECTT); teksty w plikach *_english.landb, zwykle 6VSM.
- ttarchext 0.3.1a, profil gry 64; eksport: `ttarchext.exe -o -f "*_english.landb" 64 ARCHIWUM KATALOG`.
- Import .landb przez TTG Tools / TTG_Tools.Texts.LandbWorker, z zachowaniem oryginalnego szablonu.
- Pierwszy eksport 101 tabel / 26651 rekordów z bazowych archiwów był NIEKOMPLETNY dla runtime.
- Inwentaryzuj wszystkie kopie nazw zasobów w katalogu gry i Archives/, także aktualizacje i wariant Noir.
- PC_205_Menu/Proj/UI zawierały 15 dodatkowych lub nowszych tabel: 3606 kluczy, 3595 niepustych.
- Część ID w nowszym ui_text/kodeksie wskazywała inny EN niż w bazie. Nie przenosić PL po samym ID.
- Odzysk istniejącego przekładu: dokładny EN i zgodny kontekst; nowe warianty wymagają tłumacza.

## Priorytety zasobów — sprawdzona poprawka
- Podmiana bazowych archiwów przechodziła kontrolę hashy, lecz menu nadal wyświetlało EN.
- Późniejsze Archives/BAT2_pc_PC_P3_Menu, PC_P4_Menu i PC_Noir_Menu zawierają ui_menu_english.landb.
- Uzupełnienie tych nakładek dało polskie menu (potwierdzenie użytkownika po RC5).
- Kopiowanie skompilowanej tabeli bazowej do nowszych wariantów pozostawiało dwa puste wpisy menu.
- Kompilacja każdego wariantu na JEGO oryginalnym .landb zachowała metadane i dodatkowe rekordy P4.
- Po RC6 użytkownik pokazał widoczne Odcinki i Przepustki sezonowe.
- Click to Begin pochodziło z Archives/BAT2_pc_PC_Noir_Boot_compressed.ttarch2, nie tylko bazowego Boot.
- Kodeks miał kolejną kopię w Archives/BAT2_pc_PC_P4_UI_compressed.ttarch2 (15 nowych wariantów EN).
- Batjaskinia ma 7 kopii env_batcavemenu_english.landb: baza Batman201 i aktualizacje 202/203 Menu,
  204 Menu/BAT201, 205 Menu/BAT201. RC8–9 objęły wszystkie; poprawka dotyczy całych tabel.
- Nazwy archiwów i ścieżki ustalaj z istniejących plików; nie zgaduj root vs Archives.
- Słowo French znalezione w binarnym prefs.prop NIE dowodzi wyboru języka — może być elementem listy.

## Walidacja, fonty i wydanie
- Zachować oryginały i pełne metadane każdej wersji tabeli; nigdy przebudowa z cudzej wersji jako skrót.
- Kontrola parsera/tagów to osobny dowód od importu, ładowania zasobów i testu gry.
- Zweryfikowano roundtrip 26651 bazowych wpisów bez różnic; sam ten wynik nie wykrył brakujących nakładek.
- Rebuild: `ttarchext.exe -o -b 64 WYNIK.ttarch2 STAGING`; NCTT/4ATT sprawdzono w tym buildzie w runtime.
- Fonty bazowego Project_txmesh nie obejmowały pełnego PL; 12 fontów z RussianProject_font miało 18/18 znaków.
- Zastosowano te fonty w Project_txmesh; polskie znaki widoczne na zrzutach użytkownika.
- LandbWorker/process exit i komplet plików wynikowych muszą zatrzymywać build przy błędzie.
- Zapis JSON: serializacja i UTF-8 do pamięci przed otwarciem celu; najlepiej atomowa podmiana i backup.
- Niepoprawny surogat w potoku PowerShell→Python wcześniej wyzerował plik; odzyskano go z backupu.
- Kopiujący instalator toolboxa zapewnia hashy, backupy i cofanie; Windows install/uninstall sprawdzono na kopii.
- Mało miejsca zablokowało cofanie; przygotowanie, snapshoty i ZIP wymagają miejsca ponad sam payload.
- Generator ZIP na Windows wymaga `relative_to(...).as_posix()` przy odczycie nazw wpisów.
- Oznaczenia review po odzysku mogą odbiegać od danych: przed ponownym apply porównaj cały wynik z backupem.
- Promocyjne teksty/bitmapy pozostają osobnym zakresem (m.in. MORE FROM DC/TELLTALE, NEW!, Join the Conversation!).
- Linux/Steam Deck i kompletne przejście fabularne: NIEPOTWIERDZONE. Nie rozszerzać potwierdzenia użytkownika.
