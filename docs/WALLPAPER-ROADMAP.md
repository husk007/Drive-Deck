**Kontrola 2026-11-24T06:12:00Z:** P0 — Wroclaw, Poznan, Lodz: 3 BASE REVIEW -> REWORK po porownaniu rzeczywistych kompozytow i 3 wybranych fotografii. 9 zrodlowych PNG: 9/9 lokalnych kontroli check_file PASS, 6/9 pelnych zdalnych SHA-256; 6 kompozytow i 3 mapy rol lokalnie (nie runtime). 69 DONE, 6 REVIEW, 12 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. 0 nowych produkcyjnych PNG/generacji/DONE. [Raport](wallpapers/audit/2026-11-24/p0-urban-native-review.md).

**Kontrola 2026-11-24T04:08Z:** P0: odzyskano archiwum P0, sprawdzono 9 rzeczywistych warstw RGBA (audit_assets.check_file 9/9) i zlozono 6 lokalnych natywnych kompozytow na tlach testowych. Warszawa BASE REWORK (brak basenu fontanny), Krakow i Gdansk REVIEW, Hiellego REWORK po dodatkowej kontroli referencji. 69 DONE, 9 REVIEW, 6 REWORK, 526 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. PNG produkcyjne/generacje 0. [Raport](wallpapers/audit/2026-11-24/p0-recovered-fixtures.json).

**Kontrola 2026-11-24T03:00:32Z:** P0 shared PREVIEW: odtworzono wygasłą dzierżawę, przejrzano 20 rzeczywistych metadanych. Naprawiono błąd tekstowego compositing cirrus, błędny krok powielania miniatur i pomiar krawędzi w skali miniatury. 10/10 lokalnych testów pomocniczych PASS (wycinki metadanych i syntetyczne fixtures). Brak pełnych PNG/checkoutu, audytu PNG i kompozytów, więc shared PREVIEW REVIEW, QA TODO. 69 DONE, 10 REVIEW, 5 REWORK, 526 TODO; 610 rekordów, BASE 0/49, pełne QA 0/49, PNG/generacje 0. [Raport](wallpapers/audit/2026-11-24/p0-shared-metadata-repeat-gate.json).

**Kontrola 2026-11-24T01:00:05Z:** P0, niezależna ocena istniejących BASE kościoła i Mazur: oba REVIEW → REWORK. Kościół ma zbyt szeroką fasadę względem wysokości, nieprawidłowy szczyt, hełmy i otoczenie. Mazury mają niewłaściwą wysokość kamery oraz ślady trzcin w warstwie wody i nasady w piasku. Obejrzano 6 rzeczywistych plików repo i 3 zdjęcia. **69 DONE, 10 REVIEW, 5 REWORK, 526 TODO /610; BASE 0/49, pełne QA 0/49.** PNG/kompozyty/generacje 0. Brak pełnego checkoutu, brak nowego audytu PNG. [Raport](wallpapers/audit/2026-11-24/p0-alternate-base-review.json).

**Kontrola 2026-11-24T00:00:11Z:** P0: dodano bramkę ścisłej rekonstrukcji trzech rzeczywistych warstw Hiellego z kontrolą finalnych bajtów SHA-256 (Python hashlib), zgodności RGBA względem mastera i weryfikacją PNG. **6/6 lokalnych testów na syntetycznych fixtures PASS**, z integracją do narzędzia pełnego shared PREVIEW. Workflow oddaje wynik do oceny jako artifact, bez automatycznego zapisu na main. **Nie uruchomiono jeszcze na kompletnych prawdziwych PNG — brak natywnego checkoutu i runner GitHub zgłasza nadal 0 kroków.** DONE 69, REWORK 3, TODO 526, REVIEW 12 /610; BASE zaakceptowane **0/49**, pełne QA **0/49**, nowe PNG/generacje **0**. [Raport](wallpapers/audit/2026-11-24/p0-native-base-gate.json).

**Kontrola 2026-11-23T23:03:00Z:** REF Żuławy (wiatrak Palczewo), Dolina Wisły (łachy i ramiona), Mazowsze (głowiaste wierzby) DONE. **49/49 REF**, **69/610 DONE**, 11 REVIEW, 3 REWORK, 1 BLOCKED, 526 TODO. BASE zaakceptowane **0/49**, pełne QA **0/49**. 6 JSON, nowe PNG/generacje/kompozyty **0**. Źródła obejrzane i rozdzielone od praw do ich pikseli, bez zamrożenia masterów. [Raport](wallpapers/audit/2026-11-23/ref-batch-zulawy-wisla-mazowsze.json).

**Kontrola 2026-11-23T22:07:59.466Z:** REF Puszcza Białowieska (martwe drewno), Roztocze (Stawy Echo) i Pojezierze Pomorskie (Drawsko, Warniłęg–Uraz) zapisane jako źródłowe, obejrzane fotoreferencje. 6 JSON odczytanych z GitHub i zweryfikowanych parsowaniem, długościami, Git blob i SHA-256 JS (nie przez Python hashlib na zdalnych bajtach). **66/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 529 TODO**; BASE **0/49**, pełne QA **0/49**, PNG/kompozyty/generacje **0**. [Raport](wallpapers/audit/2026-11-23/ref-batch-bialowieza-roztocze-drawsko.json).

**Kontrola 2026-11-23T21:06:46.232Z:** REF Bałtyk (wybrzeże Słowińskiego PN), Kaszuby (Jezioro Ostrzyckie) i Jura (ruiny Ogrodzieńca) zapisane jako zewnętrzne, obejrzane fotoreferencje; 6 JSON zweryfikowanych odczytem bajtów i SHA-256 w JS (implementacja sprawdzona na wzorcach Python hashlib; bez bezpośredniego hashlib dla zdalnych bajtów). **63/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 532 TODO**; BASE **0/49**, pełne QA **0/49**. PNG 0, generacje 0. Źródłowych zdjęć nie kopiowano, prawa do ich ponownego użycia niepotwierdzone. [Raport](wallpapers/audit/2026-11-23/ref-batch-baltyk-kaszuby-jura.json).

**Kontrola 2026-11-23T20:16:49.747Z:** REF Beskidy — Babia Góra, Bieszczady — Połonina Caryńska, Karkonosze — Śnieżne Kotły. **60/610 DONE**, 10 REVIEW, 3 REWORK, 2 BLOCKED, 535 TODO; 0/49 BASE i 0/49 QA, bez nowych PNG i generacji. [Raport](wallpapers/audit/2026-11-23/ref-batch-beskidy-bieszczady-karkonosze.json).

