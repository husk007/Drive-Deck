# Raport końcowy biblioteki tapet Drive Deck

Autor: huSk. Data: 25.12.2026.

**Biblioteka jest kompletna: 53 z 53 scen i materiały wspólne mają końcowe QA = DONE.** To odbiór grafik. Animacji, aplikacji i ekranu samochodu nie sprawdzano.

## Stan

| Zakres | Sceny | Rekordy | DONE | N_A |
|---|---|---|---|---|
| assets-v1 | 49 | 610 | 566 | 44 |
| lokalne | 4 | 48 | 48 | 0 |

N_A nie oznacza wykonanej pracy. To etapy, których treści nie ma w kadrze: TRUNKS 12, SPRING 5, SUMMER 5, AUTUMN 5, WINTER 5, LIGHT 12. Powód każdego wyłączenia zapisuje [catalog.json](catalog.json). Tam jest też lista wszystkich niewykonanych plików, razem z tymi z etapów N_A. Najczęstsze to `crowns_winter_front.png` (50), `crowns_winter_back.png` (39), `water_mask.png` (37), `trunks_back.png` (33).

## Sprawdzenie plików

Sprawdzono osobny klon rewizji `58e612d` skryptem `scripts/wallpapers/verify_library.py`:

- 2289 plików (1.69 GB): rozmiar i pełne SHA-256 zgodne z rejestrami i manifestami;
- 54 paczki ZIP: poprawne (53 sceny i materiały wspólne);
- `audit_assets.py`: 614 zadań, 0 błędów technicznych;
- złożenia letnie i zimowe wszystkich 53 scen obejrzano razem jako miniatury; pełne kadry każdej sceny oceniano przy jej odbiorze.

W rejestrze zostało 20 dawnych wpisów, które zastąpiła nowsza wersja pliku, i 8 dawnych kandydatur bez pliku w repozytorium. Żaden etap ich nie wymaga. Dziewięć listopadowych arkuszy i prób ma w `CANDIDATES.json` stary status REVIEW; nie są wymaganym wynikiem.

## Licencje

38 scen zawiera przeróbki zdjęć na licencji CC BY-SA. Przy publikacji trzeba podać autorów, link do licencji i informację o zmianach, a przeróbki udostępniać na tej samej licencji. Listę zawiera plik `LICENSES.txt` w każdej paczce i pole `license_summary` w katalogu. Warstwy bez cudzych zdjęć mają: Kraków, Sukiennice; Wrocław — Stary Ratusz; Poznań, Ratusz; Szczecin — Wały Chrobrego; Opole, ratusz; Kielce, Pałac Biskupów Krakowskich; Legnica — Kramy Śledziowe; Beskidy, Babia Góra; Karkonosze, Śnieżne Kotły; Bałtyk, plaża i wydmy Słowińskiego Parku Narodowego; Mazury, jezioro Śniardwy od strony Łuknajna; Kaszuby — Jezioro Ostrzyckie z Jastrzębiej Góry; Puszcza Białowieska — naturalny starodrzew i martwe drewno; Roztocze — Stawy Echo w Zwierzyńcu; Mazowsze, głowiaste wierzby przy polnej drodze. Złożenia podglądowe używają też materiałów wspólnych, które mają własne licencje.

## Ograniczenia

- Grafiki mają 1672 × 941 px, a nie preferowane 2048 × 1152.
- Podglądy to nieruchome złożenia. Nie dowodzą działania animacji ani renderera.
- Przyjęte drobne wady każdej sceny wymienia jej `qa_report.json`.
- Nowych scen nie włączono do aplikacji; to osobna praca.

## Sceny

