<!-- Glosariusz gry Ion Fury: kopia z projektu (translation/glossary.md), 1.0.0-rc11, 2026-11-16. Źródło prawdy pozostaje w projekcie gry. -->

# Glosariusz — Ion Fury (EN → PL)

Stan: 1.0.0-rc11, 2026-11-16. Źródło prawdy: `translation/pl/` (CON, fury.def, menu.def).

## Zasady
- **Shelly Harrison („Bombshell”)** — kobieta: formy żeńskie wszędzie, także w komunikatach kodów („oszustka!”).
  Oddział GDF przez radio zwraca się do niej „pani pułkownik” (forma pani: „Musi się pani…”);
  Heskel, porady i komunikaty gry — na „ty”.
- **Ton:** akcja z przymrużeniem oka, kalambury w nazwach poziomów oddawać grą słów, nie dosłownie.
- **Klawisz USE** w podpowiedziach: zawsze „UŻYJ” (jak nazwa funkcji „Użyj/Otwórz”).
- **Nazwy funkcji sterowania** (`definegamefuncname`) zostają EN — są kluczami w `fury.cfg`;
  polskie etykiety tylko w `localization` fury.def.
- **Znaki:** bez półpauzy „–” i cudzysłowów „” w tekstach gry (fonty nie mają glifów) — używaj „-” i `\"`.
- Nazwy własne broni zachowane: Loverboy, Penetrator. Dr Heskel, Neo D.C.

## Tabela

| EN | PL | Uwagi |
|---|---|---|
| Electrifryer | Elektrosmażalnik | „Quick Swap Electrifryer” → „Szybka zmiana na elektrosmażalnik” |
| Loverboy | Loverboy | odmiana: Loverboya |
| Disperser | Rozpylacz | shells → amunicja śrutowa |
| Penetrator | Penetrator | flechettes → igły |
| Ion Bow | Łuk jonowy | quiver → kołczan |
| Bowling Bomb | Bomba kręglarska | |
| Clusterpuck | Krążek kasetowy | |
| Chaingun | Działko obrotowe | |
| Light / Medium / Heavy armor | Lekki / Średni / Ciężki pancerz | armor fragment → fragment pancerza |
| MedKit | Apteczka | |
| cultist | kultysta | |
| God Mode | Nieśmiertelność | |
| Skill | Poziom trudności | |
| Horde | Horda | |
| Bombardier mode | Tryb bombardiera | Bombardier Trial → Próba bombardiera |
| USE (klawisz) | UŻYJ | |
| Capital Offense | Zbrodnia stołeczna | epizod główny (gra słów capital) |
| Reformation Plaza | Plac Reformacji | |
| Countryside Carnage | Rzeź na prowincji | |
| Heskel's House of Horrors | Dom grozy Heskela | |
| First Blood / Wanton Carnage / Ultra Viscera / Maximum Fury | Pierwsza krew / Bezwzględna rzeź / Ekstremalna jatka / Maksymalna furia | poziomy trudności |
| Key Configuration | Konfiguracja klawiszy | |
| Relentless / Insane difficulty | Poziom bezwzględny / Poziom obłędny | opisy w menu: „Poziom łatwy/średni/trudny/…” |
| Quick Save / Quick Load | Szybki zapis / Szybki odczyt | F6 / F9; F3 „Odczyt gry” |

## Długość tekstu
Ramki mają stałą szerokość (tekst nie jest zawijany). Sprawdzaj `tools/fonts/textwidth.py`; dialogi radiowe ≤ 383 jednostek (~30 znaków).
