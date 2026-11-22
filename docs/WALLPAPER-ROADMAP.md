## 2026-11-22T22:05 — Hiellego TRUNKS: źródła v5 osadzone pod nazwami docelowymi (REWORK)

- W repo dodano dwa **rzeczywiste PNG z istniejących źródeł image_gen v5**: [trunks_back.png](../assets/wallpapers/scenes/zyrardow-hiellego/trunks_back.png) i [trunks_front.png](../assets/wallpapers/scenes/zyrardow-hiellego/trunks_front.png), wskazując dokładnie te same Git bloby co zaakceptowane do dalszych testów kandydaty v5. Nie deklaruje się nowego generowania pikseli tych dwóch opublikowanych obrazów.
- Dodano [vegetation_anchors.json](../assets/wallpapers/scenes/zyrardow-hiellego/vegetation_anchors.json), **PROVISIONAL**, z kotwicami wynikającymi z zatwierdzonego camera.json. Dwa nowe obrazy eksperymentalne image_gen v6 powstały lokalnie, ale nie trafiły do repo — nie zostały ocenione względem BASE.
- **TRUNKS nadal REWORK**: zapis pliku i zgodność źródłowej alfy nie zastępują pixel-perfect overlay z BASE v7, oceny krawędzi i złożenia. Raport: [qa_staging.json](../assets/wallpapers/candidates/hiellego_trunks_v6/qa_staging.json). Kolejka bez zmiany: **24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO**.

## Przebieg 22.11.2026 — Hiellego TRUNKS: pełnokolorowe drzewa RGBA8 v5 (kandydaci, REWORK)

- Wygenerowano dwa niezależne nowe obrazy image_gen i zapisano rzeczywiste pliki PNG RGBA8 1672×941:
  [drzewo tylne](../assets/wallpapers/candidates/hiellego_trunks_v5/trunks_back_rgba8_v5.png) i [drzewo przednie](../assets/wallpapers/candidates/hiellego_trunks_v5/trunks_front_rgba8_v5.png).
- QA: rzeczywista przezroczystość 0–255, 2329 i 6288 różnych kolorów RGB, sumy SHA-256 i Git blob, podglądy na białym/czarnym/ceglanym tle. Szczegóły: [raport v5](../assets/wallpapers/candidates/hiellego_trunks_v5/qa_v5.json), [kotwice robocze](../assets/wallpapers/candidates/hiellego_trunks_v5/vegetation_anchors_review_v5.json).
- Kotwice 427,834 i 300,864 wymagają fizycznej kontroli z kompozycją BASE v7; nie zaliczono dopasowania ani produkcyjnych wyjść. TRUNKS pozostaje REWORK, bez fałszywego DONE.
- Stan 610 rekordów: **24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO**. Następnie dokładne złożenie z BASE v7, ocena prześwitów, krawędzi, a później produkcyjne trunks_back.png, trunks_front.png i vegetation_anchors.json.

## Przebieg 22.11.2026 — Hiellego TRUNKS: natywne RGBA8 v4 (kandydaci)

- Utworzono dwie rzeczywiste grafiki PNG RGBA8 z materiałów image_gen v3: [back](../assets/wallpapers/candidates/hiellego_trunks_v4/trunks_back_rgba8_v4.png) i [front](../assets/wallpapers/candidates/hiellego_trunks_v4/trunks_front_rgba8_v4.png), oba 1672×941. Kodowanie i dekodowanie daje zero różnic pikselowych RGBA w stosunku do kandydatów v3. [Wyniki i sumy SHA-256](../assets/wallpapers/candidates/hiellego_trunks_v4/qa_v4.json).
- Potwierdzenie po commicie: obydwa pliki ponownie odczytano z `main`; SHA-256, nagłówki RGBA8, natywne wymiary i wyświetlenie obrazu PASS. Kontrola kompozycji względem BASE v7 pozostaje otwarta.
- To **konwersja formatu, a nie nowe szczegóły obrazu** — oryginalne 16 kolorów pozostaje. Wciąż brak dokładnej rejestracji z BASE v7, prawidłowej oceny krawędzi i kompozycji oraz trzech gotowych wyjść TRUNKS. Dlatego **REWORK**, bez DONE.
- Stan kolejki: **24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO**; zakres 610 bez zmian. Następny krok: pełnokolorowe źródła i wizualna rejestracja kotwic, następnie produkcyjne PNG i vegetation_anchors.json.

# AA Launcher — mapa wykonania biblioteki tapet warstwowych

## Przebieg 22.11.2026 — Żyrardów Hiellego TRUNKS: prawdziwe drzewa w kolorze (v3)

- **REWORK `zyrardow-hiellego:TRUNKS`** — dwa nowe niezależne wywołania `image_gen`, dwa rzeczywiste materiały teksturowane: [tylny](../assets/wallpapers/candidates/hiellego_trunks_v3/trunks_back_color_v3.png), [przedni](../assets/wallpapers/candidates/hiellego_trunks_v3/trunks_front_color_v3.png). Zapisano je na natywnym płótnie **1672×941** z rzeczywistą alfą PNG tRNS, dokładnymi Git SHA i SHA-256. Pojedyncze drzewa nie zawierają pogody, nieba, liści ani UI.
- W przeciwieństwie do v2 nie są maskami monochromatycznymi: zachowują kolor i fakturę wygenerowanych pni. **Nadal są tylko kandydatami**: redukcja do 16 kolorów, brak produkcyjnego RGBA8 i udokumentowanej kompozycji z BASE v7. Kotwice (427,834) i (300,864) są hipotezami. Szczegóły: [QA v3](../assets/wallpapers/candidates/hiellego_trunks_v3/qa_v3.json). Nie wpisano DONE ani nie zastąpiono produkcyjnych plików.
- Kolejka bez zmiany: **24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO**. Następnie pełna kolorystyka/antyalias, dopasowanie i złożenie z BASE v7. Harmonogram pozostaje aktywny.


## Przebieg 22.11.2026 — Hiellego TRUNKS, nowe maski sylwetek do dopasowania