| Scena | Zestaw | Etapy DONE | Etapy N_A | Wyłączone pliki |
|---|---|---|---|---|
| Żyrardów, ulica Hiellego | assets-v1 | 12 | — | 7 |
| Żyrardów, kościół Matki Bożej Pocieszenia | assets-v1 | 12 | — | 7 |
| Warszawa, Pałac Kultury i Nauki | assets-v1 | 12 | — | 3 |
| Kraków, Sukiennice | assets-v1 | 7 | TRUNKS, SPRING, SUMMER, AUTUMN, WINTER | 20 |
| Gdańsk — Żuraw od Motławy | assets-v1 | 11 | TRUNKS | 12 |
| Wrocław — Stary Ratusz | assets-v1 | 7 | TRUNKS, SPRING, SUMMER, AUTUMN, WINTER | 20 |
| Poznań, Ratusz | assets-v1 | 7 | TRUNKS, SPRING, SUMMER, AUTUMN, WINTER | 20 |
| Łódź, Rynek Manufaktury | assets-v1 | 12 | — | 10 |
| Katowice, Spodek | assets-v1 | 12 | — | 11 |
| Gdynia, Dar Pomorza | assets-v1 | 12 | — | 12 |
| Szczecin — Wały Chrobrego | assets-v1 | 7 | TRUNKS, SPRING, SUMMER, AUTUMN, WINTER | 19 |
| Bydgoszcz — spichrze przy Grodzkiej nad Brdą | assets-v1 | 12 | — | 6 |
| Toruń, Ratusz Staromiejski | assets-v1 | 12 | — | 7 |
| Lublin — Brama Krakowska | assets-v1 | 12 | — | 8 |
| Rzeszów, ratusz | assets-v1 | 12 | — | 7 |
| Białystok, Pałac Branickich | assets-v1 | 12 | — | 7 |
| Olsztyn — Zamek Kapituły Warmińskiej od Łyny | assets-v1 | 12 | — | 3 |
| Opole, ratusz | assets-v1 | 11 | TRUNKS | 13 |
| Kielce, Pałac Biskupów Krakowskich | assets-v1 | 11 | TRUNKS | 13 |
| Radom, dawny ratusz | assets-v1 | 12 | — | 7 |
| Częstochowa, Jasna Góra | assets-v1 | 12 | — | 8 |
| Bielsko-Biała — ratusz | assets-v1 | 12 | — | 7 |
| Gliwice — maszt radiostacji | assets-v1 | 12 | — | 7 |
| Zabrze, wieża ciśnień | assets-v1 | 12 | — | 7 |
| Sopot — molo | assets-v1 | 12 | — | 2 |
| Elbląg, Brama Targowa | assets-v1 | 12 | — | 7 |
| Kalisz, ratusz | assets-v1 | 12 | — | 7 |
| Gorzów Wielkopolski, katedra | assets-v1 | 12 | — | 7 |
| Zielona Góra, ratusz | assets-v1 | 12 | — | 7 |
| Płock, Wzgórze Tumskie | assets-v1 | 12 | — | 2 |
| Legnica — Kramy Śledziowe | assets-v1 | 7 | TRUNKS, SPRING, SUMMER, AUTUMN, WINTER | 20 |
| Tarnów – ratusz | assets-v1 | 12 | — | 7 |
| Koszalin, katedra | assets-v1 | 12 | — | 7 |
| Słupsk, ratusz | assets-v1 | 12 | — | 7 |
| Wałbrzych — zamek Książ | assets-v1 | 12 | — | 5 |
| Tatry — Morskie Oko i Mięguszowieckie Szczyty | assets-v1 | 11 | LIGHT | 7 |
| Beskidy, Babia Góra | assets-v1 | 10 | TRUNKS, LIGHT | 14 |
| Bieszczady, Połonina Caryńska | assets-v1 | 10 | TRUNKS, LIGHT | 14 |
| Karkonosze, Śnieżne Kotły | assets-v1 | 12 | — | 4 |
| Bałtyk, plaża i wydmy Słowińskiego Parku Narodowego | assets-v1 | 11 | LIGHT | 11 |
| Mazury, jezioro Śniardwy od strony Łuknajna | assets-v1 | 10 | TRUNKS, LIGHT | 13 |
| Kaszuby — Jezioro Ostrzyckie z Jastrzębiej Góry | assets-v1 | 10 | TRUNKS, LIGHT | 13 |
| Jura Krakowsko-Częstochowska – ruiny zamku Ogrodzieniec | assets-v1 | 11 | LIGHT | 8 |
| Puszcza Białowieska — naturalny starodrzew i martwe drewno | assets-v1 | 11 | LIGHT | 8 |
| Roztocze — Stawy Echo w Zwierzyńcu | assets-v1 | 11 | LIGHT | 7 |
| Pojezierze Pomorskie – jezioro Drawsko | assets-v1 | 11 | LIGHT | 8 |
| Żuławy — wiatrak holenderski w Palczewie | assets-v1 | 12 | — | 3 |
| Dolina Wisły, łachy i ramiona środkowej Wisły | assets-v1 | 11 | LIGHT | 8 |
| Mazowsze, głowiaste wierzby przy polnej drodze | assets-v1 | 11 | LIGHT | 8 |
| Wiskitki, kościół Wszystkich Świętych | lokalna | 12 | — | 2 |
| Mszczonów, kościół św. Jana Chrzciciela | lokalna | 12 | — | 3 |
| Grodzisk Mazowiecki, kościół św. Anny | lokalna | 12 | — | 3 |
| Skierniewice, Pałac Prymasowski | lokalna | 12 | — | 7 |

Zrobione przez huSk