**Kontrola 2026-11-23T19:09:47.763Z:** Trzy REF: Słupsk — ratusz, Wałbrzych — Książ, Tatry — Morskie Oko. Dwa JSON na scenę, kontrola zdalnych blobów i SHA-256 (JS); **57/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 538 TODO**. BASE **0/49**, QA scen **0/49**; brak PNG i generacji. [Raport](wallpapers/audit/2026-11-23/ref-batch-slupsk-ksiaz-tatry.json).

**Kontrola 2026-11-23T18:02:10.038Z:** REF Legnica (Śledziówki), Tarnów (ratusz) i Koszalin (katedra) DONE; 6 JSON ze wskazanymi i obejrzanymi fotografiami, zdalny odczyt oraz zgodny Python hashlib SHA-256 / Git blob. **54/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 541 TODO**. BASE **0/49**, pełne QA **0/49**, PNG **0**, generacje **0**. [Raport](wallpapers/audit/2026-11-23/ref-batch-legnica-tarnow-koszalin.json). P0 pilot/shared bez zmian.

**Kontrola 2026-11-23T17:05:14Z:** 3 fotoreferencje REF Gorzów, Zielona Góra, Płock ukończone; 6 JSON na main, ponownie odczytanych i porównanych z SHA-256 Python hashlib i Git blob. **51/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 544 TODO**. BASE **0/49**, pełne QA **0/49**; nowe PNG/generacje **0**. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-gorzow-zielona-plock.json). Hiellego/shared/Mazury bez zmian.

# DriveDeck — plan wykonania biblioteki tapet warstwowych
**QA 2026-11-23T16:15Z:** Bezpośrednie porównanie wybranego kadru Onet nr 1 z rzeczywistym kompozytem audytu Hiellego v7 wykazało konkretną niezgodność wyposażenia/nasadzeń: lewe puste donice w BASE przy lewym railing i prawych drzewach na fotografii. Etap `zyrardow-hiellego:BASE` zmieniono z REVIEW na **REWORK**. Bez nowych grafik i bez zatwierdzania korzeni. **48 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 547 TODO = 610; BASE 0/49, QA 0/49.** [Dowód](wallpapers/audit/2026-11-23/hiellego-planting-reference-v1.json). Historyczny opis niżej pozostaje bez zmian.


**Aktualizacja 2026-11-23:** Trzy nowe REF: Sopot, Elbląg, Kalisz. Sześć JSON zdalnie odczytanych, SHA-256 policzone przez Python `hashlib` i porównane z potwierdzonymi bajtami Git. **48 DONE / 610**, 11 REVIEW, 2 REWORK, 2 BLOCKED, 547 TODO. BASE **0/49**, pełne QA **0/49**. Brak nowych PNG i generacji. [Raport partii](wallpapers/audit/2026-11-23/ref-batch-sopot-elblag-kalisz.json). Faza nadal P0.

Aktualizacja planu: **22 listopada 2026**. Zakres `assets-v1` pozostaje zamknięty: **49 scen, 12 etapów na scenę oraz 22 zadania wspólne, razem 610 rekordów**. Wymagania materiałów i odbioru pozostają obowiązujące. Historia przebiegów znajduje się w [RUNS.md](wallpapers/RUNS.md) i historii Git; ten dokument opisuje bieżącą kolejność i warunki ukończenia.

Dokumenty powiązane: [audyt](wallpapers/AUDIT-2026-11-22.md), [strategia produkcji](wallpapers/PRODUCTION-PLAN.md), [plan aplikacji](../ROADMAP.md), [BACKLOG.json](wallpapers/BACKLOG.json), [specyfikacja warstw](LAYERED-WALLPAPERS.md), [kontrakty wyników](wallpapers/OUTPUT-CONTRACTS.json) i [RUNBOOK.md](wallpapers/RUNBOOK.md).

## 1. Co robimy teraz

**M0 kodu i poprawa pilota biegną równolegle.** M0 obejmuje odtwarzalne CI/APK oraz prosty odtwarzacz PNG i manifestu z ręcznym wyborem warstw. Nie czeka na 49 gotowych scen. Test budowania, uruchomienie APK i pomiary renderera wymagają własnych dowodów; zapis planu nie potwierdza ich wykonania.

Audyt Hiellego wymaga ponownego odbioru dwóch etapów:

- **BASE → REVIEW:** fotografia Onet nr 1 potwierdziła orientację kadru. Do zamknięcia pozostaje ocena wyposażenia i nasadzeń oraz kompletność porównania z referencją. Poprawny techniczny rozdział pikseli nie zastępuje tej oceny.
- **DEPTH → REWORK:** należy wyjaśnić cztery niespójne SHA-256 oraz poprawić semantykę przesłon. Podział klas architektura/teren nie zapewnia sam z siebie zasłaniania pnia przez przednią ściankę donicy.

Obecne pliki mogą służyć M0 jako jawne materiały testowe (`fixtures`), z podaną wersją, hashem i ograniczeniami. Nie są zatwierdzoną sceną produkcyjną ani wzorcem prawidłowej głębi. Zależnych etapów nie odbieramy na podstawie unieważnionej kontroli. Szczegóły i dowody opisuje raport audytu; liczniki po korekcie statusów pochodzą z BACKLOG.

Przed seryjną produkcją pozostałych **48 scen** potwierdzamy źródło, kadr i docelowy styl pierwszego pilota. Referencje i inwentaryzację niezależnych lokalizacji można zbierać wcześniej. Własności techniczne mastera, zgodność z rzeczywistym miejscem i wygląd artystyczny mają odrębne dowody.

## 2. Kolejność i osobne odbiory

| Etap pracy | Wynik | Warunek przejścia |
|---|---|---|
| M0, równolegle z grafiką | CI/APK, lokalny odtwarzacz PNG/manifestu, ręczne sterowanie, jawne fixtures | Faktyczny build i uruchomienie; kontrola kadru, alfy i podstawowych kosztów renderowania |
| Dowód pilota i kontraktu | Potwierdzony kadr/styl, poprawione BASE/DEPTH, działający odczyt i złożenie; kościół oraz `region-mazury` sprawdzają inne typy scen | Dowody źródła, bajtów, semantyki i integracji wymaganych do seryjnej pracy |
| Katalog podstawowych tapet | Fala REF+BASE wszystkich 49 scen, przyrostowo pokazywana w aplikacji | Jawny brak sezonów/efektów; odbiór REF/BASE nie oznacza pełnego QA sceny |
| Pierwsza pełna scena | Dokończone pnie, sezony, LIGHT/SURFACE, shared QA, pełne PREVIEW/QA pilota i jego integracja | Osobny odbiór materiałów i aplikacji; praca może biec równolegle z katalogiem podstawowym |
| Rozwijanie pozostałych warstw | Pakiety według gotowości i cech kadru, przyrostowa integracja | Nie kończymy automatycznie 12 etapów jednego miasta przed pokazaniem następnego; cel 49/49 QA pozostaje |
| Późniejsze mechanizmy aplikacji | GPS, pogoda, astronomia i animacje | Sprawdzony renderer oraz własne testy danych i zachowania; bez oczekiwania na cały katalog |

