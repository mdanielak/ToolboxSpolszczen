# Wzorzec: Beacon Pines PL RC5

Wskazany przez użytkownika jako dobry flow. Odczyt 2026-10-11 z `Beacon Pines_PolishTranslation/package/installer/`, `package/build.py` i `package/dist/BeaconPines_PL_RC5/`. To samodzielna notatka — skill nie wymaga dostępu do tamtego projektu. W tej analizie nie uruchamiano instalatorów ani gry.

## Co przenosić

- Jeden generator `package/build.py`, źródła/szablony `package/installer/`, folder i ZIP wersji pod `package/dist/`. Generator odmawia nadpisania wydania. Dane gry i wersję podstawiaj do wszystkich plików, nie tylko nagłówka.
- Czytelny katalog odbiorcy: `CZYTAJ_MNIE.txt`, `GameFiles/` i wejścia instalacji/odinstalowania BAT, PS1, SH. Bez dodatkowych raportów i zbędnego helpera.
- Tutaj `GameFiles/` zawiera pełne zmienione zasoby w ścieżkach względem gry, nie delty. W nowym projekcie najpierw oceń rozmiar i prawa dystrybucji; duże archiwa mogą wymagać patchy.
- Flow: zamknij grę → rozpakuj całość w dowolnym miejscu → uruchom instalator → wykryj Steam lub wskaż katalog → uruchom grę we wskazanym języku. Cofanie przez odinstalator właściwej wersji.
- Krótkie CZYTAJ_MNIE: opis gry, zakres i jawny status RC/ograniczenia, kroki Windows i Linux/Proton, wymagania, cofnięcie. Szczegóły testów zostają w projekcie.
- Lista zasobów i SHA256 wbudowane w instalatory, kontrola payloadu, pierwsze backupy, odmowa nadpisania nieznanego stanu. Bez deklaracji transakcji całej paczki.

## Czego nie kopiować bez sprawdzenia

AppID, slotu English, nazw zasobów, liczników tłumaczenia, wersji RC5 ani opisów nieprzetestowanych platform do innej gry. W źródłowym CZYTAJ_MNIE nagłówek miał `@@VERSION@@`, ale status w treści zawierał stałe RC5 — w nowych generatorach aktualizuj oba.

SH korzysta z hardlinka do publikacji gotowej kopii backupu; wymóg hardlinków dotyczy tej implementacji, nie każdej paczki. Skrypty nie sprawdzają procesu gry; wymagają jej zamknięcia. Uproszczone rozpoznanie Steam/VDF i sam odczyt skryptów nie potwierdzają wszystkich wariantów Steam ani pełnej zgodności z kontraktem. Zachowaj zasady ochrony plików z `installer-contract.md`, nie powielaj błędów wzorca.
