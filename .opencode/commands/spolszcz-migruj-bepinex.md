---
description: Przenieś gotowe spolszczenie Unity z instalatora delta do portable BepInEx
agent: localizer
subagent: false
---
Przepisz istniejące spolszczenie bieżącej gry Unity z instalatora delta/patchowanych plików na niezależny, przenośny plugin BepInEx. **Załaduj i wykonaj skill `migrate-bepinex` oraz `package`**, łącznie z `bepinex-plugin-development.md`. Zachowaj dotychczasowe tłumaczenia, zaakceptowane fonty i stare wydanie; nie tłumacz od nowa, nie wymagaj gotowej DLL od użytkownika ani nie pytaj o licencje fontów. Agent sam odtwarza dane z patchy (na kopiach i z właściwymi czystymi wejściami), pisze i kompiluje plugin C#, sprawdza polskie znaki, porównuje zakres i buduje nowy ZIP portable. Nie instaluj na żywej grze ani nie usuwaj starego wydania automatycznie. Na koniec podaj prawdziwe wyniki testów i ograniczenia.

Projekt, paczka lub dodatkowe wskazówki: $ARGUMENTS