Zadania wybieramy według **aktualnej fazy PRODUCTION-PLAN oraz gotowych zależności**; `queue_order` rozstrzyga remisy. Przed dowodem pilota i kontraktu pierwszeństwo mają ich udokumentowane przeszkody oraz kontrola materiałów wspólnych. Po tym dowodzie poszerzamy katalog podstawowych tapet i rozwijamy warstwy partiami. Celem przebiegu jest **domknięcie pilota albo użyteczny pakiet pracy nad 2–4 niezależnymi scenami**. To sposób organizacji pracy, nie obietnica ukończenia 2–4 scen w godzinę i nie nakaz czterech generacji. Po wykazanym powrocie do tej samej przeszkody obowiązują limity z RUNBOOK.

## 3. Zamknięty zakres 49 scen

| Część | Sceny | Zadania scen | Zadania wspólne |
|---|---:|---:|---:|
| Dwie sceny Żyrardowa | 2 | 24 | — |
| Pozostałe miasta P0 | 9 | 108 | — |
| Miasta P1 | 24 | 288 | — |
| Regiony | 14 | 168 | — |
| Materiały współdzielone | — | — | 22 |
| **Razem** | **49** | **588** | **22** |

To **34 miasta na 35 scenach i 14 regionów**. Żyrardowa Hiellego i kościoła Matki Bożej Pocieszenia nie łączymy w fikcyjny widok. Kolejne P2 i dodatkowe ujęcia nie dochodzą automatycznie do `assets-v1`. 610 etapów nie oznacza 610 obrazów ani 610 godzin pracy.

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

## 4. Dwanaście etapów jako lista odbioru

| Etap | Co powstaje | Warunek odbioru |
|---|---|---|
| `REF` | `reference.json` i `camera.json`: źródła, prawa użycia, wybrany kadr, rozpoznawalne detale, wymiary i punkty kontrolne | Zdjęcie obejrzane; rzeczywisty widok, kotwice i inwentaryzacja obecności roślin, wody oraz lamp |
| `BASE` | Neutralna architektura, daleki i bliski teren, manifest bazowy | Potwierdzony kadr i styl względem referencji; poprawna alfa; bez nieba, ciał niebieskich, świecących okien, opadów i sezonowych liści |
| `DEPTH` | Maski przesłaniania tyłu, głównego planu i przodu oraz opis głębi | Rzeczywiste przesłony, w tym donice przed pniami; prześwity i kolejność sprawdzone w złożeniu, nie tylko podział klas |
| `TRUNKS` | Stałe pnie i główne konary oraz kotwice koron | Zgodne położenie pni we wszystkich sezonach, podział przód/tył |
| `SPRING` | Wiosenne korony i roślinność gruntu | Pasują do pni; geometria sceny nie zmienia się |
| `SUMMER` | Letnie korony i roślinność gruntu | Ten sam kadr i gatunki; bez przemieszczania budynków i gałęzi |
| `AUTUMN` | Jesienne korony, roślinność gruntu i ewentualne nieruchome liście | Złote/pomarańczowe kolory tylko tam, gdzie roślinność występuje i ma to sens |
| `WINTER` | Zimowy stan roślinności i podłoża | Liściaste bez letnich koron, iglaste zachowują swój charakter; zalegający śnieg pozostaje osobno |
| `LIGHT` | Maski okien i lamp, iluminacja powierzchni oraz poświata | Wyłączenie warstw usuwa emisję; maski odpowiadają rzeczywistym oknom i oprawom |
| `SURFACE` | Maski mokrości, wody i oddzielne warstwy zalegającego śniegu | Mokrość niezależna od opadu; śnieg na właściwych powierzchniach i we właściwej głębi |
| `PREVIEW` | Siedem statycznych kontroli: cztery pory roku, deszcz/mokrość, głębia mgły i alfa | Podglądy powstają z istniejących warstw; zapisany skład i ustawienia |
| `QA` | Manifest z hashami, raport kontroli i pakiet sceny | Wszystkie wymagane pliki ponownie pobrane; SHA-256 z bajtów zgodne; kontrola semantyki i warstw zakończona |

Wymagane ścieżki określa `expected_outputs` w BACKLOG, a ich znaczenie — OUTPUT-CONTRACTS. Ta sama liczba etapów nie wymusza generowania nieobecnych elementów. Pakiet może obejmować kilka wyjść technicznych z jednego źródła; liczba wywołań generatora wynika z potrzeb obrazu.

### Zależności i praca częściowa

Odbiory przestrzegają zależności zapisanych w BACKLOG: REF → BASE → DEPTH; TRUNKS wymaga bazy i głębi; sezony wymagają także pni lub uzasadnionego N_A. LIGHT ma własną gałąź od BASE/DEPTH. Końcowy PREVIEW wymaga lokalnego kompletu oraz shared QA, a QA zamyka scenę po podglądach. Wcześniejszy status nie zwalnia z ponownej oceny, gdy audyt wykazał brak dowodu albo wadę.

W trakcie pracy można przygotowywać niezależne wyjścia, np. mokrość i wodę z istniejących powierzchni. Odbiór całego SURFACE nadal wymaga spełnienia jego kontraktu i zależności. Taki częściowy postęp zapisujemy jako istniejące wyniki, bez przedwczesnego DONE.

**Podgląd powstaje po każdej nowej lub zmienionej warstwie.** Obejmuje właściwą bazę, sąsiednie warstwy i obiekt, który ma ją zasłaniać. Ten podgląd roboczy nie zalicza automatycznie końcowego PREVIEW; finał nadal obejmuje siedem wymaganych wariantów. Odbiór etapu, końcowy odbiór sceny i jej integracja z aplikacją pozostają odrębne.

### Inwentaryzacja i uzasadnione wyłączenia

Już w REF zapisujemy obecność architektury, drzew liściastych i iglastych, roślinności gruntu, wody, okien oraz lamp. Każde N_A i `qa.output_waivers` musi wynikać z obejrzanego kadru, z podanym powodem i wpływem na pozostałe warstwy. Nie dodajemy drzew, lamp, wody ani budynków tylko po to, by wypełnić tabelę.

