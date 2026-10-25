# Unity → portable BepInEx (pierwszy wybór, jeżeli zgodne)

**Celem jest nakładka, nie wymiana całej gry.** BepInEx może uruchomić plugin DLL i zasoby PL, jednak nie tworzy tłumaczenia z niczego. Potrzebny działający hook lub plugin odczytujący słownik i w razie potrzeby fonty. Nie oznaczaj wydania jako sprawnego bez testu uruchomienia właściwego buildu.

## Dobór wersji

1. Ustal Mono vs IL2CPP, wersję Unity, Windows native vs Windows pod Protonem vs Linux native, 32/64-bit. Dobierz do nich **konkretną, oficjalną wersję BepInEx** i zgodny sposób bootstrapu. BepInEx 5 (Mono) i BepInEx 6/IL2CPP nie są zamienne; nie deklaruj jednej uniwersalnej paczki dla wszystkich platform.
2. Korzystaj z dystrybucji pobranej przez autora z wiarygodnego źródła i sprawdzonej w środowisku docelowym. Nie pobieraj nieweryfikowanych DLL i nie kompiluj ich jako zamienników; BepInEx i gra mogą mieć dodatkowe wymagania startowe, w tym ustawienia Wine/Proton.
3. **Agent sam tworzy plugin od zera:** wykonaj `bepinex-plugin-development.md` (analiza → kod C# → kompilacja → weryfikacja). Plugin i zasoby lokalizacji powinny być w `BepInEx/plugins/`. Jeśli projekt używa patchowania assetów, a użytkownik zlecił przejście z delt na BepInEx, wykonaj także `../../migrate-bepinex/SKILL.md`: zachowaj stare wydanie, odtwórz dane PL i opracuj hooki. Nie odmawiaj samej próby migracji tylko dlatego, że starszy instalator działa.
4. Nie dołączaj oryginalnych EXE/assetów gry ani binarnych fontów spoza zakresu uprawnień projektu. Zachowaj NOTICE/licencje BepInEx i zależności jeśli wymagane. Założenie zgody na prace lokalne eliminuje tylko powtarzalne pytania i audyty, nie techniczne testowanie paczki ani warunki dystrybucji.

## Generator nakładki (Python tylko u autora)

**Najpierw napisz i zbuduj plugin** według `bepinex-plugin-development.md`.
Sam pusty `BaseUnityPlugin` i poprawny ZIP nie są funkcjonalnym spolszczeniem.

Wzór plików źródła:

```
work/BepInEx-runtime/
    winhttp.dll                 # Windows: zależnie od oficjalnej dystrybucji
    doorstop_config.ini
    BepInEx/core/...dll
    ...                         # pełna dystrybucja, w tym notices
work/BepInEx-plugin/
    MojeSpolszczenie.dll
    data/pl.json
    MojeSpolszczenie/                 # opcjonalny katalog własnego pluginu
        MojeSpolszczenie.dll
        assets/PolskieFonty.bundle   # TYLKO własny zasób PL, jawnie dopuszczony
```

Dla Linux wymagany `run_bepinex.sh` w dystrybucji; źródła Windows i Linux nie należy mieszać. Generator nie pobiera runtime'u ani nie buduje pluginu, tylko waliduje i kompletuje wejścia **przygotowane w poprzednim etapie przez agenta**. To ograniczenie skryptu, nie zakresu obowiązków agenta.

```bash
mkdir -p package/installer package/dist
cp "<toolbox>/.opencode/skills/package/templates/bepinex-portable/build.py" package/installer/build.py
python3 package/installer/build.py --bepinex work/BepInEx-runtime \
  --plugin work/BepInEx-plugin --title "Tytuł Gry" \
  --platform win-x64-mono --output package/dist/TytulGry_PL_RC1.zip
```

### Własne AssetBundle PL — wyłącznie po jawnym dopuszczeniu

Jeżeli plugin **rzeczywiście potrzebuje własnego AssetBundle** (np. atlasu SDF/TMP lub fontu PL), agent go przygotowuje i integruje z kodem C#. Wolno go dołączyć, ale **nie** wolno kopiować do nakładki oryginalnych `.bundle` gry.

- Plik musi pochodzić z własnej lokalizacji i leżeć pod `work/BepInEx-plugin/<NazwaModa>/assets/...*.bundle`; w tym samym katalogu `<NazwaModa>/` musi istnieć skompilowany `<NazwaModa>/*.dll` (np. `Polonizacja/Polonizacja.dll` oraz `Polonizacja/assets/font-pl.bundle`). Dowolne `.bundle` w katalogu runtime BepInEx nadal są odrzucane.
- Dla tej paczki dopisz do komendy budowania **`--allow-pl-bundles`**. Bez flagi generator celowo odmawia pakowania nawet poprawnie umieszczonego `.bundle`. Flaga nie dowodzi pochodzenia zasobu; agent sam weryfikuje, że to jego własny wynik, zapisuje źródło i przepis integracji w `docs/PAKOWANIE.md` i uruchamia test w grze.
- Plugin ma jawnie ładować zasób spod `BepInEx/plugins/<NazwaModa>/assets/`, nie oczekiwać go w oryginalnych `*_Data` gry. Manifest zapisuje listę i hashe dołączonych PL AssetBundle.

### Bezpieczna kompozycja ZIP

Generator odrzuca kolizje nazw między runtime, pluginem i generowanymi `CZYTAJ_MNIE.txt` / `manifest.json`, również przy różnicy wielkości liter na Windows oraz konflikcie plik/katalog. Nie nadpisuje istniejącego ZIP ani `.zip.part`; aby ponowić przerwaną budowę, agent ustala pochodzenie pliku roboczego, a potem usuwa/zmienia jego nazwę **wyłącznie świadomie**. Po błędzie nowej budowy sprząta tylko plik roboczy utworzony przez tę budowę. Końcowy ZIP jest publikowany bez nadpisywania cudzego pliku.

Obsługiwane deklaracje: `win-x86-mono`, `win-x64-mono`, `win-x64-il2cpp`, `linux-x64-mono`, `linux-x64-il2cpp`. Ta deklaracja nie dowodzi poprawności architektury; agent ma ją potwierdzić z konkretnej dystrybucji. ZIP zawiera nakładkę do rozpakowania w katalogu gry, CZYTAJ_MNIE, `manifest.json` z hashami payloadu; osobny `.build.log` zostaje u autora. ZIP nie powinien zawierać folderu `GameFiles/` ani kopii EXE gry.

## Minimalne sprawdzenie

- Test jednostkowy kompozycji/ZIP (w tym lista wszystkich plików, brak symlinków, konfliktów nazw z uwzględnieniem Windows, ochrony `.zip.part`, ograniczeń AssetBundle i przypadkowych EXE).
- Próba uruchomienia z właściwą wersją gry: sprawdź log BepInEx, załadowanie pluginu, wszystkie polskie glify (TMP/font/atlas), dialogi i menu; osobno Steam/GOG i Proton, jeśli wydanie je obejmuje.
- Nie twierdź, że „portable = zero konfiguracji”: Linux i Proton mogą wymagać launch options; dodaj je do CZYTAJ_MNIE konkretnej gry.
- Przy kolejnej wersji sprawdź kolizje z innymi modami. Portable ZIP nie ma automatycznej deinstalacji ani backupu. Podaj sposób bezpiecznego cofnięcia i nie każ usuwać całego `BepInEx`.

**Fallback:** jeśli hook niemożliwy lub niestabilny, przejdź do delty na oryginalnych plikach albo istniejącego sprawdzonego instalatora. Zapisz techniczny powód w `docs/PAKOWANIE.md`.