- **REWORK `zyrardow-hiellego:TRUNKS`**: dwa nowe, osobno wygenerowane obrazy image_gen przetworzono na rzeczywiste przezroczyste maski sylwetek 1672×941: [tylna](../assets/wallpapers/candidates/hiellego_trunks_v2/trunks_back_silhouette_v2.png) i [przednia](../assets/wallpapers/candidates/hiellego_trunks_v2/trunks_front_silhouette_v2.png). To pomocnicze materiały do rejestracji, **nie gotowe kolorowe pnie**; zachowano wcześniejsze źródła i kandydatów.
- Sumy SHA-256, natywne wymiary i kotwice (427,834) oraz (300,864) podano w [QA](../assets/wallpapers/candidates/hiellego_trunks_v2/silhouette_qa.json) i [roboczych kotwicach](../assets/wallpapers/candidates/hiellego_trunks_v2/vegetation_anchors_review.json). Sprawdzono lokalnie rzeczywiste PNG z przezroczystością, sylwetki oraz identyczność Git blob SHA-1, ale brak wizualnego złożenia na zatwierdzonym BASE v7 i sprawdzonych krawędzi.
- Próba wykonania pełnej kontroli w istniejącym workflow GitHub Actions [zakończyła się niepowodzeniem](https://github.com/husk007/AA-launcher-/actions/runs/45053699115) bez udokumentowanych kroków; **nie** zaliczono niewytworzonych plików. Brak przymusowego ponawiania i brak płatnych zewnętrznych API.
- Stan **24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO**. Następny krok: odzyskać QA kompozytowe z BASE i pełną jakość drzew, następnie wymagane `trunks_back.png`, `trunks_front.png`, `vegetation_anchors.json`. Harmonogram pozostaje aktywny.


## Przebieg 22.11.2026 — Hiellego TRUNKS, dwa rzeczywiste kandydaty

- **REVIEW `zyrardow-hiellego:TRUNKS`**: dwa niezależnie wygenerowane przez image_gen drzewa bez liści, zapisane w GitHub jako [trunks_back_candidate.png](../assets/wallpapers/candidates/hiellego_trunks_v1/trunks_back_candidate.png) oraz [trunks_front_candidate.png](../assets/wallpapers/candidates/hiellego_trunks_v1/trunks_front_candidate.png). Materiały mają natywne płótno 1672×941 i prawdziwą przezroczystość PNG tRNS (nie wmalowaną szachownicę).
- Po odczycie rzeczywistych plików wymiary i alfa sprawdzone lokalnie; Git blob SHA zgodne z przeliczonymi bajtami obu plików. **Nie zatwierdzono jako DONE**: w trybie kandydackim obrazy są redukowane kolorystycznie (8 i 4 kolory), brak kontroli złożenia na BASE v7 oraz potwierdzenia położenia na planterach. [Szczegóły i hipotezy kotwic](../assets/wallpapers/candidates/hiellego_trunks_v1/candidate_qa.json).
- Stan: **24 DONE / 1 REVIEW / 1 REWORK / 0 BLOCKED / 584 TODO**, Hiellego 3/12; QA scen 0/49. Następnie poprawić wierność i dopasowanie TRUNKS, wygenerować/potwierdzić pełne produkcyjne RGBA oraz vegetation_anchors.json. Harmonogram aktywny.


## Przebieg 22.11.2026 — zatwierdzone maski DEPTH Hiellego

- **DONE `zyrardow-hiellego:DEPTH`**: zapisano trzy rzeczywiste, odrębne pliki **PNG RGBA 1672×941** o prawdziwej przezroczystości: [back](../assets/wallpapers/scenes/zyrardow-hiellego/occlusion_back.png), [main](../assets/wallpapers/scenes/zyrardow-hiellego/occlusion_main.png), [front](../assets/wallpapers/scenes/zyrardow-hiellego/occlusion_front.png). [Mapa i raport QA](../assets/wallpapers/scenes/zyrardow-hiellego/depth.json).
- Maski są **deterministycznie wyprowadzone z zaakceptowanego materiału image_gen BASE v7** i jego mapy klas, a nie niezależnie wygenerowanymi wariantami kadru. Dokładnie pokrywają trzy role geometrii: 66 340 + 1 088 653 + 198 572 = **1 353 565** pikseli. Nakładanie = 0, luki = 0, obce piksele = 0. Granice w całym płótnie i w prześwicie nad ulicą obejrzano; późniejszy silnik ma używać oryginalnej antyaliasowanej alfy BASE na krawędziach.
- [Commit plików](https://github.com/husk007/AA-launcher-/commit/4ff40a1e21009e923ed977e3fbd5b81a1fd5cd21). Po pobraniu trzech PNG z `main` potwierdzono ich SHA-256, rzeczywiste wymiary, 8-bitowy format RGBA i prawidłową sygnaturę. Eksperymentalny obraz `image_gen` z drzewami nie został zatwierdzony (brak przezroczystości i zgodności kadru); nie użyto go jako maski ani nie doliczono do postępu.
- **Stan: 24 DONE / 0 REVIEW / 1 REWORK / 0 BLOCKED / 585 TODO**, Hiellego **3/12**, końcowe QA scen **0/49**. Następny: **`zyrardow-hiellego:TRUNKS`**, z oddzieleniem stałych pni od koron sezonowych. Harmonogram pozostaje aktywny.

## Przebieg 22.11.2026 — BASE Hiellego zatwierdzone

- **DONE `zyrardow-hiellego:BASE`**. Zapisano trzy dopasowane warstwy PNG RGBA: [architektura](../assets/wallpapers/scenes/zyrardow-hiellego/architecture.png), [daleki teren](../assets/wallpapers/scenes/zyrardow-hiellego/terrain_far.png) i [bliski teren](../assets/wallpapers/scenes/zyrardow-hiellego/terrain_near.png), wszystkie w natywnym płótnie **1672×941**. Szczegóły: [manifest](../assets/wallpapers/scenes/zyrardow-hiellego/base_manifest.json), [raport QA](../assets/wallpapers/scenes/zyrardow-hiellego/base_qa_report.json).
- Kolory i położenie widocznych pikseli RGB pochodzą bez zmian z istniejącego źródła v2. Naprawiono alfę i eksport z edytowalnej maski; w tym przebiegu nie generowano nowego obrazu. [Master po korekcie alfa](../assets/wallpapers/scenes/zyrardow-hiellego/base_reference.png) i [mapa ról](../assets/wallpapers/scenes/zyrardow-hiellego/base_roles.png) dokumentują zamrożony kadr.
- Kontrola: **0 różnic RGBA** względem jawnie znormalizowanego mastera oraz **0 różnic na trzech tłach**. Brak luk i nakładania warstw. Niezależny audyt 14 punktów styku; poprawiono 207 pikseli murku i zachowano 83 piksele chodnika. Wszystkie 5 PNG pobrano ponownie z commitu [f367c26](https://github.com/husk007/AA-launcher-/commit/f367c26d0b65fcd4e19f2a0a1404ec560cc7b2e7); rozmiary i SHA-256 są zgodne.
- Stan: **23 DONE / 0 REVIEW / 1 REWORK / 0 BLOCKED / 586 TODO**, Hiellego **2/12**, kościół **1/12**, QA pełnych scen **0/49**. Następny etap: **DEPTH**, czyli maski przesłaniania dla mgły i opadów. Harmonogram pozostaje aktywny.

*Wcześniejsze wpisy przebiegów dokumentują stan z chwili ich wykonania. Bieżące liczniki i kolejka znajdują się w sekcji 10 oraz BACKLOG.json.*

## Przebieg 22.11.2026 — wydzielona architektura i podłoże Hiellego

- Zapisano dwa **rzeczywiste obrazy image_gen**: [architekturę V5](../assets/wallpapers/candidates/hiellego_base_v5/architecture_native_v5.png) i [oczyszczone podłoże V6](../assets/wallpapers/candidates/hiellego_base_v5/terrain_clean_native_v6.png), bez zastępowania ich proceduralną grafiką. Pełne pomiary, prompty i wady: [raport QA](../assets/wallpapers/candidates/hiellego_base_v5/qa_report.json).
- `zyrardow-hiellego:BASE` pozostaje **REWORK**. Architektura ma 1671×941 zamiast 1672×941 i lekko przepuszcza tło; podłoże ma 1602×981 i nieprawidłowy podział głębi. Zapisano [ówczesny manifest braków](https://github.com/husk007/AA-launcher-/blob/729f8d6350986df4199d180270a92c02076a388a/assets/wallpapers/scenes/zyrardow-hiellego/base_manifest.json); geometria nie jest zamrożona.
- Naprawiono kontrolę rekonstrukcji, która mogła ukryć różnicę RGB przy zerowej różnicy alfa; **5 testów regresji PASS**. Wcześniejsza deklaracja „różnica 0” z wadliwego testu nie potwierdza złożenia.
- Stan: **22 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 586 TODO**, QA scen **0/49**. Następny: dopasowanie płótna, alfa i podłoża do jednego mastera oraz rzeczywiste złożenie. Harmonogram aktywny.

## Przebieg 22.11.2026 — binarny PNG Hiellego zapisany

- Przywrócono zapis plików PNG do `main` za pomocą GitHub Git Data API (blob + drzewo + commit bez force). Nowy plik: [ówczesny kandydat `terrain_near.png`](https://github.com/husk007/AA-launcher-/blob/729f8d6350986df4199d180270a92c02076a388a/assets/wallpapers/scenes/zyrardow-hiellego/terrain_near.png), 1672×941, 1 574 569 B, indexed 8-bit PNG z prawdziwą przezroczystością (1 335 910 przezroczystych pikseli), SHA-256 `912780e68a5e873894f84343fc5fd0e186596d3defd134cc04a5883125c62297`. Odtworzono i rasteryzowano istniejący wektorowy kandydat suchego bruku. Repo potwierdza blob `b6fc3e6676e9a63e6d23dae49f7234b46aa013d2` o zgodnym rozmiarze.
- `zyrardow-hiellego:BASE` przywrócono z BLOCKED do **REWORK**. Nadal brakuje kompletnego `architecture.png`, `terrain_far.png`, `base_manifest.json`, oraz kontroli geometrycznego złożenia. Nowe badanie image_gen nawierzchni wykonano osobno, lecz nie przeniesiono jego pikseli do opublikowanego PNG; nie oznaczono DONE.
- Postęp: **22 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 586 TODO**. Pełne QA scen 0/49; harmonogram nadal aktywny.


## Postęp 22.11.2026 — REF kościoła zatwierdzony, Hiellego kandydat brukowania

- **DONE** `zyrardow-kosciol:REF`: obejrzano dokładnie [fotografię 869.jpg](https://commons.wikimedia.org/wiki/File:%C5%BByrard%C3%B3w%2C_Ko%C5%9Bci%C3%B3%C5%82_Matki_Bo%C5%BCej_Pocieszenia_869.jpg) (podgląd 500×667, oryginał 2448×3264), potwierdzono dwie wieże, rozetę i trzy wejścia. Zapisano współrzędne na fotografii w [camera.json](../assets/wallpapers/scenes/zyrardow-kosciol/camera.json) oraz SHA-256; przyszły kadr 16:9 pozostaje do zamrożenia podczas `BASE`.
- **Kandydat, nie DONE:** [techniczny wektor suchego bruku i chodników Hiellego](../assets/wallpapers/candidates/zyrardow_hiellego_terrain_near_vector_v1.svg), natywne płótno 1672×941, alfa poza obszarem nawierzchni, SHA-256 `94547f163e4a84760628ec61b9b34b04dc8bb7954bf551d2e15874b657ffcb53`. Rzeczywista grafika SVG jest trwała i odczytana ponownie z GitHuba. Nie zastępuje wymaganego PNG, nie potwierdzono kompozycji z architekturą.
- `zyrardow-hiellego:BASE` nadal **BLOCKED** z powodu niedostępnego transportu produkcyjnego obrazu PNG do repo; próba `image_gen` wyprodukowała lokalny kolorowy kadr 1672×941 (RGBA, alfa 0–255), ale nie zapisano go na GitHubie i nie wolno go uznać za wykonany master. Zapis blokady pochodzi z poprzedniego przebiegu, nie wyłącza harmonogramu.
- **Stan kanoniczny:** 22 DONE / 0 REVIEW / 1 REWORK / 1 BLOCKED / 586 TODO (610 etapów); QA 0/49. Następny: `zyrardow-kosciol:BASE` po sprawdzeniu sposobu trwałego zapisu PNG, a w razie braku dostępu inny możliwy etap/metadane bez fałszywego DONE.


## Aktualizacja przebiegu 2026-11-22 (blokada transportu PNG)

- `zyrardow-hiellego:BASE` — **BLOCKED**: nowy kandydat 1672×941 wygenerowany lokalnie, ale brak możliwości publikacji binarnego PNG przez aktualne połączenie GitHub. Ponowić test dostępu przy następnym przebiegu. Nie jest to brak generatora ani zatwierdzona warstwa.
- Stan kanoniczny: **21 DONE / 1 REVIEW / 1 REWORK / 1 BLOCKED / 586 TODO**, QA scen: **0/49**. Harmonogram pozostaje włączony.


**Wersja zakresu: `assets-v1` · data: 22 listopada 2026 · strefa harmonogramu: Europe/Warsaw**

## 1. Wynik, który ma powstać

Przygotowujemy zamkniętą bibliotekę **49 scen**: **34 miasta przedstawione na 35 scenach** oraz **14 regionów**. Żyrardów ma dwa osobne, zaakceptowane motywy: ulicę Hiellego i kościół Matki Bożej Pocieszenia. Nie wolno ich łączyć w jeden wymyślony widok.

Każda scena będzie zestawem dopasowanych warstw, z których później da się składać różne pory dnia, sezony, stany pogody i oświetlenia. Oprócz nich powstaną współdzielone materiały nieba, ciał niebieskich, chmur, mgły i opadów. Gotowe, płaskie podglądy posłużą kontroli jakości; nie zastąpią warstw źródłowych.

Ta mapa dotyczy **materiałów graficznych, referencji, masek, podglądów i pakietów**. Nie oznacza wykonania silnika tapet, działającej animacji, integracji Android Auto, pobierania pogody, obliczeń astronomicznych ani przełączania scen według GPS. Te mechanizmy pozostają następnym etapem projektu.

Źródłem stanu wykonania jest [`BACKLOG.json`](wallpapers/BACKLOG.json), a szczegóły materiałów opisuje [`LAYERED-WALLPAPERS.md`](LAYERED-WALLPAPERS.md). Utworzenie tego planu nie oznacza ukończenia zadań graficznych. Kolejka zawiera **610 etapów**. Indeks CANDIDATES.json zawiera bieżące kandydatury, ich źródła i wyniki kontroli. Aktualny stan kanoniczny widoczny w sekcji 10 i BACKLOG.json. Wcześniejsze zaakceptowanie wyglądu płaskiej tapety nie zastępuje kontroli warstw.

## 2. Zakres zamknięty i kolejność

| Część | Sceny | Zadania scen | Zadania wspólne |
|---|---:|---:|---:|
| Pilot: dwie sceny Żyrardowa | 2 | 24 | — |
| Pozostałe miasta P0 | 9 | 108 | — |
| Miasta P1 | 24 | 288 | — |
| Regiony | 14 | 168 | — |
| Materiały współdzielone | — | — | 22 |
| **Razem** | **49** | **588** | **22** |

**Łącznie: 610 zadań.** Każde zadanie może wymagać kilku plików i kilku wywołań generatora. Liczba zadań nie jest liczbą obrazów ani obietnicą wykonania jednego kompletnego zadania w godzinę.

Kolejność wyboru pracy: **Hiellego → kościół → materiały wspólne → P0 → P1 → regiony**. Zależności mają pierwszeństwo: podglądy pilotów czekają na materiały wspólne. Harmonogram wybiera pierwsze zadanie, którego zależności są gotowe, więc nie zatrzymuje się na takim oczekiwaniu. Poprawka zadania z wcześniejszej części kolejki zachowuje jego priorytet.

`assets-v1` nie rozszerza się samoczynnie o kolejne miasta, nowe ujęcia P2, dodatkowe kombinacje sezonów ani kolejne efekty. Nowy zakres wymaga osobnej, świadomie zaakceptowanej wersji. Dzięki temu istnieje jednoznaczny moment zakończenia automatycznej produkcji.

### Pełna lista scen

| Kolejność | Grupa | Miasto / region | Motyw |
|---:|---|---|---|
| 1 | PILOT | Żyrardów — Hiellego | Ulica Hiellego, ceglana zabudowa i jasny przeszklony łącznik |
| 2 | PILOT | Żyrardów — kościół | Kościół Matki Bożej Pocieszenia |
| 3 | P0 | Warszawa | PKiN z Parku Świętokrzyskiego |
| 4 | P0 | Kraków | Sukiennice z płyty Rynku Głównego |
| 5 | P0 | Gdańsk | Żuraw oglądany przez Motławę |
| 6 | P0 | Wrocław | Stary Ratusz od południowego wschodu |
| 7 | P0 | Poznań | Wschodnia fasada ratusza z loggią |
| 8 | P0 | Łódź | Rynek Manufaktury i ceglane elewacje |
| 9 | P0 | Katowice | Spodek z placu |
| 10 | P0 | Gdynia | Dar Pomorza przy Nabrzeżu Pomorskim |
| 11 | P0 | Szczecin | Centralna część Wałów Chrobrego |
| 12 | P1 | Bydgoszcz | Trzy spichrze przy Grodzkiej przez Brdę |
| 13 | P1 | Toruń | Ratusz Staromiejski |
| 14 | P1 | Lublin | Brama Krakowska od placu Łokietka |
| 15 | P1 | Rzeszów | Ratusz od strony rynku |
| 16 | P1 | Białystok | Pałac Branickich od ogrodu |
| 17 | P1 | Olsztyn | Zamek Kapituły Warmińskiej od Łyny |
| 18 | P1 | Opole | Ratusz z rynku |
| 19 | P1 | Kielce | Dawny Pałac Biskupów Krakowskich |
| 20 | P1 | Radom | Dawny ratusz w pierzei rynku |
| 21 | P1 | Częstochowa | Zespół Jasnej Góry |
| 22 | P1 | Bielsko-Biała | Ratusz od placu Ratuszowego |
| 23 | P1 | Gliwice | Drewniana wieża Radiostacji |
| 24 | P1 | Zabrze | Wieża ciśnień przy ul. Zamoyskiego 2 |
| 25 | P1 | Sopot | Molo w kierunku morza |
| 26 | P1 | Elbląg | Brama Targowa od Starego Rynku |
| 27 | P1 | Kalisz | Ratusz na Głównym Rynku |
| 28 | P1 | Gorzów Wielkopolski | Katedra od Starego Rynku |
| 29 | P1 | Zielona Góra | Ratusz ze Starego Rynku |
| 30 | P1 | Płock | Wzgórze Tumskie znad Wisły |
| 31 | P1 | Legnica | Kramy śledziowe |
| 32 | P1 | Tarnów | Ceglany ratusz z attyką |
| 33 | P1 | Koszalin | Katedra Niepokalanego Poczęcia NMP |
| 34 | P1 | Słupsk | Ratusz od placu Zwycięstwa |
| 35 | P1 | Wałbrzych | Zamek Książ z przeciwległego zbocza |
| 36 | REGION | Tatry | Morskie Oko ku Mięguszowieckim Szczytom |
| 37 | REGION | Beskidy | Masyw Babiej Góry |
| 38 | REGION | Bieszczady | Połonina Caryńska |
| 39 | REGION | Karkonosze / Sudety | Śnieżne Kotły |
| 40 | REGION | Bałtyk | Plaża przy słowińskich wydmach |
| 41 | REGION | Mazury | Śniardwy od Łuknajna |
| 42 | REGION | Kaszuby | Jezioro Ostrzyckie z Jastrzębiej Góry |
| 43 | REGION | Jura Krakowsko-Częstochowska | Ruiny Ogrodzieńca na ostańcach |
| 44 | REGION | Puszcza Białowieska | Stary las, potężne pnie i martwe drewno |
| 45 | REGION | Roztocze | Stawy Echo i pomosty |
| 46 | REGION | Pojezierze Pomorskie | Jezioro Drawsko z punktu Warniłęg–Uraz |
| 47 | REGION | Żuławy | Wiatrak holenderski w Palczewie |
| 48 | REGION | Dolina Wisły | Środkowa Wisła, łachy i wyspy |
| 49 | REGION | Mazowsze | Pola, droga i głowiaste wierzby na obrzeżach Kampinosu |

Katalog źródeł i ograniczeń geograficznych: [`REFERENCES.md`](wallpapers/REFERENCES.md). To materiał do wyboru referencji. Na etapie `REF` trzeba obejrzeć zdjęcie konkretnego kadru, nie opierać geometrii wyłącznie na nazwie zabytku.

## 3. Dwanaście etapów każdej sceny

| Etap | Co powstaje | Warunek odbioru |
|---|---|---|
| `REF` | `reference.json` i `camera.json`: źródła, prawa użycia, wybrany kadr, rozpoznawalne detale, wymiary i punkty kontrolne | Zdjęcie obejrzane; jeden rzeczywisty widok; zapisane ograniczenia i kotwice geometrii |
| `BASE` | Neutralna architektura, daleki i bliski teren, manifest bazowy | Bez nieba, Księżyca, Słońca, świecących okien, opadów i sezonowych liści; poprawny kanał alfa |
| `DEPTH` | Maski przesłaniania tyłu, głównego planu i przodu oraz opis głębi | Prześwity, arkady, kratownice i kolejność zasłaniania zgodne z kadrem |
| `TRUNKS` | Stałe pnie i główne konary oraz kotwice koron | Zgodne położenie pni we wszystkich sezonach, podział przód/tył |
| `SPRING` | Wiosenne korony i roślinność gruntu | Pasują do pni; geometria sceny nie zmienia się |
| `SUMMER` | Letnie korony i roślinność gruntu | Ten sam kadr i gatunki; bez przemieszczania budynków i gałęzi |
| `AUTUMN` | Jesienne korony, roślinność gruntu i ewentualne nieruchome liście | Złote/pomarańczowe kolory tylko tam, gdzie roślinność występuje i ma to sens |
| `WINTER` | Zimowy stan roślinności i podłoża | Liściaste bez letnich koron, iglaste zachowują swój charakter; zalegający śnieg pozostaje osobno |
| `LIGHT` | Maski okien i lamp, iluminacja powierzchni oraz poświata | Wyłączenie warstw usuwa emisję; maski odpowiadają rzeczywistym oknom i oprawom |
| `SURFACE` | Maski mokrości, wody i oddzielne warstwy zalegającego śniegu | Mokrość niezależna od opadu; śnieg na właściwych powierzchniach i we właściwej głębi |
| `PREVIEW` | Siedem statycznych kontroli: cztery pory roku, deszcz/mokrość, głębia mgły i alfa | Podglądy powstają z istniejących warstw; zapisany skład i ustawienia |
| `QA` | Manifest z hashami, raport kontroli i pakiet sceny | Wszystkie wymagane trwałe pliki odczytane; usterki rozwiązane; pakiet zgodny z manifestem |

Wymagane ścieżki plików są jawnie rozpisane dla każdego zadania w tablicy `expected_outputs` w JSON. Opisy materiałów zapisano raz w [`OUTPUT-CONTRACTS.json`](wallpapers/OUTPUT-CONTRACTS.json), żeby nie powtarzać ich setki razy w kolejce. Nazwy w specyfikacji oznaczają oczekiwane wyniki, dopóki nie istnieje odpowiadający im wpis `artifacts`.

### Zależności

`REF` poprzedza `BASE`, a `BASE` poprzedza `DEPTH`. `TRUNKS` wymaga bazy i głębi. Cztery sezony wymagają bazy, głębi i ukończonego lub poprawnie wyłączonego etapu pni. `LIGHT` wymaga bazy i głębi. `SURFACE` wymaga także wszystkich sezonów, aby śnieg i mokrość pasowały do rzeczywistych powierzchni. `PREVIEW` czeka na komplet lokalnych warstw oraz `shared:QA`. `QA` zamyka scenę po podglądach. Zadania wspólne nie zależą od podglądów scen, więc nie tworzą cyklu.

### Uzasadnione pominięcia

`N_A` jest wynikiem sprawdzenia konkretnego kadru. Nie jest sposobem na ominięcie brakującego materiału. Każde pominięcie musi podać przyczynę, referencję oraz wynik kontroli wpływu na pozostałe warstwy.

Przykłady: scena naturalnego lasu bez opraw może mieć `LIGHT = N_A`; molo bez drzew może mieć `TRUNKS = N_A`; zimowa korona drzewa liściastego może być świadomie pusta. Nie dodajemy lamp, okien, drzew ani budynków tylko po to, aby wypełnić tabelę plików.

Gdy tylko jeden plik nie ma zastosowania, pozostawiamy wymagany etap, a wyłączenie zapisujemy w `qa.output_waivers` i manifeście. Na przykład naturalny region nadal wymaga `BASE`, mimo że `architecture.png` może nie występować. Brak wody może wyłączyć `water_mask.png`, ale nie całe sprawdzenie mokrości terenu. `REF`, `BASE`, `DEPTH`, `PREVIEW` oraz końcowe `QA` scen są obowiązkowe.

## 4. Materiały współdzielone — 22 zadania

| ID po prefiksie `shared:` | Materiał |
|---|---|
| `SKY_DAWN` | Czyste niebo świtu |
| `SKY_DAY` | Czyste niebo dzienne |
| `SKY_DUSK` | Czyste niebo zmierzchu |
| `SKY_NIGHT` | Czyste niebo nocne bez gwiazd |
| `STARS` | Oddzielne subtelne gwiazdy |
| `MOON_DISC` | Pełna neutralna tekstura tarczy Księżyca |
| `MOON_HALO` | Oddzielna poświata Księżyca |
| `SUN_DISC` | Tarcza Słońca |
| `SUN_HALO` | Poświata Słońca |
| `CLOUD_CUMULUS` | Chmury kłębiaste |
| `CLOUD_CIRRUS` | Chmury pierzaste |
| `CLOUD_OVERCAST` | Pełne zachmurzenie |
| `FOG_FAR` | Mgła dalekiego planu |
| `FOG_NEAR` | Mgła pierwszego planu |
| `RAIN_FINE` | Drobny deszcz |
| `RAIN_HEAVY` | Grubsze krople i intensywniejszy deszcz |
| `SNOW_FALL` | Atlas padających płatków |
| `HAIL` | Atlas drobin gradu |
| `SPLASH` | Atlas rozbryzgów |
| `LEAF_PARTICLES` | Atlas pojedynczych jesiennych liści |
| `PREVIEW` | Kontrola alfa, atlasów i szwów materiałów powtarzalnych |
| `QA` | Manifest, raport i pakiet wspólny |

Faza Księżyca nie jest wmalowana w teksturę tarczy. Przygotowujemy materiał, który przyszły mechanizm będzie mógł oświetlać odpowiednią maską. Podobnie materiały opadów mogą służyć późniejszemu ruchowi, ale sam atlas PNG nie jest działającą animacją. Warstwy zalegającego śniegu i mokrości są lokalne, ponieważ muszą pasować do konkretnego dachu, ulicy lub gałęzi.

## 5. Standard plików i kontroli

Preferowany format sceny to **2048 × 1152 px, 16:9, PNG RGBA, sRGB, 8 bitów na kanał, alfa bez premultiplikacji**. Rozmiar 2048 × 1152 jest preferencją, nie twardą bramką odbioru. Narzędzie może zwrócić inny rozmiar natywny; należy odczytać go z pliku, zapisać w `camera.json` i zamrozić dla tej sceny. **Wszystkie warstwy jednej sceny muszą mieć ten sam rzeczywisty rozmiar i kadr.** Nie zwiększamy sztucznie rozdzielczości ani nie opisujemy powiększonego obrazu jako natywnego 4K.

Zachowujemy pełne przezroczyste marginesy. Nie przycinamy poszczególnych warstw do obrysu obiektu. Tekstury współdzielone mogą mieć własne wymiary, jawnie podane w ich metadanych. Zapis w promptcie nie stanowi dowodu rzeczywistego rozmiaru pliku. Przykładowy natywny obraz 1672 × 941 lub samodzielny sprite 1254 × 1254 nie jest odrzucany wyłącznie z powodu rozmiaru; dalej podlega kontroli kadru, alfa i zgodności z przeznaczeniem.

To format roboczy materiałów. **Nie potwierdza rozdzielczości ekranu Toyoty.** Końcowe kadrowanie pulpitu sprawdzimy po odczytaniu rzeczywistego obszaru wyświetlania. Na etapie grafiki zostawiamy spokojniejsze obszary dla planowanych widżetów i menu, zachowując rozpoznawalny obiekt.

Po zatwierdzeniu bazy zamrażamy perspektywę, horyzont, obrysy budynków, układ okien i kotwice drzew. Kolejne warstwy opracowujemy względem tej samej bazy. Każdorazowe wymyślanie sceny od nowa prowadzi do przesunięć, dlatego niezależna ładna ilustracja nie wystarcza do zaliczenia kolejnego sezonu.

Kontrola obejmuje:

1. **Miejsce:** prawidłowa bryła i kadr; brak kolażu odległych zabytków.
2. **Format:** rzeczywisty rozmiar, profil, kanały i sposób interpretacji alfa.
3. **Przezroczystość:** wygląd na białym, czarnym i kolorowym tle; brak wmalowanej szachownicy i obwódek.
4. **Dopasowanie:** obrysy masek, okien, pni i koron nakładają się na bazę w skali 100%.
5. **Głębia:** mgła i opad nie przechodzą przez obiekty, które powinny je zasłaniać.
6. **Rozdzielenie efektów:** wyłączenie świateł usuwa poświaty; wyłączenie pogody usuwa opad; mokrość oraz zalegający śnieg można pozostawić osobno.
7. **Sezony:** roślinność pozostaje zakotwiczona, gatunki i sezonowy wygląd są spójne.
8. **Materiały wspólne:** brak szwów tam, gdzie zadeklarowano powtarzalność; atlas ma opisane obszary bez nakładających się elementów.
9. **Trwałość:** plik można ponownie odczytać z jego docelowego adresu; rozmiar i hash odpowiadają manifestowi.

Maski techniczne opisują zakres działania, a nie gotowy kolor scenerii. Prześwit pod łącznikiem lub pomiędzy belkami Radiostacji musi przepuszczać tło. Ciemne okno nie oznacza automatycznie dziury w budynku.

## 6. Statusy i dowody wykonania

| Status | Znaczenie |
|---|---|
| `TODO` | Zadanie nie rozpoczęło pracy; nie oznacza istnienia pliku |
| `IN_PROGRESS` | Aktywna praca z zapisaną dzierżawą wykonania; może istnieć niekompletny zestaw |
| `REVIEW` | Są rzeczywiste kandydaty z adresami; wymagają sprawdzenia |
| `REWORK` | Kontrola wykazała konkretną usterkę do poprawienia |
| `BLOCKED` | Brak dostępu, możliwości narzędzia lub koniecznej informacji; przyczyna zapisana |
| `DONE` | Wszystkie obowiązujące wyniki istnieją trwale i przeszły właściwą kontrolę |
| `N_A` | Etap nie dotyczy tej sceny, co uzasadniono i sprawdzono |

Typowy przebieg: `TODO → IN_PROGRESS → REVIEW → DONE`. Wykryta usterka kieruje do `REWORK`; po poprawce zadanie wraca do `REVIEW`. Błąd narzędzia nie daje `DONE` ani automatycznego `N_A`. Zniknięcie lub uszkodzenie zatwierdzonego pliku unieważnia jego gotowość i blokuje zależne odbiory.

Każdy rekord ma `id`, `scene_id`, `stage`, `status`, `dependencies`, `expected_outputs`, `artifacts`, `qa` i `notes`. Dodatkowo ma kolejność; liczba prób, dzierżawa i przyczyna blokady są zapisywane po rozpoczęciu pracy, a ich wartości początkowe określa `execution_defaults`. Dla zadania wspólnego `scene_id = null`.

Wpis gotowego pliku w `artifacts` musi zawierać co najmniej ścieżkę, trwały adres/identyfikator, SHA-256, liczbę bajtów, typ mediów i czas weryfikacji. Dla obrazu zapisujemy także rzeczywiste wymiary i właściwości kanału alfa. Wygenerowany kandydat może mieć status `REVIEW` przed końcową weryfikacją, ale nie może otrzymać `DONE` na podstawie samej obietnicy generatora.

`qa.checks` zawiera nazwę kontroli, wynik i dowód wykonania. `qa.output_waivers` przechowuje uzasadnione wyłączenia pojedynczych wyników. Puste `qa` nie jest pozytywnym raportem. Końcowe zadanie `QA` każdej sceny i materiałów wspólnych musi mieć `DONE`; nie wolno oznaczyć go `N_A`.

## 7. Zlecenie wykonywane co godzinę

**Harmonogram został utworzony i włączony: co godzinę o pełnej godzinie, strefa Europe/Warsaw. Pierwszy zaplanowany przebieg: 22 listopada 2026 o 01:00 CET.** Potwierdzone ID zapisano w `scheduler.automation_id` oraz `AUTOMATION.json`; `configured = true`. Wykonywanie zostało potwierdzone poprzednim przebiegiem (`execution_verified = true`). Harmonogram jest częstotliwością uruchamiania pracy, a nie deklaracją nieprzerwanego działania generatora.

### Przebieg pojedynczego uruchomienia

1. Odczytaj kanoniczny, trwały `BACKLOG.json`, tę roadmapę i dziennik ostatnich uruchomień. Nie korzystaj z domyślnego pustego pliku, gdy odczyt stanu się nie powiedzie.
2. Sprawdź wersję `assets-v1` i warunek zakończenia. Jeżeli biblioteka jest zamknięta, nie twórz nowych obrazów.
3. Uzyskaj pojedynczą dzierżawę pracy. Jeżeli poprzednie wykonanie nadal pracuje, zakończ bieżące uruchomienie bez dublowania generowania.
4. Ustal pierwsze zadanie według `queue_order`, którego zależności mają `DONE` albo uzasadnione `N_A`. W pierwszej kolejności obsłuż kandydatów `REVIEW` i poprawki `REWORK` w ramach ich pozycji kolejki. Pomiń blokady, zachowując ich przyczynę.
5. Wykonaj konkretny postęp: sprawdź referencję, wygeneruj brakującą warstwę, popraw wskazaną usterkę, przeprowadź QA lub przygotuj pakiet. Każda odrębna grafika otrzymuje własny jednoznaczny prompt i powiązanie z zadaniem.
6. Zapisz wynik do trwałego miejsca, odczytaj go ponownie i dopisz rzeczywisty artefakt. Potem zapisz nowy stan backlogu. Nie odwracaj tej kolejności przez oznaczanie `DONE` przed zapisem pliku.
7. Zapisz dziennik: identyfikator uruchomienia, czas, obsłużone zadania, dodane pliki, wyniki kontroli, błędy i aktualne liczniki. Zwolnij dzierżawę.
8. Sprawdź warunek zakończenia całej biblioteki. Jeżeli nie został spełniony, następne wywołanie kontynuuje od zapisanego stanu.

Jedno uruchomienie może wykonać kilka krótkich czynności albo jedynie część wieloplikowego etapu. Zapis po każdym trwałym wyniku umożliwia kontynuację bez ponownego generowania zakończonego materiału. Długiego wywołania generatora nie wolno uruchamiać ponownie tylko dlatego, że nadeszła kolejna godzina.

### Błędy i blokady

Przed pracą automatyczną trzeba potwierdzić, że środowisko harmonogramu ma dostęp do generatora obrazów, wejściowych referencji i docelowego zapisu. Jeżeli konkretnego uprawnienia lub narzędzia brakuje, zadanie otrzymuje `BLOCKED` z dokładną przyczyną. Nie zastępujemy brakującego obrazu opisem ani miniaturą i nie deklarujemy wykonania bez pliku.

Po błędzie przejściowym zachowujemy wpis próby i istniejące pliki. Po trzech kolejnych nieudanych próbach tego samego działania w tych samych warunkach ustawiamy blokadę, zamiast bez końca odtwarzać identyczny błąd. Przejście do dalszej gotowej pracy jest dozwolone. Pusta kolejka gotowych zadań przy istniejących brakach oznacza blokadę, nie zakończenie projektu.

Wygasłą dzierżawę można odzyskać dopiero po sprawdzeniu, że poprzednie wykonanie nie jest nadal aktywne. Aktualizacje stanu muszą zachowywać cudze ukończone wpisy; odczyt wersji i zapis powinny wykrywać konflikt równoczesnych zmian.

## 8. Trwałe materiały i struktura katalogów

Kanonicznym miejscem jest repozytorium `husk007/AA-launcher-`, gałąź `main`; zapisano je w `persistence.canonical_location`. Lokalny katalog roboczy nie jest sam w sobie dowodem trwałości. Instrukcja wykonania jest w [`RUNBOOK.md`](wallpapers/RUNBOOK.md), konfiguracja harmonogramu w [`AUTOMATION.json`](wallpapers/AUTOMATION.json), a dziennik w [`RUNS.md`](wallpapers/RUNS.md).

| Lokalizacja względna | Zawartość |
|---|---|
| `docs/WALLPAPER-ROADMAP.md` | Zakres, kolejność, warunki odbioru i zamknięcia |
| `docs/wallpapers/BACKLOG.json` | Aktualny stan 610 zadań |
| `docs/LAYERED-WALLPAPERS.md` | Standard warstw i materiałów |
| `assets/wallpapers/scenes/<scene_id>/` | Referencje opisowe, warstwy i manifesty jednej sceny |
| `assets/wallpapers/scenes/<scene_id>/previews/` | Kontrolne złożenia z istniejących warstw |
| `assets/wallpapers/shared/` | Materiały wspólne, ich metadane i pakiet |
| `assets/wallpapers/logs/` | Dzienniki wykonania i błędów |
| `assets/wallpapers/FINAL-REPORT.md` | Faktyczny raport zamknięcia |
| `assets/wallpapers/catalog.json` | Końcowy katalog wszystkich zatwierdzonych scen i materiałów wspólnych |

Zdjęcia referencyjne są materiałem wejściowym, a nie automatycznie dołączonym składnikiem rozpowszechnianej paczki. Zapisujemy źródło i zasady użycia; kopiujemy tylko wtedy, gdy mamy odpowiednią zgodę lub licencję. Zdjęcia użytkownika dla Żyrardowa wykorzystujemy zgodnie z jego zleceniem do wiernego odtworzenia motywów.

## 9. Zakończenie i raport postępu

Raport okresowy wylicza stan z JSON: liczby `DONE`, `N_A`, `REVIEW`, `REWORK`, `BLOCKED`, `IN_PROGRESS` i `TODO`; liczbę scen z końcowym `QA = DONE`; rzeczywiste nowe pliki i następne gotowe zadanie. `DONE` oraz `N_A` podajemy oddzielnie. Zadanie w ocenie nie liczy się jako gotowa warstwa.

Biblioteka `assets-v1` jest zakończona dopiero, gdy:

1. Wszystkie **610** rekordów mają stan końcowy `DONE` albo uzasadnione `N_A`.
2. Wszystkie **49** końcowych zadań `QA` scen oraz `shared:QA` mają `DONE`.
3. Istnieją trwałe, ponownie odczytane pliki i pakiety, a ich hashe zgadzają się z manifestami.
4. Nie pozostały nierozwiązane usterki, kandydaty w ocenie ani brakujące zależności.
5. Zapisano końcowy katalog i raport z rozróżnieniem ukończonych oraz świadomie pominiętych materiałów.

Po spełnieniu tych warunków aktualizujemy `completion`, wyłączamy godzinną automatyzację za pomocą jej istniejącego identyfikatora i przekazujemy użytkownikowi raport końcowy oraz dostęp do paczek. Jeżeli środowisko nie potrafi wyłączyć harmonogramu, każde kolejne uruchomienie sprawdza `completion` i kończy bez generowania; brak możliwości wyłączenia trzeba jawnie odnotować.

Odbiór biblioteki zamyka etap grafiki. Nie stanowi testu uruchomienia aplikacji, zgodności z Toyota Android Auto ani potwierdzenia działania przyszłego systemu animacji i pogody.

## 10. Bieżący postęp

<!-- PROGRESS:START -->

Stan po przebiegu 2026-11-22T17:09:59.918Z: **24 DONE · 1 REVIEW · 1 REWORK · 584 TODO · 0 BLOCKED**, pełne sceny QA: **0/49**.

| Scena | Etapy DONE | Bieżąca praca |
|---|---:|---|
| Żyrardów — Hiellego | 3/12 | REF, BASE i DEPTH DONE; TRUNKS REVIEW (2 graficzne kandydatury) |
| Żyrardów — kościół | 1/12 | REF DONE, BASE TODO |
| Warszawa | 0/12 | REF TODO, BASE REWORK |
| Kraków | 0/12 | REF TODO, BASE TODO |
| Gdańsk | 0/12 | REF TODO, BASE TODO |
| Wrocław | 0/12 | REF TODO, BASE TODO |
| Poznań | 0/12 | REF TODO, BASE TODO |
| Łódź | 0/12 | REF TODO, BASE TODO |
| Katowice | 0/12 | REF TODO, BASE TODO |
| Gdynia | 0/12 | REF TODO, BASE TODO |
| Szczecin | 0/12 | REF TODO, BASE TODO |
| Bydgoszcz | 0/12 | REF TODO, BASE TODO |
| Toruń | 0/12 | REF TODO, BASE TODO |
| Lublin | 0/12 | REF TODO, BASE TODO |
| Rzeszów | 0/12 | REF TODO, BASE TODO |
| Białystok | 0/12 | REF TODO, BASE TODO |
| Olsztyn | 0/12 | REF TODO, BASE TODO |
| Opole | 0/12 | REF TODO, BASE TODO |
| Kielce | 0/12 | REF TODO, BASE TODO |
| Radom | 0/12 | REF TODO, BASE TODO |
| Częstochowa | 0/12 | REF TODO, BASE TODO |
| Bielsko-Biała | 0/12 | REF TODO, BASE TODO |
| Gliwice | 0/12 | REF TODO, BASE TODO |
| Zabrze | 0/12 | REF TODO, BASE TODO |
| Sopot | 0/12 | REF TODO, BASE TODO |
| Elbląg | 0/12 | REF TODO, BASE TODO |
| Kalisz | 0/12 | REF TODO, BASE TODO |
| Gorzów Wielkopolski | 0/12 | REF TODO, BASE TODO |
| Zielona Góra | 0/12 | REF TODO, BASE TODO |
| Płock | 0/12 | REF TODO, BASE TODO |
| Legnica | 0/12 | REF TODO, BASE TODO |
| Tarnów | 0/12 | REF TODO, BASE TODO |
| Koszalin | 0/12 | REF TODO, BASE TODO |
| Słupsk | 0/12 | REF TODO, BASE TODO |
| Wałbrzych | 0/12 | REF TODO, BASE TODO |
| Tatry | 0/12 | REF TODO, BASE TODO |
| Beskidy | 0/12 | REF TODO, BASE TODO |
| Bieszczady | 0/12 | REF TODO, BASE TODO |
| Karkonosze / Sudety | 0/12 | REF TODO, BASE TODO |
| Bałtyk | 0/12 | REF TODO, BASE TODO |
| Mazury | 0/12 | REF TODO, BASE TODO |
| Kaszuby | 0/12 | REF TODO, BASE TODO |
| Jura Krakowsko-Częstochowska | 0/12 | REF TODO, BASE TODO |
| Puszcza Białowieska | 0/12 | REF TODO, BASE TODO |
| Roztocze | 0/12 | REF TODO, BASE TODO |
| Pojezierze Pomorskie | 0/12 | REF TODO, BASE TODO |
| Żuławy | 0/12 | REF TODO, BASE TODO |
| Dolina Wisły | 0/12 | REF TODO, BASE TODO |
| Mazowsze | 0/12 | REF TODO, BASE TODO |

| Materiał wspólny | Status |
|---|---|
| shared:SKY_DAWN | DONE |
| shared:SKY_DAY | DONE |
| shared:SKY_DUSK | DONE |
| shared:SKY_NIGHT | DONE |
| shared:STARS | DONE |
| shared:MOON_DISC | DONE |
| shared:MOON_HALO | DONE |
| shared:SUN_DISC | DONE |
| shared:SUN_HALO | DONE |
| shared:CLOUD_CUMULUS | DONE |
| shared:CLOUD_CIRRUS | DONE |
| shared:CLOUD_OVERCAST | DONE |
| shared:FOG_FAR | DONE |
| shared:FOG_NEAR | DONE |
| shared:RAIN_FINE | DONE |
| shared:RAIN_HEAVY | DONE |
| shared:SNOW_FALL | DONE |
| shared:HAIL | DONE |
| shared:SPLASH | DONE |
| shared:LEAF_PARTICLES | DONE |
| shared:PREVIEW | TODO |
| shared:QA | TODO |

Następny krok: **`zyrardow-hiellego:TRUNKS` REVIEW** — ocena dopasowania do zamrożonego BASE, poprawa jakości i przygotowanie plików produkcyjnych.
<!-- PROGRESS:END -->

### Postęp — 22.11.2026: gotowe pierwsze warstwy nieba

Zapisano `shared:MOON_DISC` (1254×1254), `shared:SUN_DISC` (512×512) i `shared:SUN_HALO` (512×512) jako niezależne, prawdziwe PNG RGBA wraz z manifestami JSON i sumami SHA-256. Grafiki nadają się do późniejszego maskowania faz i animacji; nie ma jeszcze działającego silnika tapet.

- Po ogladzie rzeczywistych zdjec ulicy Hiellego ze zrodla Mazovia Warsaw Film Commission i Onet udokumentowano kadr, materialy i punkty kontrolne. `zyrardow-hiellego:REF` = DONE; kadr warstwy BASE wymaga jeszcze potwierdzenia przed zamrozeniem perspektywy. Nie pobierano ani nie publikowano zdjec na niezweryfikowanej licencji.

### Przebieg 02 — 22.11.2026
- W repo zapisano warstwy `cloud_cumulus.png`, `sky_dawn.png` i `sky_day.png`, każdą z osobnymi metadanymi. `cloud_cumulus` powstała przez promocję istniejącego wygenerowanego sprite'u; niebo świtu i dzienne to bezchmurne płyty gradientowe 2048x1152 (proceduralna rekonstrukcja wizualna, 8-bitowe PNG z paletą sRGB, nie zwiększano rozdzielczości). Potrzebna kontrola po publikacji. Status REVIEW.

- [x] `shared:CLOUD_CUMULUS`: obraz przeniesiony z kandydata i zweryfikowany po zapisie w GitHub, alfa/krawedzie/kontrast. Nie jest tekstura powtarzalna.

- [x] `shared:SKY_DAWN` i `shared:SKY_DAY`: 2048x1152, czyste przezroczystości nie wymagają (pełna plansza); Python odtworzył dokładnie bajty o tych samych SHA256 co w zapisanych Git blobach, Pillow potwierdził dekodowanie, podgląd oceniono wizualnie. Kolor indeksowany PNG P 8 bitów; nie RGBA, bo tło ma być całkowicie kryjące.

### Przebieg 03 — 22.11.2026: niebo zmierzchu i nocy

- [x] `shared:SKY_DUSK` — 2048x1152, indeksowany PNG, nieprzezroczysty gradient, SHA-256 `449a0d870bb8bbd5f925146cac29015f9ee3c1a4efada96c93c45f9c575d814d`.
- [x] `shared:SKY_NIGHT` — 2048x1152, indeksowany PNG, nieprzezroczysty gradient bez gwiazd i Księżyca, SHA-256 `f6d255a7a4ae6fce076c6efee168c10a106e9e307618c6c6bbf29a9335995b6c`.
- Dwa niezależne enkodery (Python/JS) wygenerowały identyczne bajty; dekodowanie Pillow, wizualny podgląd i kontrola braku wmalowanych obiektów zakończone poprawnie. Zapisane jako warstwy tła wraz z manifestami; nie jako kopia pikseli z generatora obrazu.
- `zyrardow-hiellego:BASE` pozostaje REVIEW — architektura istnieje jako kandydat, a podział na grunt i łącznik wymaga rejestracji. `shared:FOG_NEAR` nadal REWORK; nowy niezapisany obraz koncepcyjny nie zalicza tego zadania.
- Stan: **598 TODO · 1 REVIEW · 2 REWORK · 0 BLOCKED · 9 DONE**.


### Przebieg 04 — 22.11.2026: warstwy gwiazd i poświaty, poprawka mgły

- [x] `shared:STARS`: rzeczywisty PNG 2048×1152, indeksowana alfa tRNS, 1250 deterministycznie rozmieszczonych punktów o różnej jasności. SHA-256 `6388783afadf1b31f4d74e353a9f0f86f9b33dafb5bcc15edec0e4f29932c24a`.
- [x] `shared:MOON_HALO`: niezależna miękka poświata, PNG 1024×1024, bez tarczy i fazy, SHA-256 `0c52ef39e3dad5400c88328f2909443c9ff8cf6b950670eba1b65c20f11d1c65`.
- `shared:FOG_NEAR`: nowy kandydat 1024×576, krawędzie alfa=0 (bez szwu), ale widoczna powtarzalność smug wymaga dalszej korekty; status REVIEW, nie DONE.
- `zyrardow-hiellego:BASE`: przegląd wizualny wykazał złączoną architekturę, bruk i donice. Brak wydzielonych warstw terenu; status REWORK, nie DONE.
- PNG z tego przebiegu są reprodukowalnymi ilustracjami proceduralnymi. Osobny obraz imagegen to inspiracja do gwiazd, a nie identyczna bitowo zawartość repozytorium. Kontrolne kompozycje wykonano na granatowym tle, bez silnika animacji.

### Przebieg 06 — 22.11.2026: drobny deszcz i kolejna próba mgły

- [x] `shared:RAIN_FINE` — niezależna przezroczysta warstwa 1280×720, indeksowany PNG+tRNS, 750 cienkich smug, alfa 0–86, SHA-256 `613161339e2507705adce90c73d9c59dac478ce4ed8f15ec4c9c95cb647b5bde`. Obraz wygenerowany proceduralnie po odrębnych próbach image_gen, bez wmalowanej ulicy, nieba, mokrości ani śniegu. Niezależny encoder Python odtworzył bajty i potwierdził SHA, wykonano podgląd na granatowym tle.
- `shared:FOG_NEAR` — trzeci kandydat 1280×720 (`assets/wallpapers/candidates/weather_fog_near_v3_soft.png`), alfa 0–116, brak nieprzezroczystości na obwodzie; pozostaje REVIEW, ponieważ pas mgły jest jeszcze zbyt ciągły i potrzebuje oddzielnych subtelnych smug.
- Baza Hiellego nadal REWORK: wcześniej wmalowany bruk i donice trzeba rozdzielić na `terrain_near`, `terrain_far` i `architecture` bez zmiany kadru. Nie zgłoszono zakończenia sceny.
- Stan: **12 DONE, 1 REVIEW, 2 REWORK, 595 TODO, 0 BLOCKED**; QA scen **0/49**. Nie wykonano silnika animacji.

### Przebieg 07 — 22.11.2026: daleka mgła i intensywny deszcz

- [x] `shared:FOG_FAR`: trzy delikatne, oddzielne pasma dalekiej mgły; paletowy PNG+tRNS 1280×720, alfa 0–39, przezroczyste brzegi, SHA256 `c667b71253dca70fadfe92b5bb365a3b855f168dbba6594bb2f58902767f3030`.
- [x] `shared:RAIN_HEAVY`: samodzielny atlas 1550 smug intensywnego deszczu, 1280×720 PNG+tRNS, SHA256 `37bd2a34de40b5864b0a99d293bb9aa8c39d8cfbe1c1f51541524c369f70c729`. Nie zawiera mokrych powierzchni ani animacji.
- Oba pliki powstały jako reprodukowalne ilustracje proceduralne, po próbach koncepcyjnych image_gen, a nie jako bezpośrednie kopie pikseli generatora. Sprawdzono podglądy tego samego algorytmu na granatowym tle, format PNG/alfa i po publikacji rzeczywiste Git bloby SHA1 + rozmiar 923506 B. Ścieżki i hashe SHA256 zapisano w BACKLOG i osobnych JSON.
- Pilot Hiellego BASE nadal REWORK, mgła pierwszego planu FOG_NEAR pozostaje REVIEW; nie zaliczamy ich bez pełnej korekty. Stan: **14 DONE, 1 REVIEW, 2 REWORK, 593 TODO, 0 BLOCKED**, 0/49 QA.

### Przebieg 08 — 22.11.2026: mgła pierwszego planu i chmury pierzaste

- [x] `shared:FOG_NEAR` — po ocenie poprzednich 3 prób przygotowano nową, oddzielną warstwę mgły. PNG 1280×720 z tRNS, 4 lekkie smugi, alfa 0–37, 316292 nieprzezroczystych (alfa > 0) pikseli, przezroczyste wszystkie brzegi, SHA-256 `45836998881f7e6dda284f7464599ccbe54612b796bbc8e967fbb86afa958c98`. Obejrzano podgląd na granatowym tle i potwierdzono poprawność dekodowania.
- [ ] `shared:CLOUD_CIRRUS` — nowa kandydacka warstwa 1280×720, alfa 0–45 i brzegi bez szwu, ale fale chmur są zbyt regularne. Zapisana do REVIEW, bez fałszywego DONE. SHA-256 `fe2a31ccab9227aff53963bf9e47cf953b809b835a4935d5af1697caf6370f33`.
- Grafiki rzeczywiście wyprodukowane i utrwalone są **proceduralnymi renderami PNG** po oddzielnych wywołaniach image_gen do koncepcji; nie są kopiami pikseli z obrazów image_gen. Zachowane rozdzielczości natywne, bez sztucznego skalowania. Geometria Hiellego nadal wymaga rozdzielenia.
- Stan po: **15 DONE · 1 REVIEW · 2 REWORK · 592 TODO · 0 BLOCKED**; pełne QA scen: **0/49**.


### Przebieg 09 — 22.11.2026: weryfikacja chmur pierzastych

- [ ] `shared:CLOUD_CIRRUS`: nowy kandydat [PNG V2](../assets/wallpapers/candidates/weather_cloud_cirrus_v2_procedural.png), 1280×720, prawdziwe przezroczyste tło, SHA-256 `32f88aaf3d8b94522c717cebfec34da3ff41a39b471fa1a92fc547518e9f6bda`; wzór jest mniej sinusoidalny niż V1, ale podgląd na ciemnym niebie nadal ujawnia powtarzalną teksturę. Wymaga poprawy wizualnej, więc pozostaje **REVIEW**.
- `zyrardow-hiellego:BASE` i `warszawa-pkin:BASE` pozostają **REWORK**; nie wygenerowano fikcyjnych masterów architektury. Odnotowano niezależną koncepcję image_gen i proceduralny PNG w repo.
- Stan: **15 DONE · 1 REVIEW · 2 REWORK · 592 TODO · 0 BLOCKED**, 0/49 pełnych QA scen. Kolejny etap: finalna korekta cirrusów lub zgodny geometrycznie podział Hiellego.


### Przebieg 09B — 22.11.2026: osobna warstwa padającego śniegu

- [x] `shared:SNOW_FALL` — [PNG](../assets/wallpapers/shared/snow_particles.png) i [metadane](../assets/wallpapers/shared/snow_particles.json). Natywny atlas 1280×720: 1046 drobinek, trzy wielkości, przezroczystość alfa 0–140. Zapisany i ponownie zweryfikowany SHA-256 `40502f5cf831ced3e2d71ad44ba6434f64c8e7f66f4bfb1a9ad7b0c869bec9d6`.
- To statyczne źródło graficzne, niezależne od śniegu zalegającego na dachach lub ziemi, bez udawania gotowej animacji. Podgląd na nocnym niebie zaakceptowany.
- Stan po: **16 DONE · 1 REVIEW · 2 REWORK · 591 TODO · 0 BLOCKED**, pełne QA scen 0/49. Następne: Hiellego BASE, poprawka CLOUD_CIRRUS lub grad.


### Przebieg 10 — 22.11.2026: oddzielne atlasy gradu i rozbryzgów

- [x] `shared:HAIL`: rzeczywisty PNG z kanałem alfa (1280×720), 750 niezależnych gradzin, z drobnymi ogonami ruchu, bez tła i śniegu zalegającego. SHA-256 `8111c1950837277317803b0b3e8e49ec2b268bfb90c1e3fdb70d203564014f91`.
- [x] `shared:SPLASH`: rzeczywisty atlas PNG (1280×720), 32 niezależne komórki 160×180 z drobnymi rozbryzgami i pierścieniami wody. SHA-256 `3d310d2c40ec842691f3860b4ecfb34edb26726661d5e64a9fd0d21d8a672f01`.
- Wygenerowano również osobne koncepcje w narzędziu image_gen; pliki w repo są niezależnymi proceduralnymi rasterami, nie kopiami jego pikseli. Kontrola prototypów 640×360 na granatowym tle, rzeczywiste wymiary i alfa oraz skontrolowany format plików. Szczegółowe sumy i ścieżki zapisane w BACKLOG i manifestach.
- Hiellego BASE i Warszawa BASE pozostają REWORK, CLOUD_CIRRUS REVIEW. Stan: **18 DONE · 1 REVIEW · 2 REWORK · 589 TODO · 0 BLOCKED**, QA scen 0/49. Następny krok: korekta BASE Hiellego albo CLOUD_CIRRUS; `shared:LEAF_PARTICLES` pozostaje gotowe do wykonania.


### Przebieg 11 — 22.11.2026: jesienne liście — osobny atlas

- [x] `shared:LEAF_PARTICLES`: 32 oddzielne graficzne liście (8×4), z zapisem natywnego PNG 1280×720 z tRNS i metadanych komórek. PNG SHA-256 `ced458f90c9ddf09b41f7e10afd446c4d7474c419e9940559cf24f861e6097eb`; wszystkie komórki niepuste, kanał alfa 0–242, osobne przezroczyste marginesy 7 px i miękkie wygaszenie 11 px.
- Pierwsze QA wykryło piksel na brzegu atlasu, dlatego poprawiono przesłanianie/marginesy przed statusem DONE; po zapisie ponownie sprawdzono prawdziwe bajty z GitHuba, CRC32/Adler32, 32 komórki i SHA-256. Materiał to proceduralna ilustracja, nie kopia pikseli image_gen. Pozostaje do późniejszej animacji.
- `zyrardow-hiellego:BASE` oraz `warszawa-pkin:BASE` nadal REWORK; brak bezpiecznie rozdzielonej geometrii, a `shared:CLOUD_CIRRUS` pozostaje REVIEW z widoczną regularnością włókien. Nie zaliczono ich bez QA.
- Stan: **19 DONE · 1 REVIEW · 2 REWORK · 588 TODO · 0 BLOCKED**; pełne QA scen nadal 0/49.


### Przebieg 12 — 22.11.2026: cirrusy z rzeczywistego obrazu image_gen

- [x] `shared:CLOUD_CIRRUS` — [PNG](../assets/wallpapers/shared/cloud_cirrus.png) i [JSON](../assets/wallpapers/shared/cloud_cirrus.json). Podstawa graficzna powstała w rzeczywistym `image_gen`; jej geometrię przezroczystości pobrano do kontrolowanej 128×72 siatki i odtworzono jako 1280×720 PNG indexed8+tRNS bez kolorowych obwódek. To przeróbka wygenerowanego obrazu, nie niezależnie wymyślony kadr. SHA-256 `4b1abe152efc7db7da3dfd795be164c0ba2fdcbf2a39751057de27e0bb40abb7`, alfa 0–242, 175984 pikseli z alfa >0, wszystkie brzegi przezroczyste.
- Obejrzano **kompozycję z rzeczywistych pikseli zapisanych w GitHubie** na granatowym niebie. Kontrole CRC32 wszystkich bloków PNG, pełnego dekodowania, rozmiaru i SHA256 zaliczone. Nie ma układu geometrycznych krzyżujących się kresek, który dyskwalifikował V1/V2. Poprzednich kandydatów nie usunięto; oznaczono jako SUPERSEDED.
- Hiellego BASE i Warszawa BASE nadal REWORK, brak kompletnych warstw rozdzielonego podłoża i budynków. **20 DONE · 0 REVIEW · 2 REWORK · 588 TODO · 0 BLOCKED**; sceny QA: **0/49**. Następny: `zyrardow-hiellego:BASE`, potem `shared:CLOUD_OVERCAST` jeśli podział architektury nadal niewykonalny.


### 22.11.2026 — chmury warstwowe OVERCAST

- [x] `shared:CLOUD_OVERCAST`: [PNG](../assets/wallpapers/shared/cloud_overcast.png) i [manifest](../assets/wallpapers/shared/cloud_overcast.json). Natywny raster 1280×720, PNG indexed8+tRNS, rzeczywista przezroczystość alfa 0–194, SHA-256 `b7dbd168fbf2c0ebaad51c4a2ef09c74f723d18fc179d04d41cdc991e42497ce`. Obraz proceduralny po odrębnej próbie `image_gen`, nie jej bezpośredni eksport. Dokładnie ten sam plik obejrzano po złożeniu na granatowym tle, sprawdzono krawędzie i odczyt Pillow.
- Hiellego BASE i Warszawa BASE pozostają REWORK. Aktualnie **21 DONE · 0 REVIEW · 2 REWORK · 587 TODO · 0 BLOCKED**, QA 0/49. Dalej: poprawka `zyrardow-hiellego:BASE` oraz `shared:PREVIEW` po weryfikacji całości materiałów wspólnych.


### 22.11.2026 — geometria Hiellego / referencje kościoła

- **Rzeczywisty plik PNG** [`architecture_silhouette_v3.png`](../assets/wallpapers/candidates/zyrardow_hiellego_architecture_silhouette_v3.png), natywne 1672×941, indeksowany 1 bit i autentyczna alfa tRNS 0/255. Kontur wyznaczono z realnej generacji `image_gen` z widokiem ceglanej ul. Hiellego i łącznika. Plik wizualnie obejrzany, odczytany ponownie z GitHub, SHA-256 `9b3a39d2df58f92e3b1ddcd2606e9d9f0aaa68e986c26e5f15fb33364d544621`. **To wyłącznie kandydat maski sylwety, nie pełny kolorowy master; Hiellego BASE pozostaje REWORK**. Nie zamrożono perspektywy ani nie dopisano brakujących warstw.
- Zapisano [`reference.json`](../assets/wallpapers/scenes/zyrardow-kosciol/reference.json) i [`camera.json`](../assets/wallpapers/scenes/zyrardow-kosciol/camera.json) dla kościoła Matki Bożej Pocieszenia, z prawami CC BY-SA, opisem autentycznej fasady i szacowanymi punktami kadru. **`REF=REVIEW`**, dopóki nie zostanie bezpośrednio obejrzane dokładnie wybrane zdjęcie z Wikimedia i porównana geometria.
- Stan: **21 DONE · 1 REVIEW · 2 REWORK · 586 TODO · 0 BLOCKED**; pełne QA scen 0/49. Następny krok: poprawa maskowania/kadru Hiellego i pełny BASE lub zamknięcie `zyrardow-kosciol:REF` po wizualnej kontroli źródła.


### 2026-11-22 — Hiellego: powtarzalny podział BASE (w trakcie)

W bieżącym przebiegu powstała nowa neutralna ilustracja architektury image_gen (lokalny kandydat) i 3 rzeczywiste PNG 1672×941 rozdzielające w przybliżeniu wcześniejszą scenę na daleki bruk, bliski bruk i zabudowę. Lokalnie sprawdzono odtworzenie identycznych pikseli po złożeniu. Do repo dodano skrypt Pillow i workflow Actions, który ma utrwalić kandydatów. Nie potwierdzono jeszcze jego wykonania ani poprawności granic warstw, więc Hiellego BASE nadal nie jest DONE. Licznik statusów bez zmian.


**Wynik próby automatycznego eksportu:** workflow Hiellego [run 45031912667](https://github.com/husk007/AA-launcher-/actions/runs/45031912667) zakończył się błędem przed odnotowaniem kroków. Brak potwierdzonego transferu binarnych PNG do GitHub. Trzy zweryfikowane lokalnie pliki są dostępne w paczce rozmowy, ale nadal nie mogą otrzymać statusu DONE. Blokada zapisu pozostaje do usunięcia.