Naturalna scena bez sztucznego światła może mieć LIGHT=N_A; kadr rzeczywiście bez drzew może mieć TRUNKS=N_A. Zimowa korona drzewa liściastego może być świadomie pusta, lecz iglaste zachowują swój charakter. Brak wody wyłącza tylko odpowiednią maskę; nie zwalnia ze sprawdzenia mokrości. Brak budynków nie wyłącza BASE. REF, BASE, DEPTH, PREVIEW i końcowe QA scen pozostają obowiązkowe; QA nie może otrzymać N_A.

## 5. Materiały wspólne — 22 zadania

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

Faza Księżyca pozostaje niezależna od pełnej tekstury tarczy; poświaty mają osobne pliki. Opad jest oddzielony od lokalnych masek mokrości i warstw zalegającego śniegu. Atlas nie potwierdza działającej animacji. Po ukończeniu wymaganych materiałów ich PREVIEW i QA realizujemy bez oczekiwania na ukończenie scen.

## 6. Sposób wykonania i dowody jakości

### Materiał artystyczny i pliki techniczne

Imagegen służy do tworzenia nowych realistycznych materiałów oraz edycji artystycznych zgodnych z potwierdzonym stylem. Maski, rejestrację, wycięcia według zapisanej geometrii, kadry kontrolne, kompozycje, bezstratną kompresję, metadane i paczki wykonujemy deterministycznie z istniejących źródeł. Nie generujemy od nowa obrazu tylko dlatego, że potrzeba osobnego pliku wyjściowego. Eksport zapisuje wersję źródła, transformację i reguły alfy; próbne wywołanie imagegen nie jest warunkiem wykonania technicznego etapu.

Preferowany master: **2048×1152, 16:9, PNG RGBA8, sRGB, alfa bez premultiplikacji**. Inny natywny rozmiar jest dopuszczalny i musi zostać odczytany z pliku oraz zapisany w camera.json. Wszystkie pełne warstwy jednej sceny zachowują wspólny natywny kadr i przezroczyste marginesy. Nie powiększamy obrazu dla pozornej zgodności z deklaracją 4K; nie przycinamy każdej warstwy do jej obiektu. Wymiary sprite'ów wspólnych i sposób użycia zapisujemy osobno.

Po odbiorze BASE zamrażamy perspektywę, horyzont, obrysy, układ okien i kotwice. Rozdzielczość materiału nie jest specyfikacją ekranu samochodu. W M0 sprawdzamy realny obszar wyświetlania i kadrowanie, zanim ten sam problem zostanie powielony w kolejnych scenach.

### Trzy poziomy kontroli

1. **Plik i źródło:** rzeczywisty format, rozmiar, alfa na białym/czarnym/kolorowym tle, wejściowy master oraz zdalne bajty zgodne z metadanymi.
2. **Znaczenie i dopasowanie warstw:** referencja miejsca, punkty kontrolne, styl, okna, prześwity, styki pni z podłożem oraz przesłanianie przez donice i inne obiekty. Oględziny w skali 100% i kompozycja z właściwymi warstwami, również dla mgły i opadu. Maska techniczna opisuje siłę działania; nie jest samodzielną ilustracją.
3. **Integracja:** manifest jest poprawnie interpretowany w aplikacji, a kadr, kolejność, alfa, braki danych i koszt renderowania przechodzą własną kontrolę. Przejście poziomu 1 nie oznacza poziomu 2 ani 3.

SHA-256 obliczamy z **rzeczywistych bajtów** przez `hashlib.sha256(...)`. Po publikacji pobieramy pełny plik z docelowej rewizji i ponownie liczymy SHA-256 oraz rozmiar. Zapisujemy wynik odczytu, ścieżkę i rewizję. Hash z promptu, wcześniejszy wpis JSON, samo Git blob SHA-1 albo deklaracja przesłania nie zastępują tego sprawdzenia.

Zerowa różnica ponownego złożenia mówi wyłącznie o odtworzeniu wskazanego mastera. Nie dowodzi, że master odpowiada referencji, a podział klas stanowi właściwe przesłony. Również poprawny hash nie dowodzi semantyki. Znana wada maski lub brak wymaganej oceny utrzymuje REVIEW/REWORK mimo technicznego PASS.

## 7. Statusy, cykliczna praca i dokumentacja

| Status | Znaczenie |
|---|---|
| TODO | Praca nie została rozpoczęta |
| IN_PROGRESS | Aktywna praca z dzierżawą i identyfikatorem przebiegu |
| REVIEW | Istniejący kandydat czeka na konkretną ocenę |
| REWORK | Wskazana wada wymaga poprawy |
| BLOCKED | Konkretna przeszkoda dostępu, narzędzia lub informacji jest zapisana |
| DONE | Wszystkie obowiązujące wyniki trwale istnieją i przeszły właściwe kontrole |
| N_A | Etap nie dotyczy rzeczywistego kadru; wyłączenie uzasadniono i sprawdzono |

BACKLOG jest kanonicznym stanem 610 rekordów. W `artifacts` zapisujemy ścieżkę, trwały adres/rewizję, SHA-256 z bajtów, liczbę bajtów, typ mediów, rzeczywiste wymiary/kanały i czas weryfikacji. `qa.checks` ma wyniki z dowodami, a `qa.output_waivers` konkretne wyłączenia. Brak dowodu nie staje się PASS przez przepisanie wcześniejszego opisu.

Przebieg realizuje [RUNBOOK](wallpapers/RUNBOOK.md). Utrzymujemy jedną dzierżawę publikacji stanu; niezależna praca nad kodem M0 nie zmienia statusów grafiki. Po każdej nowej warstwie wykonujemy podgląd, a przed DONE — właściwy odbiór i odczyt zdalny. Najwyżej dwie celowane korekty konkretnej wady w przebiegu. Po trzech powrotach do tej samej przeszkody zapisujemy przyczynę oraz warunek wznowienia i przechodzimy do innego wykonalnego zadania. Nowa nazwa wersji nie zeruje historii tej przeszkody.

Częstotliwość i identyfikator zadania znajdują się w [AUTOMATION.json](wallpapers/AUTOMATION.json); dokument planu sam nie zmienia ani nie potwierdza działania harmonogramu. Częstotliwość wywołań nie jest gwarancją czasu pracy generatora, liczby zaakceptowanych scen ani daty zakończenia.

