# godot

Rozpoznanie: .pck, project.godot lub PCK osadzony w EXE. Szukaj CSV/PO/.translation i wywołań tr(). Narzędzia ekstrakcji zależą od Godot 3/4 i formatu importu. Sprawdź fonty dynamiczne, bitmapowe i fallback. Przygotuj zgodną paczkę/resource override, jeśli gra go obsługuje; nie zakładaj automatycznego wczytania dowolnego PCK.

Sprawdzone w Godot 3.5.1 (Cassette Beasts, PCK v1 „GDPC”):
- Lista `locale/translations` w `project.binary` (ECFG) decyduje o wczytaniu
  `.translation`; dopisanie `_pl` bez tego wpisu nie zadziała.
- PHashTranslation można przebudować z zachowaniem kluczy EN i hash_table;
  zmieniają się offsety/rozmiary, teksty są smaz. Weryfikuj round-trip.
- Builder PCK wyrównuje wpisy do 16 B; między wpisami powstają odstępy.
  Delta/rekonstrukcja musi je odtworzyć, inaczej plik wychodzi krótszy.
- Część paczek ma wyzerowane MD5 wpisów — wtedy porównuj bajty, nie skrót.
- DLC jako osobny PCK + `metadata.tres`: sprawdź, jak loader gry rejestruje
  tłumaczenia (`TranslationServer.add_translation`), zanim patchujesz listę.
- Przy ~1 GB PCK preferuj instalator delta (segmenty + SHA-256) zamiast
  pełnego payloadu; testuj instalację i deinstalację na kopii gry.

Pełny przypadek: [Cassette Beasts](cases/cassette-beasts.md) — Godot 3.5.1,
11 616 wierszy, font bitmapowy Archaniołów, DLC; runtime NIEPOTWIERDZONE.
