# Enigma of Fear — Unity 6000.3.21f1 / IL2CPP, I2 Localization, TMP SDF + DXT1/DXT5 (2026-11-15)

Studio / seria: Dumativa, Cellbit / Nuuvem Inc. (seria *Ordem Paranormal*)  
Silnik: Unity 6000.3.21f1 (Unity 6), IL2CPP x64 Windows / Proton  
Tekst: I2 Localization (`I2Languages` MonoBehaviour, PathID 101412 w `resources.assets`, 18 854 termy), Slot 1 (`en-US`) z nazwą „Polski”  
Fonty: TextMeshPro SDF (`Exo2-Bold SDF`, `merriweather.light SDF` strumieniowane z `.resS`) + 158 wektorowych TTF/OTF  
Glosariusz: `glossary/references/enigma-of-fear.md`  
Źródło: Enigma of Fear_PolishTranslation, 2026-11-15; Stan: ukończone (tekst 100%, fonty 100%, grafika 100%), odczyt wsteczny i weryfikacja binarna ✔.

## Silnik i system lokalizacji (I2 Localization w Unity 6 IL2CPP)
- **Struktura bazy tekstu:** Obiekt `I2Languages` (PathID 101412 w `resources.assets`, 14,8 MB, 18 854 termy × 10 języków).
- **Pułapka UnityPy na Unity 6 IL2CPP:** Próba serializacji `obj.save()` lub `env.save()` na pozbawionym typetree obiekcie I2 powoduje korupcję tabeli lub błąd `ValueError: Expected to read 0 bytes, but only read N bytes`.
- **Sprawdzone rozwiązanie:** Dedykowany, bezstratny kodek binarny (`tools/i2_tool.py`) operujący bezpośrednio na strumieniu bajtów I2 (round-trip 100% bajtowo identyczny, 14 803 916 B).
- **Zasada dwujęzycznego źródła:** EN dostarcza strukturę zdań i formatowanie tagów TMP, natomiast oryginalny PT-BR weryfikuje intencje autorów i nomenklaturę uniwersum.
- **Ochrona zasobów stałych:** Wyizolowanie i nienaruszanie 12 160 wpisów nagrobków wspierających z Kickstartera (`Tumbas/`) oraz 58 ścieżek assetów (`Fontes/`).

## Fonty TextMeshPro SDF i strumieniowanie z .resS
- **Lokalizacja atlasów SDF:** W Unity 6 atlasy TextMeshPro SDF nie są w całości osadzone wewnątrz pliku `.assets`, lecz ich mipy pikseli leżą w ogromnym pliku strumieniowym `resources.assets.resS` (9,1 GB).
- **Wstrzykiwanie znaków diakrytycznych:** 18/18 polskich znaków (`ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ`) wstrzyknięto bezpośrednio do atlasów i tabel znaków w `resources.assets` oraz `resources.assets.resS` na wyliczonych offsetach (m.in. `Exo2-Bold SDF` i `merriweather.light SDF`).
- **Fonty postaci:** Gra używa 158 unikalnych krojów (pisma odręczne postaci: Oswald, Alan, Sofia, Lethicia, bóstwa, maszynopisy). Wszystkie wyekstrahowano i spatchowano glifami PL do folderu roboczego.

## Grafika: Rekwizyty 3D, kalkomanie kultu i dokumenty
- **Pułapka zapisu wielkich assetów:** Użycie `UnityPy.save()` lub `env.file.save()` na Unity 6 zeruje obiekty lub uszkadza plik `resources.assets` (1,99 GB) i `resources.assets.resS` (9,14 GB).
- **Sprawdzone rozwiązanie I/O:** Bezpośrednie modyfikowanie wycinków binarnych na dysku (`open(..., 'r+b')` + `seek(offset)` + `write(data)`), z paddingiem kolumny komentarza I2 do exact `delta=0` (brak przesunięcia offsetów kolejnych 29 274 obiektów).
- **Pułapka czarnych obwódek w decalach (kredowe napisy kultu):** Shading kalkomanii (decals) w Unity mnoży kolor bazowy z RGB tekstury, a kanał alfa traktuje jako krycie. Rysowanie tekstu na przezroczystej czerni `(0, 0, 0, 0)` powoduje powstawanie ciemnych obwódek i kwadratowych artefaktów wskutek filtrowania dwuliniowego. Rozwiązanie: jednolity kredowobiały kolor w całym kanale RGB `(255, 251, 255)` i renderowanie napisu wyłącznie w kanale Alpha `(0..250)`.
- **Decyzja o dokumentach (Evidencias):** Oryginalne 239 stron zachowano w fabrycznym, bogatym renderze 3D (z pieczęciami, siatkami i portretami agentów), ponieważ czytanie w grze opiera się w 100% na oknie inspekcji TMP, które jest w pełni przetłumaczone.
- **Zakres modyfikacji graficznych:** 13 wyselekcjonowanych rekwizytów 3D, kopert, fotografii, sekretnych warstw UV i kredowych decalów.

## Pakowanie: Chirurgiczny instalator delta (11,6 MB zamiast 11,1 GB)
- **Dlaczego delta:** Pliki gry zajmują 11,13 GB. Pełny instalator kopiujący wymagałby pobierania ~11 GB.
- **Payload:** 18 wyselekcjonowanych wycinków binarnych o łącznej objętości 55 MB, spakowanych do ZIP 11,65 MB.
- **Multiplatformowość:**
  - Windows: `instaluj.bat` -> `instaluj.ps1` (natywny `[System.IO.FileStream]`, brak zależności od Pythona).
  - Linux / Steam Deck: `./instaluj.sh` -> `patcher.py`.
- **Bezpieczeństwo:** Kopia zapasowa modyfikowanych wycinków (~57 MB) w `Enigma_Data/.enigma-of-fear-pl-backup/`. Czyste odinstalowanie przywraca fabryczny stan plików co do bajta.