Kandydaci pozostają w `assets/wallpapers/candidates/`; przyjęte pliki i manifesty trafiają do `scenes/<scene_id>/` lub `shared/`. Zachowujemy pochodzenie oraz wersję wybranego materiału. Odrzucone warianty opisujemy jako historyczne w CANDIDATES i RUNS, bez gromadzenia kolejnych równorzędnych „aktualnych” wersji. Istnienie pliku pod docelową nazwą nie jest dowodem jego odbioru.

Zdjęcia referencyjne mają zapisane źródło i prawa użycia. Rozpowszechnianie obrazu wejściowego w paczce wymaga właściwej zgody/licencji; wykorzystanie go do oceny geometrii nie oznacza automatycznie prawa do jego publikacji.

## 8. Warunek zakończenia

Biblioteka `assets-v1` jest zamknięta dopiero, gdy:

1. Wszystkie **610 rekordów** mają DONE albo uzasadnione N_A; **49 QA scen i shared QA mają DONE**.
2. Wymagane pliki i paczki zostały ponownie pobrane, a ich SHA-256 i rozmiary zgadzają się z manifestami.
3. Wszystkie wymagane kontrole semantyki, rejestracji, przesłaniania i wyglądu zostały wykonane; brak nierozwiązanych usterek oraz wymaganych kandydatów oczekujących na ocenę.
4. Istnieją `assets/wallpapers/catalog.json` i `assets/wallpapers/FINAL-REPORT.md`, rozróżniające wykonanie od uzasadnionych wyłączeń.

Dopiero wtedy aktualizujemy completion i wyłączamy właściwe zadanie produkcji przez jego istniejący identyfikator. Brak możliwości wyłączenia zapisujemy jawnie; kolejne wykonanie ponawia zakończenie bez nowych generacji. Ukończenie grafiki nie potwierdza kompilacji, działania GPS/pogody/astronomii ani zgodności z Android Auto — te wyniki mają oddzielne odbiory w ROADMAP projektu.

## 9. Bieżący postęp

**Aktualizacja 2026-11-24.** Dodano kandydatów BASE dla Bałtyku (4 PNG), Kaszub (3 PNG) i Jury (3 PNG). Obejrzano złożenia na jasnym i ciemnym niebie. Trzy etapy BASE mają status REVIEW. **69 DONE, 12 REVIEW, 6 REWORK, 523 TODO**. Zaakceptowane BASE **0/49**, pełne QA scen **0/49**.

**Aktualizacja 2026-11-23.** Dodano 14 brakujących podglądów P0. [Śniardwy v2](../assets/wallpapers/candidates/region-mazury-v2/base_manifest.json) mają osobne plany terenu, wodę, maskę i trzciny nad taflą. BASE Mazur jest w REVIEW. **66 DONE, 11 REVIEW, 3 REWORK, 1 BLOCKED, 529 TODO**. Zaakceptowane BASE **0/49**, pełne QA scen **0/49**.

<!-- PROGRESS:START -->

**Kontrola 2026-11-24T05:04:31.197Z:** P0 — niezalezny odbior nowych kandydatow Baltyku, Kaszub i Jury: 10 rzeczywistych PNG RGBA8 zdekodowanych, 3 podglady i 3 dokladne fotoreferencje obejrzane. BASE wszystkich trzech REVIEW -> REWORK (kadr i semantyka granic). 69 DONE, 9 REVIEW, 9 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49; nowe PNG/kompozyty/generacje 0. Brak masterow i pelnego audytu Python. [Raport](wallpapers/audit/2026-11-24/p0-regional-native-review.md).

Stan po przebiegu 2026-11-23T15:16:41.220Z · **48 DONE · 11 REVIEW · 2 REWORK · 2 BLOCKED · 547 TODO**. QA pełnych scen **0/49**; zatwierdzone BASE **0/49**. W tym przebiegu REF Sopot, Elbląg i Kalisz: 6/6 JSON odczytanych z przypiętego commitu i potwierdzonych przez `hashlib`. Nie ma nowych PNG, generacji ani kompozytów.

