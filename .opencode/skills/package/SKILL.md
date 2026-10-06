---
name: package
description: Zbuduj prostą paczkę spolszczenia z instalatorami Windows i Linux/Steam Deck.
---

# package

Przygotuj package/ z payloadem lub patchem, instaluj.bat, INSTALUJ.sh i README.md. W razie potrzeby bat może uruchamiać prosty lokalny PowerShell. Instalator przyjmuje wskazany katalog gry lub działa po skopiowaniu do niego; nie wymagaj skanowania wszystkich dysków. Sprawdź proste ślady gry, zrób backup przed nadpisaniem i zachowaj pierwszy oryginalny backup przy ponownej instalacji. Kopiuj tylko potrzebne pliki, obsłuż spacje i pokaż błędy kopiowania. Bez hashy EXE, manifestów i pobierania zależności. Opcjonalnie dodaj odinstalowanie z backupu. Dobierz payload osobno do Windows/Proton i natywnego Linux; nie kopiuj Windowsowego winhttp.dll do natywnego Linux. Ustaw chmod +x INSTALUJ.sh i poinformuj w README, że po rozpakowaniu może być potrzebny chmod. Pakuj tylko zasoby możliwe do dystrybucji; preferuj patch, jeśli duże oryginalne archiwa nie powinny być dołączone. Przeprowadź jeden próbny install/uninstall na tymczasowym drzewie w projekcie, jeśli instalator nadpisuje zasoby. Test w grze oznacz jako wykonany dopiero po rzeczywistym uruchomieniu. Zbuduj ZIP i zapisz znane ograniczenia; commituj narzędzia i instrukcje, nie generowane duże archiwa.

## Punkt kontrolny wydania

Po rzeczywistym utworzeniu pierwszej paczki RC oraz pierwszej pełnej paczki utwórz lub uaktualnij docs/POSTEP.md. To dwa osobne punkty kontrolne, jeśli projekt przechodzi przez RC do pełnego wydania; jeśli od razu powstaje pełna paczka, nie twórz fikcyjnego wpisu RC. Zapisz krótko datę, wersję/typ wydania, ścieżkę paczki, zakres tłumaczenia, faktycznie wykonane testy i ich wyniki, znane ograniczenia oraz następny krok. Zachowaj stan akceptacji próbki/fontu i ważne nierozstrzygnięte kwestie. Nie uznawaj samego utworzenia ZIP za dowód kompletności ani testu w grze.

Nie twórz wpisu po nieudanej budowie, jakby paczka powstała. Przy wznowieniu sprawdź istniejący punkt kontrolny; nie dopisuj raportu każdej przebudowy lub następnej RC. Zapis POSTEP nie wymaga zatrzymania pracy ani pytania o kolejną zgodę. Nadal zapisuj krótki punkt wznowienia przed przerwą lub zmianą kontekstu.
