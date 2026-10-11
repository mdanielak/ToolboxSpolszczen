# generic

Szukaj istniejących en/pl CSV, JSON, XML, YAML, PO i katalogów locale. Najpierw użyj istniejącego mechanizmu językowego. Binarny strings to wskazówka, nie kompletna metoda ekstrakcji ani stabilny identyfikator. Ustal encoding, sposób ładowania i bezpieczny import. Dla własnego formatu przygotuj mały skrypt i zachowaj kopię EN. Nie twierdź, że gra używa silnika na podstawie pojedynczej DLL.

## MOAI/Lua i fonty — warunkowe lekcje Eastward

Przypadek: [Eastward, Steam build 13400350 / Windows x64](cases/eastward.md), prace offline na Linux. Nie traktuj formatu `.g`, PGF ani adresów EXE jako wspólnych dla wszystkich gier MOAI.

- Mapuj font od sceny/stylesheet przez indeks zasobów do rzeczywistego atlasu lub OTF. W Eastward atlas Pixel Operator i cztery kroje menu w ttf.g wymagały osobnych poprawek; obecność TTF lub poprawne ó nie dowodzi pokrycia PL.
- Przy rozszerzaniu atlasu zachowaj stare piksele, współrzędne i metryki, sprawdź wolne miejsce oraz parę deskryptor–tekstura. Zweryfikuj ponowny odczyt po imporcie i pełną interpunkcję, nie tylko 18 liter PL; Comicoro w tym projekcie odrzucono przez braki ASCII.
- OTF/CFF z 65 535 glifami nie pozwala zwyczajnie dopisać kolejnych. W trzech Noto tego buildu sprawdziło się użycie pustych, niekodowanych i niereferencjonowanych slotów; kontroluj również UVS/layout, słownik CFF i szerokości. Zachowaj dotychczasowe glify/tabele oraz warunki licencji. To nie uniwersalna zgoda na nadpisywanie CID.
- Przy dokładaniu konturów CFF sprawdź kierunek wypełnienia. W Serif bbox „I” obejmował szeryfy: użycie go jako grubości kreski dało za ciężkie „ł”. Poprawkę oceń wizualnie i kontroluj advance/LSB, nie tylko obecność w cmap.
- Widoczna litera może nadal rozcinać słowo: analizuj klasyfikator i shaper dokładnego buildu, niezależnie od pokrycia fontu. W Eastward statycznie wykazano brak 16 PL w klasie łacińskiej; patch PE przeszedł kontrole offline, lecz runtime pozostaje NIEPOTWIERDZONE. Nie przenoś kodu/adresów publicznego forka w ciemno.
- Rozdziel akceptację renderu offline, screenshot użytkownika z konkretnej sceny i test nowej wersji w grze. Nie rozszerzaj jednego dowodu na wszystkie fonty, layout lub wydanie; tekst może być również bitmapą albo występować równocześnie w JSON i packed sceny.