| Scena | Etapy DONE | Bieżący stan |
|---|---:|---|
| Żyrardów — Hiellego | 1/12 | BASE REVIEW; DEPTH/TRUNKS REWORK. Pnie niezgodne z nasadzeniem, koron sezonowych nie zatwierdzono. |
| Żyrardów — kościół | 1/12 | BASE REVIEW. [Trzy warstwy](../assets/wallpapers/candidates/field-batch-v1/zyrardow-kosciol). |
| Warszawa | 1/12 | REF DONE: [foto, kadr i kamery](../assets/wallpapers/scenes/warszawa-pkin/reference.json) + [camera](../assets/wallpapers/scenes/warszawa-pkin/camera.json); BASE REVIEW (niezatwierdzony). |
| Kraków | 1/12 | BASE REVIEW. [Trzy warstwy](../assets/wallpapers/candidates/field-batch-v1/krakow-sukiennice). |
| Gdańsk | 1/12 | BASE REVIEW. [Trzy warstwy](../assets/wallpapers/candidates/field-batch-v1/gdansk-zuraw). |
| Wrocław | 1/12 | REF DONE: [kadr i źródła](../assets/wallpapers/scenes/wroclaw-ratusz/reference.json) + [kamera](../assets/wallpapers/scenes/wroclaw-ratusz/camera.json); kandydat BASE pozostaje REVIEW. |
| Poznań | 1/12 | REF DONE: [kadr i źródła](../assets/wallpapers/scenes/poznan-ratusz/reference.json) + [kamera](../assets/wallpapers/scenes/poznan-ratusz/camera.json); kandydat BASE pozostaje REVIEW. |
| Łódź | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/lodz-manufaktura/reference.json) i [camera](../assets/wallpapers/scenes/lodz-manufaktura/camera.json). BASE REVIEW: [wcześniejsze kandydaty](../assets/wallpapers/candidates/field-batch-v1/lodz-manufaktura). |
| Katowice | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/katowice-spodek/reference.json) i [camera](../assets/wallpapers/scenes/katowice-spodek/camera.json). BASE REVIEW: [wcześniejsze kandydaty](../assets/wallpapers/candidates/field-batch-v1/katowice-spodek). |
| Gdynia | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/gdynia-dar-pomorza/reference.json) i [camera](../assets/wallpapers/scenes/gdynia-dar-pomorza/camera.json); BASE REVIEW: [wcześniejszy kandydat](../assets/wallpapers/candidates/field-batch-v1/gdynia-dar-pomorza). |
| Szczecin | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/szczecin-waly-chrobrego/reference.json) i [camera](../assets/wallpapers/scenes/szczecin-waly-chrobrego/camera.json); BASE REVIEW: [wcześniejszy kandydat](../assets/wallpapers/candidates/field-batch-v1/szczecin-waly-chrobrego). |
| Bydgoszcz | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/bydgoszcz-spichrze/reference.json) i [camera](../assets/wallpapers/scenes/bydgoszcz-spichrze/camera.json). BASE TODO, bez zatwierdzonego PNG. |
| Toruń | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/torun-ratusz/reference.json) i [camera](../assets/wallpapers/scenes/torun-ratusz/camera.json); BASE TODO. |
| Lublin | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/lublin-brama-krakowska/reference.json) i [camera](../assets/wallpapers/scenes/lublin-brama-krakowska/camera.json); BASE TODO. |
| Rzeszów | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/rzeszow-ratusz/reference.json) i [camera](../assets/wallpapers/scenes/rzeszow-ratusz/camera.json); BASE TODO. |
| Białystok | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/bialystok-palac-branickich/reference.json) i [camera](../assets/wallpapers/scenes/bialystok-palac-branickich/camera.json); BASE TODO. |
| Olsztyn | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/olsztyn-zamek/reference.json) i [camera](../assets/wallpapers/scenes/olsztyn-zamek/camera.json); BASE TODO. |
| Opole | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/opole-ratusz/reference.json) i [camera](../assets/wallpapers/scenes/opole-ratusz/camera.json); BASE TODO. |
| Kielce | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/kielce-palac-biskupow/reference.json) i [camera](../assets/wallpapers/scenes/kielce-palac-biskupow/camera.json); BASE TODO. |
| Radom | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/radom-ratusz/reference.json) i [camera](../assets/wallpapers/scenes/radom-ratusz/camera.json); BASE TODO. |
| Częstochowa | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/czestochowa-jasna-gora/reference.json) i [camera](../assets/wallpapers/scenes/czestochowa-jasna-gora/camera.json); BASE TODO. |
| Bielsko-Biała | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/bielsko-biala-ratusz/reference.json) i [camera](../assets/wallpapers/scenes/bielsko-biala-ratusz/camera.json); BASE TODO. |
| Gliwice | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/gliwice-radiostacja/reference.json) i [camera](../assets/wallpapers/scenes/gliwice-radiostacja/camera.json); BASE TODO. |
| Zabrze | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/zabrze-wieza-cisnien/reference.json) i [camera](../assets/wallpapers/scenes/zabrze-wieza-cisnien/camera.json); BASE TODO. |
| Sopot | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/sopot-molo/reference.json) i [camera](../assets/wallpapers/scenes/sopot-molo/camera.json); BASE TODO. |
| Elbląg | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/elblag-brama-targowa/reference.json) i [camera](../assets/wallpapers/scenes/elblag-brama-targowa/camera.json); BASE TODO. |
| Kalisz | 1/12 | REF DONE: [reference](../assets/wallpapers/scenes/kalisz-ratusz/reference.json) i [camera](../assets/wallpapers/scenes/kalisz-ratusz/camera.json); BASE TODO. |
| Gorzów Wielkopolski | 0/12 | REF TODO; BASE TODO |
| Zielona Góra | 0/12 | REF TODO; BASE TODO |
| Płock | 0/12 | REF TODO; BASE TODO |
| Legnica | 0/12 | REF TODO; BASE TODO |
| Tarnów | 0/12 | REF TODO; BASE TODO |
| Koszalin | 0/12 | REF TODO; BASE TODO |
| Słupsk | 0/12 | REF TODO; BASE TODO |
| Wałbrzych | 0/12 | REF TODO; BASE TODO |
| Tatry | 0/12 | REF TODO; BASE TODO |
| Beskidy | 0/12 | REF TODO; BASE TODO |
| Bieszczady | 0/12 | REF TODO; BASE TODO |
| Karkonosze / Sudety | 0/12 | REF TODO; BASE TODO |
| Bałtyk | 1/12 | REF DONE. BASE REWORK. [4 grafiki PNG](../assets/wallpapers/candidates/region-baltyk-v1/base_manifest.json) i [podgląd warstw](../assets/wallpapers/candidates/region-baltyk-v1/preview_layers.jpg). |
| Mazury | 1/12 | REF DONE. BASE REVIEW: [manifest v2](../assets/wallpapers/candidates/region-mazury-v2/base_manifest.json), [złożenia i maska](../assets/wallpapers/candidates/region-mazury-v2/preview_layers.jpg). Pozostały kontrola kadru i wydzielenie roślin przy brzegu. |
| Kaszuby | 1/12 | REF DONE. BASE REWORK. [3 grafiki PNG](../assets/wallpapers/candidates/region-kaszuby-v1/base_manifest.json) i [podgląd warstw](../assets/wallpapers/candidates/region-kaszuby-v1/preview_layers.jpg). |
| Jura Krakowsko-Częstochowska | 1/12 | REF DONE. BASE REWORK. [3 grafiki PNG](../assets/wallpapers/candidates/region-jura-v1/base_manifest.json) i [podgląd warstw](../assets/wallpapers/candidates/region-jura-v1/preview_layers.jpg). |
| Puszcza Białowieska | 0/12 | REF TODO; BASE TODO |
| Roztocze | 0/12 | REF TODO; BASE TODO |
| Pojezierze Pomorskie | 0/12 | REF TODO; BASE TODO |
| Żuławy | 0/12 | REF TODO; BASE TODO |
| Dolina Wisły | 0/12 | REF TODO; BASE TODO |
| Mazowsze | 0/12 | REF TODO; BASE TODO |

Materiały wspólne: **20/22 DONE**; shared:PREVIEW BLOCKED po błędzie runnera przed pierwszym krokiem (20 źródeł obecnych, nie wszystkie ponownie odczytane), shared:QA TODO. Zachowano 10 częściowych podglądów; nie kopiowano zdjęć osób trzecich ani nie ogłaszano gotowych PNG.

### 2026-11-23 — REF Kraków i Gdańsk (przegląd rzeczywistych zdjęć)

[krakow-sukiennice](../assets/wallpapers/scenes/krakow-sukiennice/reference.json) — zachodnia elewacja Sukiennic, panorama rzeczywistego Rynku z odseparowaniem odległych wież; [gdansk-zuraw](../assets/wallpapers/scenes/gdansk-zuraw/reference.json) — widok Żurawia od Motławy, dwie ceglane wieże oraz drewniany mechanizm, rzeka wydzielona. Po dwa JSON z planem kamery i prawami źródeł, 4/4 odczytane ponownie z `17732592` i potwierdzone SHA-256. To tylko REF; docelowe BASE i 16:9 bez zatwierdzenia. W tym przebiegu **nie powstały nowe PNG ani kompozyty**, ponieważ pełne binaria masterów nie są dostępne, a runner shared QA nadal kończy się przed pierwszym krokiem. Liczniki: 26 DONE, 11 REVIEW, 2 REWORK, 1 BLOCKED, 570 TODO.


