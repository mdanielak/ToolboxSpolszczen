# Wzorzec: Bloomtown 0.9-rc6

Stan odczytany 2026-10-06 z projektu `Bloomtown_PolishTranslation`. To źródło doświadczeń, nie zależność wykonawcza skilla. Skill ma działać również bez tego projektu. Nie kopiuj jego AppID, numeru buildu, nazw zasobów, suffixów, liczników ani binariów do innych gier.

## Materiały źródłowe w projekcie gry

- `tools/build_rc6.py`: folder/ZIP, kontrola payloadu, lokalny toolchain Go, kompilacja statycznego helpera, kodowania, źródła i licencja Go.
- `tools/rc6/`: wejścia instalacji/cofania BAT, PS1 i SH oraz skrócone `CZYTAJ_MNIE.txt` użytkownika.
- `tools/rc6_installer.go`: preflight, odtwarzanie delt, niezależna lista ścieżek, pierwszy backup i obsługa pozostałych tmp.
- `tools/rc6_discovery.go`: wykrywanie bibliotek Steam/Flatpak, wybór katalogu i potwierdzanie innego buildu/źródła.
- `tools/rc6_io_linux_amd64.go`: postęp, heartbeat, blokada i grupowanie `syncfs` (ABI linux/amd64).
- `tools/build_package.py`, `package/apply_patch.py`: wcześniejsze tworzenie i odtwarzanie delt; Python był potrzebny odbiorcy starych paczek Linux, nie RC6.
- `docs/PAKOWANIE.md`, `docs/POSTEP.md`: najnowsze korekty, dowody i ograniczenia. Starsze wpisy opisują historię, nie zawsze bieżący stan.

## Co zachować jako wzorzec

- Wersjonowany folder i ZIP z `GameFiles/`, polskimi wejściami instalacji/cofania oraz jedną krótką instrukcją.
- Rozdzielenie narzędzi autora od wymagań odbiorcy: lokalny Python/Go buduje paczkę; Linux odbiorcy używa statycznego helpera, Windows systemowego PowerShell 5.1+.
- RC6 zmieniał instalator, nie zasoby: 62 patche porównane bajtowo z RC2. Najnowsza paczka dystrybucyjna nie oznacza najnowszej wersji zainstalowanej w grze; lokalna gra pozostała RC2.
- Brak skanowania dysków. Wykrywanie bibliotek Steam, w tym Flatpak i dodatkowych bibliotek; AppID i `installdir` z metadanych; ręczna ścieżka non-Steam.
- Automatyczny wybór jedynej gry, wybór przy wielu, ręczna ścieżka przy braku. Osobna zgoda na próbę przy innym/nieznanym buildzie lub źródle, nigdy obejście kontroli wyników.
- Pierwsze backupy zachowane, poprawne wyniki pomijane przy ponowieniu, jawny postęp i bezpieczne traktowanie znanych pozostałości tmp.
- Odczyt najnowszych poprawek instrukcji użytkownika, nie przywracanie starego szablonu przy kolejnej budowie.

## Format delta — opis istniejącego rozwiązania

Gzip z treścią `BTPLD001`: magic 8 B, rozmiary źródła i wyniku (uint64 little-endian), SHA256 źródła i wyniku (po 32 B), następnie operacje `C` (offset uint64 + długość uint32), `A` (długość uint32 + bajty), `E` (koniec). Wszystkie liczby little-endian. Wymagane są kontrola granic/limitów, pełny odczyt gzip i sprawdzenie rozmiaru/SHA wyniku, a także odrzucenie nieoczekiwanych danych po końcu strumienia operacji.

To opis kompatybilności, nie polecenie tworzenia nowego formatu dla każdej gry. Nie nazywaj innego formatu tym samym magic. Hashe dotyczą patchowanych zasobów, nie EXE; w dystrybucji nie było osobnego manifestu. Robocza lista integracji pozostawała w projekcie, a Linux miał niezależną listę ścieżek wkompilowaną do programu.

## Co faktycznie sprawdzono według dokumentacji projektu

- Budowę statycznego ELF Linux/amd64, składnię SH i odczyt ZIP.
- Instalację/ponowienie/cofanie na lokalnej kopii ze spacjami, kontrolowanym HOME i symulacją Steam Flatpak/dodatkowej biblioteki, przy PATH bez Python/Go i zamkniętym stdin dla zgodnego buildu z jedną grą.
- 62/62 wyników, pierwszych backupów i przywróceń; przy ponowieniu niezmienione inode/mtime/SHA zasobów i backupów.
- Po korekcie RC6: dodatkowy cykl z czterema sztucznymi pozostałościami tmp, w tym hardlinkiem do pierwszego backupu; zachowanie backupu i poprawne cofnięcie.

To odczyt wcześniejszych dowodów, nie ponowne wykonanie tych testów podczas tworzenia skilla.

## Ograniczenia, których nie wolno przemilczeć ani kopiować jako standard

- Windows/PowerShell nie wykonano. Tamtejszy instalator nie miał niezależnej kontroli kompletu payloadu. Nowy instalator powinien ją mieć na obu platformach.
- Nie testowano rzeczywistego Steam Deck/SD, działania klienta Flatpak, heartbeat podczas rzeczywistego zastoju ani przerwania zasilania. Pomiary lokalne nie dowodzą szybkości SD.
- Linux wymagał hardlinków (np. ext4/btrfs; nie FAT/exFAT), nie zapewniał transakcji całej paczki ani rollbacku. Blokada RC6 nie obejmowała RC5 ani gry. Sprzątanie tmp nie naprawiało brakujących/uszkodzonych zasobów.
- `syncfs` używał syscall 306 dla linux/amd64; nie wolno przenosić tej liczby na dowolną architekturę.
- Kopia źródeł Go i licencja runtime nie rozstrzygały licencji zasobów gry/fontów. Nie potwierdzono gotowości do publicznej dystrybucji.
- Oddzielne `build_rcN.py`, wpisane na sztywno 62 pliki i lokalna ścieżka toolchaina były szczegółami projektu, nie docelowym wzorcem uniwersalnego generatora.

Uogólniony kontrakt i checklistę stosuj z `../SKILL.md` oraz `installer-contract.md`, zamiast przepisywać cały historyczny instalator bez przeglądu.
