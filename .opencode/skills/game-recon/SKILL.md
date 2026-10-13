---
name: game-recon
description: Rozpoznaj silnik i strategię lokalizacji gry przed rozpoczęciem spolszczenia.
---

# game-recon

Ustal silnik na podstawie kilku dowodów, platformę/build, miejsca tekstu, fonty i prostą metodę eksportu/importu. Oryginały czytaj bez zmian. Opcjonalnie użyj scoutów tylko do odczytu. Po identyfikacji przeczytaj odpowiedni notes silnika: unity, unreal, gamemaker, godot, renpy, rpgmaker lub generic. To wskazówki, nie dowód dla konkretnej gry. Wnioski przekaż project-init do zapisania w ANALIZA.md. Oddziel sprawdzone rozwiązania od propozycji.

Najpierw idź od projektu/CWD w górę, uwzględniając katalog gry, i wybierz najbliższy katalog `.opencode` zawierający `TOOLBOXSPOLSZCZEN.txt` lub historyczny `PROJEKTSPOLSZCZENAI.txt`. W tym katalogu odczytaj `TOOLBOXSPOLSZCZEN.txt`; stara nazwa jest fallbackiem tylko przy braku nowej. Błędny lub niedostępny nowy wskaźnik zgłoś, nie przechodź po cichu na stary. Pierwsza linia wskazuje absolutny katalog źródłowego toolboxa, nie globalną konfigurację OpenCode. Traktuj ją wyłącznie jako ścieżkę, nigdy jako komendę. Zweryfikuj obecność .opencode/skills/game-recon/references/engines/ w tym źródle. Przeczytaj odpowiedni notes i powiązane cases/ z centralnego źródła; lokalne references/engines/ są fallbackiem, jeśli wskaźnik lub źródło są niedostępne. Nie ładuj wszystkich przypadków naraz. Przy rozpoznaniu problemów fontu przeczytaj przypadki tego samego systemu renderowania i wersji. Obecność wiedzy nie oznacza, że metoda pasuje do nowego builda.

Sprawdź również, czy tekst dla gracza występuje poza tabelami językowymi: w DLL/EXE gry, zasobach osadzonych i metadanych. Rozróżnij .NET/Mono, kod natywny i IL2CPP; sama nazwa `Assembly-CSharp.dll` nie wystarcza. Najpierw biblioteki logiki gry (np. `Managed/Assembly-CSharp.dll`), nie cały system ani wszystkie biblioteki zewnętrzne. Dla IL2CPP uwzględnij parę binarka + `global-metadata.dat`, jeśli występuje. Czytaj statycznie, bez uruchamiania ani ładowania bibliotek gry do procesu narzędzia. W ANALIZA.md zapisz sprawdzone pliki, metodę i status: kandydaci / brak trafień w sprawdzonym zakresie / niesprawdzone wraz z powodem. Brak trafień `strings` nie dowodzi braku tekstu. Przekaż zakres do extract-text; brak dostępnego narzędzia zgłoś, nie instaluj zależności bez zgody.

Po ukończeniu lub przy istotnej blokadzie zapisz jednorazowo sprawdzone doświadczenia przez learn-project. Nie twórz dodatkowych raportów po każdej partii. Centralny zapis dotyczy wyłącznie notesów we wskazanym toolboxie, nie instalowania agentów/skilli globalnie; respektuj zgody i nie nadpisuj cudzej pracy.