### 2026-11-23T06:23Z — REF Wrocław/Poznań oraz rzeczywisty kandydat Mazur

Zweryfikowano fotografie i licencje Ratusza Starego we Wrocławiu oraz renesansowego Ratusza w Poznaniu. Zatwierdzono jedynie dwa etapy REF; [Wrocław](../assets/wallpapers/scenes/wroclaw-ratusz/reference.json) i [Poznań](../assets/wallpapers/scenes/poznan-ratusz/reference.json) mają 4 pliki JSON pobrane po publikacji i zweryfikowane SHA-256. Osobne wywołanie image_gen dało oryginalny kadr Śniardw 1672×941 RGBA z przezroczystą górą. Kontrola ujawniła brak rozdziału wody i roślinności oraz niewłaściwą alfę prawie całej warstwy (26 w pełni nieprzezroczystych pikseli). Binaria nie zostały wysłane do GitHub — etap Mazury BASE BLOCKED i bez DONE. Nie ma nowych produkcyjnych PNG w repo. Zobacz [QA źródła](wallpapers/audit/2026-11-23/region-mazury-base-v1.json). Następny krok: pełny binarny transport i naprawa alfy/wydzielenia albo inny niezależny REF, bez kolejnej bezcelowej generacji.

### 2026-11-23T09:03:41.687Z — trzy nowe zweryfikowane kadry REF

