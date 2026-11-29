# DriveDeck / AA Launcher — specyfikacja produktu i architektury

**Aktualizacja 29.11.2026:** [Termux handoff](wallpapers/TERMUX-HANDOFF.md) i autonomiczny odbiór zastępują oczekiwanie na decyzję o każdym obrazie. W aktualnym main istnieje 18 ID scen / 21 WebP foreground, 4 nieba, 2 tekstury Księżyca; spłaszczony runtime schema 1 to eksperyment, nie pełny renderer produkcyjny. APK i rzeczywista projekcja mają osobne testy. Globalny Python/Pillow/gh, bez lokalnego Git na telefonie. Nie zmieniono kodu aplikacji. Patrz [ROADMAP](../ROADMAP.md).

Wersja 1.0, 28.11.2026. Stan techniczny sprawdzono względem [a29449cca27a](https://github.com/husk007/AA-launcher-/commit/a29449cca27a6085b4010b22d0b836848092b3fb) oraz przypiętej wersji Open Car Project. Dokument jest wymaganiem i mapą realizacji, nie deklaracją działających funkcji. Plan kodu: [ROADMAP](../ROADMAP.md). Produkcja grafik: [PRODUCTION-PLAN](wallpapers/PRODUCTION-PLAN.md). Kontrakt materiałów: [LAYERED-WALLPAPERS](LAYERED-WALLPAPERS.md). Aktualny stan zawsze w BACKLOG i wynikach testów. Szczegółowe kontrakty danych, integracje i 22 przypadki testowe: [IMPLEMENTATION-CONTRACT](IMPLEMENTATION-CONTRACT.md). Pełny wykaz scen i materiałów wspólnych: [CATALOG](wallpapers/CATALOG.md).

## 1. Po co powstaje DriveDeck

DriveDeck to własny, minimalistyczny pulpit samochodowy na Androida. Ma połączyć podstawowe funkcje używane w aucie z estetycznym, spokojnym tłem inspirowanym faktyczną lokalizacją. Nie jest firmware Toyoty, zamiennikiem systemu Android Auto ani sposobem na obchodzenie zabezpieczeń hosta. Najpierw aplikacja działająca samodzielnie na telefonie, następnie tylko potwierdzona, dozwolona projekcja. Docelowy zestaw testowy: Xiaomi 13T Pro (Android 16), Toyota Corolla E210 2019, ekran 8 cali; dokładny przydzielony viewport nieznany. Od 28.11.2026 DriveDeck jest natywną aplikacją Android Auto (Car App Library), więc AA Anything nie jest potrzebne. Shizuku jest opcjonalne: bez niego działają telefon i pulpit w aucie, z nim aplikacje z telefonu na ekranie auta i konfiguracja uprawnień. Nie przejmujemy obcego kodu zamkniętego, uprawnień ani nazwy pakietu w celu podszycia się pod inną aplikację.

Cele: czytelność w dzień i noc, duże cele dotykowe, mało czynności kierowcy, brak reklam, możliwość korzystania bez sieci, jeden spójny styl 49 rozpoznawalnych miejsc. Sukces to osobno: działający build i uruchomienie APK, rzeczywiste złożenie warstw, zaakceptowana scena i bezpieczna obsługa na testowym ekranie. Liczba generacji, zdjęć, commitów i maskowanych pikseli nie mierzy gotowości użytkowej.

## 2. Użytkownik i główne scenariusze

| Użytkownik / sytuacja | Oczekiwanie | Warunek odbioru |
| --- | --- | --- |
| Kierowca — przed wyjazdem | Widzi czas, pogodę ze statusem aktualności, skróty nawigacji i muzyki | Home wyświetla się bez konieczności logowania; brak sieci nie blokuje podstawowych funkcji |
| Kierowca — podczas jazdy | Zmienia muzykę, otwiera dozwoloną nawigację, wraca do Home | Duże przyciski, ograniczenie ruchu, brak edytora, klawiatury i rozpraszających animacji w trybie jazdy |
| Kierowca — zmiana miejsca | Tło dobiera miasto, a poza nim region | Histereza; brak skoków na granicach, bez GPS działa ręczny wybór |
| Użytkownik — postój/telefon | Personalizuje układ, tapetę, jasność, tryb ręczny i automatyczny | Ustawienia zachowane po restarcie, zmiana nie wymaga połączenia z autem |
| Osoba testująca | Ogląda warstwy, przełącza stany demonstracyjne, widzi źródło i wersję | Debug fixture odróżniony od produkcji i od danych aktualnych |
| Użytkownik — brak danych | Nadal korzysta z pulpitu i lokalnego krajobrazu | Jawny brak/nieaktualność pogody, bez zgadywania że jest słonecznie |

## 3. Ekrany i nawigacja

Home: regionalna tapeta zajmuje rzeczywisty obszar widoku pod interfejsem. Lewy pionowy pasek inspirowany ergonomią AnyAuto: Home, Aplikacje, Nawigacja, Media, Telefon, Pogoda, Ustawienia. Rozwinięcie podmenu zwęża treść na szerokim ekranie; na małym jest nakładką zamykaną jednym działaniem. Nie kopiujemy zasobów graficznych ani kodu AnyAuto. Pasek górny: czas, miejsce, temperatura/symbol pogody i znacznik aktualności, łączność; opcjonalnie bateria. Centrum: kafel nawigacji lub bezpieczny skrót, pogoda, ulubione, opcjonalny kalendarz. Dół: aktywna sesja media (tytuł/wykonawca, play/pauza, poprzedni/następny), bez wideo podczas jazdy.

Podmenu:
- Aplikacje: przypięte, ostatnie, dostępne przez system; wyszukiwanie i reorganizacja tylko na postoju/telefonie. Host samochodowy może ograniczyć uruchamianie; pokaż dostępne opcje, nie wymuszaj ich.
- Nawigacja: otwarcie Google Maps / Waze albo innego obsługiwanego programu przez dozwolony mechanizm. Następny manewr tylko z legalnie dostępnego interfejsu i z zachowaniem uprawnień; nie obiecujemy osadzenia widoku mapy, przechwytywania ekranów ani pełnych tras.
- Media: wybór legalnie dostępnych aplikacji (np. Spotify lub lokalny odtwarzacz jako opcjonalne testy, nie wbudowany katalog); sesja Android MediaSession, respektowanie DRM, brak własnego strumieniowania.
- Telefon: systemowy dialer/połączenia poprzez obsługiwane akcje; nie czytamy prywatnej komunikacji w celu tapety.
- Pogoda: bieżący stan, prognoza godzinowa i ostrzeżenia tylko gdy dostawca je rzeczywiście udostępnia; godzina pobrania, osobne stany brak i przeterminowanie.
- Ustawienia: motyw system/jasny/ciemny, wybór sceny auto/ręczny, sceny dostępne lokalnie, redukcja ruchu, rozmiar i układ kafelków, jednostki, prywatność, cache, diagnostyka. Edycja siatki i zarządzanie paczkami na telefonie/postoju.

Docelowy projekt ekranu (schemat, nie screenshot):

```text
+---------------------------------------------------------------+
| Home   | 12:45     Żyrardów     8°C   aktualizacja 12:40        |
| Apps   |                                                       |
| Navi   |    nawigacja / skrót     pogoda / ulubione             |
| Media  |           adaptacyjna tapeta w tle                    |
| Phone  |                                                       |
| Weather|        tytuł utworu      <    play/pause    >           |
| Settings                                                       |
+---------------------------------------------------------------+
```

Wymagania: minimum 48 dp dla typowych celów dotykowych, kontrast i czytelne etykiety, obsługa Wstecz, zachowanie stanu panelu, brak rozciągania obrazów. Pokrętło tylko jeżeli host dostarczy zdarzenia. Nie zakładamy dostępności pełnego ekranu ani nakładki nad systemowymi ostrzeżeniami. Bezpieczeństwo ma pierwszeństwo przed estetyką.

## 4. Podstawa kodu i aplikacje zewnętrzne

| Aplikacja / komponent | Rola | Stan i ograniczenie |
| --- | --- | --- |
| [Open Car Project](https://github.com/maldos23/open-car-project/tree/8551c3406f597ed87b4b93517a564bfa59bb7aad) | Otwarta baza launchera, Kotlin, Jetpack Compose Material 3, układ, widżety, media, ustawienia | Pin 8551c3406f597ed87b4b93517a564bfa59bb7aad; Apache-2.0. Upstream nie jest jeszcze vendoryzowany; overlay nakładany podczas builda. Zachowujemy LICENSE/NOTICE i oznaczamy modyfikacje. Funkcje upstream to nie dowód sprawności naszego APK. |
| AnyAuto | Inspiracja lewym panelem, ekranem informacyjnym i przepływem obsługi | Nie zależność wykonawcza; nie kopiujemy niezweryfikowanego kodu lub zasobów. |
| AA Anything | Dawna eksperymentalna ścieżka projekcji | Niepotrzebna od 28.11.2026: DriveDeck sam deklaruje się jako aplikacja Android Auto. |
| Car App Library (androidx.car.app 1.7.0) | Aplikacja Android Auto DriveDeck | `CarAppService`, kategoria NAVIGATION (własna powierzchnia rysowania), `automotive_app_desc`. Spoza Sklepu Play widoczna po włączeniu „Nieznanych źródeł” w ustawieniach dewelopera Android Auto. Niesprawdzona w aucie. |
| Android Auto | Potencjalny host interfejsu samochodowego | Ograniczenia kategorii aplikacji, projekcji, dotyku i bezpieczeństwa; native Android launcher nie staje się automatycznie aplikacją Android Auto. Wymaga odrębnej weryfikacji aktualnych oficjalnych zasad i dozwolonych API. |
| Google Maps / Waze | Nawigacja | Skróty/obsługiwane intenty lub legalny dostęp do wskazówek; nie wymagamy jednocześnie obu. |
| Android MediaSession, NotificationListenerService, AppWidgetHost, DataStore | Systemowe usługi | Użycie zgodne z uprawnieniami i ograniczeniami. Notification access tylko świadomie włączone przez użytkownika; AppWidgetHost i uprawnienia uprzywilejowane mogą nie działać w zwykłej aplikacji/hostingu. |
| Open-Meteo | Proponowany dostawca pogody i kodów WMO | Upstream korzysta z Open-Meteo. Nowy regionalny renderer obecnie otrzymuje null WMO. Przed podłączeniem sprawdzić warunki użycia, atrybucję, limity i format; nie uruchamiać płatnego API bez odrębnej zgody. |
| LocationManager / źródło lokalizacji Androida | Przybliżone miejsce, wybór sceny offline | Ręczny wybór pozostaje dostępny. Nie utrwalamy historii tras ani dokładnych współrzędnych w logach. |
| Shizuku 13.1.5 | Aplikacje z telefonu na ekranie auta, konfiguracja | UserService z prawami shell: zaufany wirtualny ekran na powierzchni Android Auto, `am start --display`, `input -d`, `pm grant`; opcjonalnie reinstalacja ze Sklepem Play jako źródłem. Ukryte API: ryzyko zmian w Androidzie 16 / HyperOS; niesprawdzone na urządzeniu. |
| ADB, Android Studio / emulator | Opcjonalna diagnostyka urządzenia | Brak roota nie jest przeszkodą dla zwykłego testu telefonu. |
| Termux, Python, Pillow, Git, GitHub CLI | Warsztat przetwarzania pełnych plików i publikacji | Nie są zależnością aplikacji runtime. Termux wymaga autoryzowanego dostępu do repo. |
| ChatGPT ImageGen | Oryginalna sztuka, korekty masterów | Narzędzie produkcyjne, nie część APK ani API używane podczas jazdy. Wynik wymaga pełnych bajtów, pochodzenia i oceny. Nie zastępuje technicznego eksportu. |

### Aktualna implementacja (stan wejściowy)

Repo ma overlay i skrypt scripts/apply_overlay.py, który nakłada pliki i zmienia miejsca integracji w przypiętym upstream; dodaje tryb REGIONAL i kategorię LAUNCHER dla uruchomienia aplikacji. RegionResolver.kt mapuje przybliżone lokalizacje na sceny offline, nie jest pełnym katalogiem 49 obrazów. WallpaperEnvironment.kt ma cztery sezony, przybliżony wiek/fazę Księżyca i mapowanie WMO. RegionalWallpaper.kt rysuje wektorowe miasto, wodę, pola, góry oraz palety i Księżyc przez Compose Canvas; odczytuje ostatnią znaną lokalizację, stabilizuje zmianę miejsca; pogoda przekazywana jest jako null. ViewportRules.kt oraz testy logiki są w overlay. Brak potwierdzonego odtwarzacza manifestu/PNG, działającego buildu APK, rzeczywistych animacji, pełnej astronomii i integracji samochodowej. Nie mylimy powyższych założeń z dowodem działania.

Aktualizacja 28.11.2026: lokalny build pinned upstream + overlay przechodzi (`testDebugUnitTest` 144/0, `assembleDebug`). Regionalny renderer dostaje pogodę dokowaną z Open-Meteo ze statusem aktualności (UNKNOWN zamiast fałszywego CLEAR), porę dnia ze wschodu/zachodu, ręczny wybór sceny, tryb demo oznaczony DEMO i diagnostykę; preferencje w osobnym DataStore `drivedeck_settings`. Nadal wektorowo, bez loadera PNG. Instrukcja testów: [docs/app/TESTING.md](app/TESTING.md).

Aktualizacja 28.11.2026 (decyzja właściciela): DriveDeck jest aplikacją Android Auto (Car App Library, `CarAppService` w kategorii NAVIGATION, `automotive_app_desc`), bez zależności od AA Anything. Na ekranie auta pokazuje pulpit z tapetą oraz, przez Shizuku (wirtualny ekran z prawami shell), aplikacje wybrane w telefonie. Do runtime włączono 18 scen z kandydatów REVIEW/REWORK (`scripts/build_runtime_wallpapers.py`: spłaszczenie warstw BASE, usunięcie resztek klucza chroma, WebP z SHA-256 w `index.json`). Statusy tych rekordów w BACKLOG nie zmieniają się.

Uzupełnienie 28.11.2026: Słońce i Księżyc z efemerydy offline (`Astronomy.kt`: pozycja, faza, oświetlenie, kierunek jasnego brzegu; testy na zaćmieniach 2000/2017 i fazach 2024), pora dnia z wysokości Słońca, tarcze umieszczane w wolnym fragmencie nieba nad linią horyzontu sceny (kierunek wschód–zachód zachowany; w ciasnych kadrach, np. Tatry, przesunięcie do najbliższego wolnego nieba). Pełny interfejs po polsku (`values-pl`, wybór „Polski”). Stały podpis deweloperski APK (`overlay/signing/drivedeck-dev.jks`).

## 5. Materiały graficzne i zakres

Zamrożone assets-v1: 34 miasta w 35 scenach (Żyrardów ma Hiellego i kościół, oddzielne kadry) + 14 regionów = 49 scen. Lista wyłącznie w [BACKLOG](wallpapers/BACKLOG.json) i [WALLPAPER-ROADMAP](WALLPAPER-ROADMAP.md). 12 etapów x 49 + 22 shared = 610 rekordów odbioru, nie obrazów. Bez dopisywania P2. Wszystkie REF 49/49 są zapisane, ale przed nową grafiką trzeba rzeczywiście obejrzeć wybraną fotografię i inwentarz. Zdjęcia użytkownika Żyrardowa i źródła miejskie, regionalne, galerie oraz otwarte zasoby opisane w [REFERENCES](wallpapers/REFERENCES.md) służą kontroli kadru; nie rozpowszechniamy zdjęć bez praw. Grafika AI to interpretacja, nie fotografia; nazwy źródeł/licencje i pochodzenie pozostają w metadanych. Wygenerowane obrazy nie muszą odpowiadać rzeczywistej aktualnej pogodzie.

| Etap | Co powstaje i jak działa |
| --- | --- |
| REF | reference.json + camera.json: źródła, prawa, kadr, punkty kontrolne, faktyczna obecność obiektów (present/absent/unverified). |
| BASE | Stałe terrain_far, terrain_near, architecture, neutralna oddzielna woda gdy wymagana oraz base_manifest. Oryginalny master, bez sezonów, świecących okien, pogody, słońca i Księżyca. |
| DEPTH | occlusion_back/main/front i depth.json. Semantyczna głębia względem innych warstw; maski nie są automatycznie tożsame z materiałami architektury/terenu. |
| TRUNKS | trunks_back/front i vegetation_anchors.json. Korzeń w udokumentowanej lokalizacji nasadzenia, przesłona rantu, gałęzie i kotwice koron. |
| SPRING/SUMMER/AUTUMN/WINTER | crowns_*_back/front i ground_* oraz season_*.json. Sezon zmienia liście, kwiaty, roślinność gruntu, nie kadr ani budynki; iglaste pozostają zgodnie z referencją, zimowe liściaste bez liści. |
| LIGHT | windows_mask, lamps_mask, light_on_surfaces, light_glow, lighting.json. Włącza/wyłącza światło i poświatę zgodnie z porą, pozostawia fizyczne lampy i okna w bazie. |
| SURFACE | wetness_mask, snow_cover_back/front, water_mask, surfaces.json; oddzielna mokrość, śnieg zalegający i widoczna powierzchnia wody. Nie dodaje padającego deszczu/śniegu. |
| PREVIEW | Faktyczne złożenia wymaganych scenariuszy (wiosna/lato dzień, jesień noc i mokra, zima śnieg, mgła, alfy/arkusze/tile edges) z dokładną listą użytych hashów. Nie nowy wygenerowany obraz. |
| QA | scene_manifest, qa_report, scene.zip; pełne zgodne bajty, ocena kadru, techniki, alfy, styku, przesłaniania, integracji tam gdzie wymagana; brak kandydatów w runtime. |

Shared: cztery nieba (świt, dzień, zmierzch, noc), gwiazdy, neutralna tarcza i halo Księżyca, tarcza i halo Słońca, cumulus/cirrus/overcast, mgła daleka/bliska, deszcz drobny/ulewa, śnieg, grad, rozpryski, liście, PREVIEW i QA. Każdy materiał ma PNG i metadane; typ obiektu, atlasu, tekstury powtarzalnej lub tła, skalę i zasady zapętlenia. Dokładne nazwy, wyjścia i warunki w [OUTPUT-CONTRACTS](wallpapers/OUTPUT-CONTRACTS.json) — dokument ich nie zmienia.

## 6. Silnik tapet — wymagany przepływ

Dane wejściowe: ręczny lub automatyczny wybór sceny, data/czas/strefa, przybliżona lokalizacja, pogoda z datą ważności, faza Księżyca i położenie ciał niebieskich po wdrożeniu zweryfikowanej astronomii, preferencje trybu ruchu. Moduł wyboru tworzy jawny, odtwarzalny stan sceny; te same dane i pakiet dają to samo statyczne złożenie. Tryb ręczny i demo mają własny znacznik. Nie wybieramy losowo całkowicie nowego kadru przy zmianie pory roku.

Proponowane moduły (nazwy logiczne, nie istniejące klasy): SceneCatalog wybiera ID i możliwości; EnvironmentResolver normalizuje czas/pogodę/sezon/astronomię; AssetRepository ładuje manifest i tylko dopuszczone PNG z dysku; RenderPlan rozstrzyga warstwy, kolejność i maski; WallpaperRenderer rysuje; ViewportRules oblicza jeden transform; UiState/Settings zapisują preferencje i status danych. Adapter samochodowy odseparowany od silnika; identyczny stan można zademonstrować na telefonie. Nie generujemy ilustracji na żądanie z chmury.

Przykładowy logiczny porządek kompozycji (ostateczna kolejność jawnie w manifeście danej sceny): niebo → widoczne gwiazdy i Słońce/Księżyc/halo → chmury → daleki teren/roślinność/efekty tła → architektura i lokalne maski przesłon → bliski grunt/woda/roślinność, pnie i właściwe korony → mokrość/śnieg zalegający na odpowiednich powierzchniach → oświetlenie i poświata związane z miejscem → bliska mgła/opad/rozprysk/liście → czytelny UI. Kolejność nie jest sztywną listą dla każdego miejsca: lokalna donica może zasłaniać korzeń; tylna mgła nie może przechodzić przez nieprzezroczystą fasadę; arkada ma prawdziwy prześwit. Woda nie jest częścią suchego gruntu; maska visible-only nie udaje pełnej tafli pod trzcinami. Obiekty wspólne umieszczamy w poprawnym układzie świata i kadru, nie skalujemy ich jako samodzielnych tapet.

Kontrakt PNG: preferowane 2048x1152, natywny rozmiar może być inny (np. 1672x941); RGBA 8 bitów, sRGB, straight alpha. Wszystkie warstwy sceny ten sam kadr, współrzędne od lewego górnego rogu, wspólny transform, brak sztucznego powiększania i niezależnego kadrowania. Shared może mieć własne wymiary, skalę/komórki atlasu i kotwice. Manifest wersjonuje format, rozmiary, role, kolejność, blend, maski, kotwice, obszar chroniony motywu, typ/wersję pliku, SHA-256, rozmiar i listę runtime. Manifest produkcyjny nie zawiera ścieżek do candidates ani plików QA. Schemat i loader wymagają wdrożenia w M0, nie są gotowe.

Stany:
- Sezon meteorologiczny (obecny prototyp miesięczny): wiosna III–V, lato VI–VIII, jesień IX–XI, zima XII–II. Docelowo niezależna pokrywa śnieżna z danych/ręcznego wyboru, nie obowiązkowy śnieg każdej zimowej nocy.
- Pora dnia: świt/dzień/zmierzch/noc; docelowo na podstawie wschodu/zachodu dla daty i miejsca. Przejścia płynne tylko jeśli bezpieczne, manualny wybór zawsze dostępny.
- Księżyc: 8 nazw faz, neutralna tarcza shared; właściwa oświetlona część i orientacja, pozycja względem horyzontu z efemerydy. Niewidoczny pod horyzontem lub zasłonięty. Nie umieszczamy stale tej samej tarczy po tej samej stronie. Obecny wiek jest przybliżony; pozycja wymaga niezależnych testów.
- Pogoda: bezchmurnie, zachmurzenie (odpowiednie chmury), mgła, mżawka/deszcz/ulewa, śnieg, grad, burza; WMO→stan + intensywność, nie wszystkie kody muszą być wspierane od pierwszej wersji. Brak danych, odczyt stary, demo to różne stany. Nie animujemy burzy błyskami; brak informacji o pokrywie śnieżnej nie oznacza pewnego śniegu na gruncie.
- Ruch: ograniczenie FPS, pauza gdy tło niewidoczne; tryb redukcji ruchu domyślny w samochodzie. Statyczny wariant zawsze działa. Nie animować wyłącznie na podstawie ładnego statycznego PNG; test cyklu, krawędzi i rzeczywistego czasu klatek.
- Lokalizacja: najpierw ręczny override, potem miasto, region, uniwersalny fallback. Dwie kolejne zgodne obserwacje/histereza na granicy (dostosować po pomiarach). Zmiana regionu atomowo po wczytaniu całej nowej sceny; nie mieszać warstw z różnych lokalizacji.

Przykład demonstracyjny, nie aktualna prognoza: Żyrardów, Hiellego, jesień, noc, bezchmurnie, garbaty przybywający Księżyc. Ceglane budynki i jasny przeszklony łącznik nie zmieniają geometrii; korony żółto-pomarańczowe na prawidłowych pniach, lampy tylko istniejące, nocne niebo i rzeczywiście nad horyzontem Księżyc. Po przełączeniu na deszcz zmienia się atmosfera, maska mokrości i widoczne opady, nie ulica. Przy przejściu na zimę z pokrywą śniegu pojawia się osobny śnieg na właściwych powierzchniach.

## 7. Architektura danych i offline

Scene: ID, nazwa, region/geofence, kadr, wersja, dostępne stany, protected ROI, źródło i licencja, manifest. Asset: rola, ścieżka, hash, rozmiar, płótno, alpha, blending, maska i zależności. Environment: czas UTC + strefa, pozycja przybliżona gdy dozwolona, sezon, faza dnia, weather status/data/czas aktualizacji, stan Księżyca, motion mode. Settings: tryb automatyczny/ręczny, ulubione, jednostki, motyw, cache, reduced motion. Nie potrzeba konta użytkownika ani serwera profilu dla MVP. Preferencje w DataStore lub równoważnym trwałym lokalnym magazynie. Cache danych pogodowych z timestampem i ograniczonym okresem użycia; gdy brak sieci, ostatnie poprawne dane z etykietą wieku albo neutralny fallback UNKNOWN. Aktualizacja scen pobiera jedynie zatwierdzone wersje, weryfikuje manifest/hash i przełącza atomowo po pełnym sprawdzeniu; poprzednia wersja działa przy błędzie. Nie planujemy automatycznej publikacji nieodebranych kandydatów.

Rozmiar transferu nie jest pamięcią dekodowania. 2048x1152 RGBA to 9 437 184 B (9 MiB) jednej bitmapy bez narzutu; 1672x941 to 6 293 408 B (~6 MiB). Wczytywać tylko bieżące warstwy i niewielki cache LRU; pomiar peak RSS/heap, czasu dekodowania, wczytania i klatki na telefonie, bez arbitralnych obietnic FPS. Brak utrzymywania 49 scen w RAM. Renderować w rzeczywistym viewporcie, używać contain gdy cover ucina chroniony motyw; marginesy ocenić wizualnie. Macierz rozdzielczości i DPI w [TOYOTA-DISPLAY](TOYOTA-DISPLAY.md), nie deklaracja specyfikacji Corolli.

## 8. Jak budujemy i testujemy

Repo DriveDeck zawiera overlay, skrypty i grafiki. .github/workflows/build-drivedeck.yml pobiera pinned upstream, JDK 21, pakiety Android SDK 37.0/build-tools 37.0.0, nakłada overlay, uruchamia testDebugUnitTest i assembleDebug, publikuje drivedeck-debug-apk po sukcesie. Te wersje są wymaganiami zapisanymi w aktualnym workflow, nie twierdzeniem o dostępności każdego pakietu. Należy diagnozować rzeczywiste logi. Lokalny build w autoryzowanym Linux/Android Studio, emulator i ADB, następnie telefon. Osobny tor materiałów używa Pillow, audit_assets.py, optimize_png_idat.py, verify_base_layers.py, check_water_contract.py, runtime_preflight.py i narzędzi z [instrukcji wykonawczej](wallpapers/EXECUTION-ENVIRONMENT.md). Nie zastępujemy natywnego QA zrzutem ekranu przeglądarki.

| Test | Oczekiwany dowód |
| --- | --- |
| M0 CI/APK | Pinned commit, logi wykonanych kroków i testów, APK z hashem; uruchomienie na telefonie/emulatorze bez crasha. |
| M0 renderer | 3 warstwy BASE + niebo, jawny fixture, identyczny wspólny transform, porównanie referencyjnego kompozytu, odrzucony zły manifest/hash, fallback. |
| Pilot | Jedna kompletna scena, prawidłowe lokalne przesłony, światło, sezony, mokrość, śnieg, rzeczywiste PREVIEW i QA; oddzielny screenshot z działającej aplikacji. |
| Katalog | 49 zaakceptowanych REF+BASE w istniejącym zakresie; niepełne sceny oznaczone, bez ukrywania efektów. |
| Shared | 22 zadania, łącznie z 7 aktualnie wymagającymi poprawek, PREVIEW i QA; skala/kontrast, zapętlenie, efekty przed i za przesłoną; osobny test animacji. |
| Środowisko | Ręczny tryb i brak GPS/Internetu, poprawna aktualność, zmiana strefy i daty, granice miast, 8 faz Księżyca po implementacji. |
| UI / viewport | 800x480, 1024x600, 1280x720, 1920x720, wariant 320 dpi jako symulacje; brak uciętych ważnych elementów, wspólny transform, 48 dp, kontrast, menu i Wstecz. |
| Pamięć / odporność | Dekodowanie, cache, rotacja/zmiana viewportu, zabicie procesu, przerwany download, uszkodzony ZIP/PNG, niekompatybilny manifest, brak dostępu. |
| Samochód | Na postoju: rzeczywisty viewport w logcat DriveDeck/Viewport, działanie dotyku/panelu i powrotu do systemu, brak zasłoniętych alertów. Brak zgodności nie blokuje trybu telefonu. |

## 9. Etapy aplikacji i priorytety

M0 MUST: powtarzalny build APK, wersjonowany kontrakt, lokalny odtwarzacz PNG na fixture, test viewportu i pamięci. M1 MUST: pierwsza pełna scena i minimalny Home, ręczne stany, sterowanie tylko w dozwolonych granicach. M2 MUST dla zakresu materiałów: produkcja REF+BASE i kolejnych warstw wszystkich 49 scen niezależnie od awarii pojedynczego pilota; integracja katalogu w aplikacji po sprawdzeniu kontraktu, brakujące stany jawne. M3 SHOULD: źródło pogody, astronomia, automatyczny wybór miejsca, offline, redukcja ruchu. M4 SHOULD: pełny lewy panel, moduły mediów/nawigacji/telefonu, edytor układu, widżety. M5 eksperymentalne: legalna integracja z samochodem i stabilizacja, bez obietnicy że host zaakceptuje niestandardowy launcher. Opcjonalne: kompas, dodatkowy kalendarz, rozszerzenie miejsc po odrębnej decyzji (nie w assets-v1). Harmonogram grafik nie implementuje sam M3–M5.

## 10. Ryzyka i zasady odbioru

Krytyczne: brak natywnego transferu obrazów, awaria generatora, nieudany CI bez logów, geometria referencyjna i nieprawidłowa głębia, ograniczenia Android Auto, pamięć i rozpraszanie. Dla każdej blokady warunek wznowienia i odpowiedzialny tor, nie powtórka co godzinę. Dane osobowe ograniczone do koniecznego minimum, bez domyślnej telemetrii i sekretów w repo. Weryfikacja uprawnień i licencji każdej nowej zależności. Przed wydaniem sprawdzamy polityki platformy; projekt prywatny i debug APK nie oznaczają zgodności sklepowej.

Gotowy materiał: pełne wyjścia, uzasadnione wyłączenia, SHA-256 z oryginalnych bajtów i po zdalnym odczycie, techniczne i wizualne QA, spójność z referencją, prawidłowe warstwy. Gotowa scena: końcowe QA DONE. Gotowa aplikacja: osobne wykonane testy M0–M5 w zakresie zadeklarowanego wydania. Nie przyznajemy pełnego DONE na podstawie fixture ani testu syntetycznego. Zamknięcie assets-v1 dopiero po 49 QA + shared QA, wszystkich 610 DONE/N_A, pełnych paczkach i raporcie zamknięcia.