[Dar Pomorza](../assets/wallpapers/scenes/gdynia-dar-pomorza/reference.json), [Wały Chrobrego](../assets/wallpapers/scenes/szczecin-waly-chrobrego/reference.json) i [spichrze Bydgoszczy](../assets/wallpapers/scenes/bydgoszcz-spichrze/reference.json): po dwa JSON z rzeczywistej fotografii, inwentaryzacji i planu kamery. **3 REF DONE, 6/6 pełnych odczytów i SHA-256 PASS** (commit [75002bfa](https://github.com/husk007/AA-launcher-/commit/75002bfaca85e740ebed0bd3b347bbfb94ec0c8b)). Zdjęcia nie są kopiowane; kadr mastera niezamrożony. **0 nowych PNG, 0 nowych wywołań imagegen**. Podtrzymano ograniczenia Hiellego/shared/Mazur; bez awansu BASE.


### 2026-11-23T10:09:00Z — trzy kolejne REF z inwentaryzacją konkretnego kadru

Nowe etapy `torun-ratusz:REF`, `lublin-brama-krakowska:REF`, `rzeszow-ratusz:REF` otrzymały 6 plików JSON ([Toruń](../assets/wallpapers/scenes/torun-ratusz/reference.json), [Lublin](../assets/wallpapers/scenes/lublin-brama-krakowska/reference.json), [Rzeszów](../assets/wallpapers/scenes/rzeszow-ratusz/reference.json)); ich pełny odczyt z commitu 5dc88a9232068f06e1e64eb59d747bbe756f1b57, SHA-256 i długości UTF-8 są udokumentowane w [raporcie](wallpapers/audit/2026-11-23/ref-batch-torun-lublin-rzeszow.json). Źródłowych zdjęć nie skopiowano, a generatora ilustracji nie użyto. Kamera mastera nie jest zamrożona: **to 3 REF DONE, nie 3 gotowe tapety**. Hiellego, shared PREVIEW i Mazury bez zmiany akceptacji; BASE 0/49, QA scen 0/49. Stan kolejki: **36 DONE / 11 REVIEW / 2 REWORK / 2 BLOCKED / 559 TODO**.

### 2026-11-23T14:05Z — trzy REF, Bielsko-Biała / Gliwice / Zabrze

W P0 wybrano trzy niezależne zadania z gotowymi zależnościami, bez ponownego uruchamiania odrzuconych korzeni Hiellego czy runnera shared. `bielsko-biala-ratusz:REF`, `gliwice-radiostacja:REF`, `zabrze-wieza-cisnien:REF` ukończone po kontroli fotografii/licencji, zapisaniu inwentaryzacji obiektów i publikacji 6 JSON (reference + camera). Po readback 6/6 odtworzono dokładne bajty UTF-8 i policzono SHA-256 w Python hashlib (Git blob SHA-1 rekonstrukcji zgodne). [Szczegółowy raport](wallpapers/audit/2026-11-23/ref-batch-bielsko-gliwice-zabrze.json). Nie kopiowano zdjęć, kadry i master BASE nie są zatwierdzone, grafiki PNG nie powstały. Statusy: **45 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 550 TODO**, 610 łącznie; BASE **0/49**, pełne QA **0/49**, generacje AI **0/0**. Powtarzalne blokady Hiellego, shared PREVIEW i Mazur niezmienione; dzierżawa zwolniona.

<!-- PROGRESS:END -->

### 2026-11-23T00:01 — P0: cztery materiały atmosferyczne, dwa nowe kompozyty QA

Sprawdzono autentyczne piksele plików `shared/cloud_overcast.png`, `fog_far.png`, `rain_fine.png`, `snow_particles.png`. Dodano dwa diagnostyczne obrazy PNG: `assets/wallpapers/shared/previews/qa_weather_dark_light_4.png` (test alfa na ciemnym/jasnym tle) i `qa_weather_repeat_4.png` (test szwów powtórzenia), oraz raport `qa_weather_4_report.json`. Obejrzenie rzeczywistych złożeń potwierdza widoczne powtarzanie chmury i małą intensywność mgły/opadów w miniaturach. To tylko **częściowy REVIEW shared:PREVIEW**, a nie produkt ani zatwierdzenie animacji; `contact_sheet.png` i `tile_edges.png` dla pełnych 20 materiałów nadal nie istnieją. Bilans bez zmiany: **22 DONE / 12 REVIEW / 2 REWORK / 0 BLOCKED / 574 TODO; QA scen 0/49.**

### 23 listopada 2026 — shared:PREVIEW, kontrole czterech dalszych warstw

Zapisano [2 rzeczywiste podglady redukowane](../assets/wallpapers/shared/previews/qa_weather_b_report.json) dla cloud_cirrus, fog_near, rain_heavy, hail_particles; wszystkie piksele pochodza z istniejacych plikow PNG, a zdalne SHA-256 zostaly ponownie potwierdzone. Oba obejrzano na ciemnym/jasnym tle i po powtorzeniu 2x2. Dotychczasowe osiem materialow jest objete w nowym arkuszu 10/20, ktory dodatkowo obejmuje liscie i rozbryzgi. Nadal brak pelnego natywnego contact_sheet i tile_edges, ocen w scenie oraz renderera; shared:PREVIEW pozostaje REVIEW. 22 DONE / 12 REVIEW / 2 REWORK / 0 BLOCKED / 574 TODO, koncowe QA scen 0/49.

### 23 listopada 2026 — shared:PREVIEW: 10 prawdziwych źródeł w jednym arkuszu

Zdekodowano piksele 10 źródłowych PNG shared 1280×720 (PLTE+tRNS) i zweryfikowano SHA-256 względem BACKLOG. Zapisano [arkusz ciemne/jasne/ceglane/alfa](../assets/wallpapers/shared/previews/qa_shared_available_10_contact.png) i [próbę powtarzania 2×2](../assets/wallpapers/shared/previews/qa_shared_available_10_repeat.png) o wymiarach 960×216 oraz [raport](../assets/wallpapers/shared/previews/qa_shared_available_10_report.json). Dwa nowe, wcześniej nieoceniane źródła: leaf_particles i splash_particles. Oba wyjściowe PNG obejrzano, po publikacji pobrano i ponownie potwierdzono SHA-256. To redukowane podglądy QA, nie kompletny kontrakt 20 źródeł i nie materiał produkcyjny. 9 dużych PNG nadal nie można pobrać binarnie przez złącze; cloud_cumulus wymaga pełnej dekompresji. Stan bez zmiany: **22 DONE / 12 REVIEW / 2 REWORK / 0 BLOCKED / 574 TODO**, BASE zaakceptowane 0/49, QA scen 0/49.


## 2026-11-23 — próba pełnego QA 20 shared na runnerze

Do repo dodano `scripts/wallpapers/build_shared_native_qa.py` i `.github/workflows/shared-native-preview.yml` (commit `f441e53`). Skrypt ma w pełnym checkoutcie odczytywać 20 materiałów i porównywać SHA-256 z BACKLOG, generować `contact_sheet.png`, `tile_edges.png` oraz natywny złożony fixture Hiellego. Jest to implementacja QA, a nie gotowy wynik. Automatyczny run [45104101736](https://github.com/husk007/AA-launcher-/actions/runs/45104101736) zakończył się awarią przed pierwszym zarejestrowanym krokiem (0 steps); wyjściowe PNG **nie powstały**. Dostępne 20 wpisów plików ma zgodne nazwy i rozmiary, ale nie wykonano ponownego pełnego dekodowania 20 źródeł. `shared:PREVIEW` w BLOCKED do odzyskania runnera albo pełnego lokalnego checkoutu; bez DONE, bez usuwania wcześniejszych partial REVIEW. [Dowód](wallpapers/audit/2026-11-23/shared-native-runner-block.json). Nie należy tworzyć kolejnej redukowanej kontaktówki dla tych samych dziesięciu materiałów.

### 2026-11-23T04:03Z — REF Mazury + Warszawa, bez fałszywego przyrostu obrazów

Dwa etapy źródeł zdjęciowych przeszły kontrolę wybranego rzeczywistego kadru i mają po dwa zweryfikowane pliki JSON. [Mazury](../assets/wallpapers/scenes/region-mazury/reference.json) — jedno zdjęcie jeziora Śniardwy z okolic Folwarku Łuknajno, odróżnione od jeziora Łuknajno. [Warszawa](../assets/wallpapers/scenes/warszawa-pkin/reference.json) — frontalny PKiN z parku. Materiały graficzne 16:9 nadal są do przygotowania; źródła nie są rozpowszechniane w repo. Wykonano **0 nowych PNG**, **0 wywołań generatora**, 4 JSON potwierdzone z GitHuba; nie zmieniano danych Hiellego i shared. REF DONE nie stanowi BASE DONE. Aktualny bilans: 24 DONE / 11 REVIEW / 2 REWORK / 1 BLOCKED / 572 TODO.

### 2026-11-23T08:07:51.492Z — REF Łódź, Katowice i QA alfy Mazur

Zweryfikowano rzeczywiste zdjęcia i licencje Commons; 4/4 plików JSON w repo przeszły odczyt z przypiętego commitu i SHA-256. REF 2× DONE, BASE 0/49, pełne QA 0/49. Lokalnie wykonano [normalizację alfa](wallpapers/audit/2026-11-23/region-mazury-alpha-recovery.json) istniejącej grafiki Mazur, bez zmiany RGB; woda i trzciny pozostają niesepаrowane, źródło nie zostało wgrane do repo. Nowych PNG w GitHub 0; runner shared:PREVIEW nadal nie uruchamia kroków. Dzierżawa odzyskana i zwolniona.

Kontrola 2026-11-23T11:08:18.638Z: w P0/M0 przygotowano **weryfikowalny kontrakt fixture** `assets/wallpapers/fixtures/zyrardow-hiellego/render_manifest.json` oraz skrypt złożenia 3 istniejących warstw BASE z `sky_day` (SHA-256 bajtów i wspólna geometria). Testy syntetyczne 5/5 PASS; prawdziwy kompozyt, odbiór wizualny i APK NIE zostały uruchomione w pełnym checkout. Nie oznacza to zaakceptowanego BASE ani gotowego odtwarzacza w aplikacji. Liczniki 36/610 DONE, BASE 0/49, QA 0/49.

Kontrola 2026-11-23T12:07:57.545Z: REF Białystok / Olsztyn / Opole DONE; 39/610 DONE, 0/49 zaakceptowanych BASE, 0/49 pełnego QA. Sześć nowych JSON, zero nowych PNG. Pozostałe przeszkody P0: Hiellego, shared PREVIEW, Mazury. Szczegóły: RUNS.md i audit/2026-11-23/ref-batch-bialystok-olsztyn-opole.json.


**Kontrola 2026-11-24T07:10:00Z:** P0: Katowice, Gdynia, Szczecin BASE REVIEW -> REWORK. 9 source PNG archive SHA-256 and recorded Git blob match, 9/9 file checks PASS; 6 native contrast composites + 3 ownership maps locally, not runtime. 69 DONE, 3 REVIEW, 15 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. No new production PNG/generations/DONE. No full remote binary readback. [Raport](wallpapers/audit/2026-11-24/p0-remaining-urban-review.md).
