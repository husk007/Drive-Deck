# DriveDeck — kontrakty wykonawcze, integracje i plan testów

**Aktualizacja 29.11.2026:** istniejący schema 1 WebP (SceneArtRepository, WallpaperEngine/Painter) nie jest docelowym render_manifest. Packer wymaga 1672×941; zachowujemy natywny master i udokumentowany wspólny transform, bez niezależnego rozciągania warstw. [TERMUX-HANDOFF](wallpapers/TERMUX-HANDOFF.md): import BASE przez gh REST bez lokalnego Git na telefonie. Koordynator autonomicznie przyjmuje/odrzuca i nadaje DONE po pełnym QA, bez akceptacji użytkownika. Receipt nie zastępuje kontroli wizualnej, kompozytu ani animacji.

Wersja 1.0, 28.11.2026. Uzupełnienie [PRODUCT-SPEC](PRODUCT-SPEC.md), stan odniesienia 8a1a67a0e1e42debce61812a1071e943dbac1ce0. To szczegółowy plan realizacji i odbioru, nie dokumentacja działających nowych API. Nazwy nowych modułów, struktury i proponowane progi należy potwierdzić w kodzie i pomiarach. Wszystkie prace APK są odrębne od 610 zadań materiałów.

## 1. Architektura i odpowiedzialności

Kod źródłowy pochodzi z przypiętego [Open Car Project](https://github.com/maldos23/open-car-project/tree/8551c3406f597ed87b4b93517a564bfa59bb7aad), licencja [Apache 2.0](https://github.com/maldos23/open-car-project/blob/8551c3406f597ed87b4b93517a564bfa59bb7aad/LICENSE). Upstream README potwierdza Kotlin, Compose Material 3, Clean Architecture, AppWidgetHost, MediaSession, NotificationListenerService, DataStore, nawigację powiadomieniową, Open-Meteo, drag-and-drop, dock i moduły. W DriveDeck źródło nakładane jest przez scripts/apply_overlay.py; nie kopiujemy niezweryfikowanych zależności. Upstream ma też funkcje wymagające uprawnień systemowych/CAN, kamery i hotspotu, które nie są automatycznie zakresem DriveDeck.

~~~text
Android: clock / location / media / notifications / widgets
      |                         |
      v                         v
  Data adapters            Dashboard state  <--- UserPreferences
      |                         |                      |
      v                         |                 DataStore
  Environment snapshot          |
      |                         |
  Scene selector <------ verified catalog + manifest + assets
      |                              |
  Render plan --------------------> asset cache
      |                              |
  Layer renderer (Canvas) <----------+
      |
  Compose dashboard + host viewport + safe areas
~~~

| Moduł docelowy | Wejście | Wyjście i obowiązki |
| --- | --- | --- |
| SceneCatalog | Indeks pakietów, stan instalacji | ID sceny, dostępne stany, lokalizacja, wersja, protected ROI; nie wybiera nieodebranej grafiki |
| RegionResolver | Dozwolona pozycja, dokładność, wiek, preferencje | Stabilne ID miasta/regionu lub fallback, bez historii trasy |
| EnvironmentResolver | UTC, strefa, dane pogody/astronomii, ustawienia | Deterministyczny stan renderowania oraz informacja o brakach/aktualności |
| AssetRepository | Manifest, pliki lokalne, indeks wersji | Zweryfikowane obrazy, hashe, bezpieczna ścieżka; cache tylko potrzebnych warstw |
| RenderPlan | Stan, capabilities sceny, manifest | Uporządkowane warstwy, maski, transform, parametry; zero mieszania scen |
| LayerRenderer | RenderPlan, Canvas/viewport | Statyczny kompozyt lub dozwolona animacja, zachowanie proporcji, poprawna alfa |
| DashboardState | Zegar, pogoda, media, nawigacja, uprawnienia | Jednoznaczny stan kafli, dostępność akcji, brak crasha przy odmowie |
| ProjectionAdapter | Rzeczywista powierzchnia hosta i dozwolone akcje | Opcjonalna projekcja; nie zakłada dowolnego dostępu do Android Auto |
| Settings | Zgody, motyw, jednostki, ręczny wybór, tryb ruchu | Ustawienia utrzymane po restarcie i możliwość resetu |

Aktualne klasy RegionResolver.kt, WallpaperEnvironment.kt, ViewportRules.kt oraz RegionalWallpaper.kt są bazą logiczną. Obecny renderer wektorowy nie jest implementacją powyższego loadera PNG, a regionalny WMO = null nie jest aktualną pogodą.

## 2. Integracje: co pobieramy, co robimy, czego nie robimy

| Integracja | Dane odczytywane | Działanie | Odporność i kryterium odbioru |
| --- | --- | --- | --- |
| Android clock / java.time | Instant, ZoneId, data lokalna | Zegar 12/24 h, pora dnia, miesiąc/sezon, DST | Test zmiany daty, strefy i DST; nie używać czasu pobrania pogody jako zegara |
| Android LocationManager | Ostatnia znana pozycja, timestamp, dokładność po zgodzie | Wybór miasta/regionu offline, docelowo stabilna geostrefa | Brak GPS, stary fix, nieprawidłowe współrzędne, granica miasta i ręczne ID; nie zbierać historii |
| Open-Meteo | Proponowane: temperatura, WMO, zachmurzenie, opad, wiatr i ewentualna pokrywa śniegu/widzialność jeśli dostępne | Kafelek i stan efektów | Dane świeże / cache / brak / demo, timeout i nieznany kod; atrybucja i warunki użycia sprawdzone przed wdrożeniem |
| Google Maps | Dane wskazówki z dostępnych powiadomień nawigacji | Manewr, dystans, dostępna nazwa ulicy, otwarcie Maps | Test aktywnej trasy, brak trasy i cofnięcie dostępu; brak osadzania pełnej mapy |
| Waze | Dane wskazówki z dostępnych powiadomień | Analogiczny adapter i otwarcie Waze | Rozróżnienie źródła; niewspierany format = brak wskazówki, bez zgadywania ETA |
| Spotify / YouTube Music / lokalne odtwarzacze | Aktywne sesje Android MediaSession, tytuł, wykonawca, okładka, playback state i capabilities | Play/pause, poprzedni/następny tylko gdy sesja udostępnia akcję; otwarcie odtwarzacza | To przykładowe aplikacje do testów, nie potwierdzone integracje. Dwie różne sesje, utrata sesji, cofnięte notification access; brak własnego strumieniowania i obchodzenia DRM |
| Google Calendar / inny kalendarz | Opcjonalny systemowy widżet lub świadomie przyznany dostęp | Najbliższe zdarzenie/skrót na postoju | Bez uprawnienia nie pokazujemy danych; bez domyślnego odczytu pełnego kalendarza; host może nie wspierać widgetu |
| Dialer / telefon | Dozwolona akcja uruchomienia systemowego dialera/połączenia | Skrót i obsługiwane akcje hosta | Nie czytamy kontaktów/treści SMS dla tapety; nie inicjujemy połączenia bez użytkownika |
| PackageManager | Widoczne launchable activities | Ulubione aplikacje i skróty | Aplikacja nieobecna/ukryta = niedostępna opcja; bez osadzania okien innych aplikacji |
| AnyAuto | Wzorzec ergonomii | Lewy panel, nie zależność wykonawcza | Projekt własnego UI; bez kopiowania kodu/zasobów |
| AA Anything | Dawna ścieżka testu projekcji | Niepotrzebne od 28.11.2026 | DriveDeck jest natywną aplikacją Android Auto |
| Android Auto (Car App Library 1.7.0) | Powierzchnia (SurfaceContainer: rozmiar, DPI), obszar stabilny, dotyk (onClick, pan) | Pulpit: tapeta, zegar, data, pogoda, miejsce; siatka aplikacji z telefonu | Kategoria NAVIGATION; `HostValidator`: debug — wszyscy hości, release — lista Google; log `DriveDeck/CarViewport`. Niesprawdzone w aucie |
| Shizuku 13.1.5 | Uprawnienie Shizuku, UserService (uid shell) | Wirtualny ekran na powierzchni auta, uruchamianie wybranej aplikacji, przekazywanie tapnięć i przesunięć, `pm grant`, opcjonalna reinstalacja z instalatorem Sklepu Play | Bez Shizuku jawny komunikat w aucie, pulpit działa; błąd ekranu/uruchomienia w CarToast i logu `DriveDeck/Mirror`. Ukryte API, niesprawdzone na urządzeniu |
| AA Suite | Wcześniej rozważany wzorzec/adapter powierzchni AA | Opcjonalna analiza dopuszczalnej integracji | Nieprzypięta wersja i licencja wymagają odrębnego sprawdzenia; obecnie nie jest zależnością |
| Android Auto / Toyota | Dozwolony viewport, DPI, stan interfejsu | Opcjonalny adapter do wyświetlania, menu i działania hosta | Potwierdzić dozwolony interfejs i aktualne zasady platformy; zwykły Android launcher nie gwarantuje projekcji |

Pogoda z Open-Meteo ma być pobierana poza warstwą renderującą, zgodnie z warunkami dostawcy. Nie hardcodujemy endpointu ani wersji SDK bez sprawdzenia dokumentacji. Częstotliwość odświeżania i TTL są parametrami do uzgodnienia po testach, nie istniejącą implementacją. Wysyłamy jedynie potrzebną przybliżoną lokalizację, bez historii ruchu. Przy braku sieci cache z jawnym wiekiem lub UNKNOWN; brak kodu WMO nie jest CLEAR. Nie pobieramy płatnych API bez odrębnej decyzji.

## 3. Proponowane kontrakty danych aplikacji

SceneDescriptor: id, displayName, kind, geofence, packageVersion, schemaVersion, protectedRoi, supportedStates, manifestPath, status. Geostrefy muszą mapować się na prawdziwe ID z [CATALOG](wallpapers/CATALOG.md), nie tylko nazwy miast. Ręczne ID ma pierwszeństwo, o ile zasób zweryfikowany; potem najbliższa wspierana geostrefa, następnie region i neutralny fallback.

WeatherSnapshot: provider, observedAt, fetchedAt, validUntil (jeżeli obliczane), status fresh/cached/stale/unavailable/manual_demo, locationGranularity, wmoCode, temperature, cloudCover, precipitation, wind, snowDepth/water state jeśli faktycznie znane. Null oznacza brak pomiaru, nie zero. Wskaźnik na UI pokazuje czas/stan. Ręczne demo nie nadpisuje cache live.

AstronomySnapshot: timestamp, strefa, przybliżona pozycja, solar altitude/azimuth, lunar phase/illumination/altitude/azimuth i orientacja oświetlenia; dopiero po implementacji i porównaniu z niezależnym źródłem. Bez działającej efemerydy użyj ręcznego wariantu demo lub przybliżenia jawnie oznaczonego. Niebo i neutralne tarcze są shared; silnik nie generuje nowej grafiki na żądanie.

DashboardState: zegar, aktywna scena, data status, media state, navigation state, layout, permissions, motion mode. Oddzielny stan braku trasy, braku sesji i cofnięcia uprawnienia; nie zachowywać poprzedniej prywatnej treści na ekranie po cofnięciu.

AssetPackage: packageId, contentVersion, schemaVersion, minAppVersion, allowlisted files, per-file bytes/SHA-256, native size, shared references, provenance, capabilities; przełączenie atomowe po weryfikacji. Zabezpieczyć ścieżki przed traversal/symlink, limity rozpakowania, nadmierne wymiary, błędne/niekompatybilne pliki. Nigdy nie wykonywać kodu z archiwum. W razie błędu użyć poprzedniej poprawnej paczki lub neutralnego fallbacku. Kandydaci, źródła, raporty i QA ZIP nie są runtime.

## 4. Kontrakt renderer M0 — konkretna kolejność implementacji

1. Loader odczytuje trzy istniejące warstwy BASE i jedno niebo z jawnie oznaczonego fixture; sprawdza format i hash. Tryb debug nie jest produkcyjny. Brak pliku/hash mismatch = czytelny błąd oraz statyczny fallback.
2. Jeden prostokąt źródłowy i jeden viewport. Wszystkie warstwy sceny mają wspólny transform. Przy cover chronić ROI (np. iglice/krzyże); contain jeśli nie da się zachować motywu. Nie deformować, nie kadrować każdej warstwy osobno.
3. Porządek renderowania z manifestu, jawne blend/alpha; PNG RGBA8 sRGB straight alpha; filtrowanie z poprawną premultiplikacją. Porównać statyczny zrzut z offline kompozytem w tych samych wymiarach i stanie.
4. Debug: ręczny dzień/noc, pojedynczy efekt, przełączniki warstw; log wersji, canvas, viewport, źródła, fallback. Nie pokazywać diagnostyki w trybie jazdy.
5. Lokalna głębia z depth.json: odpowiednie maski i prześwity, prawidłowy kontakt pni z gruntem. Dopiero po zaakceptowaniu korzeni i DEPTH kolejne korony i sezon.
6. Zintegrować zatwierdzony pilot lub inną gotową scenę; BASE katalog niezależny od pełnego pilota. Nie włączać kandydatów do zwykłego trybu.
7. Dopiero następnie rzeczywista pogoda, obliczenia astronomii, automatyczny dobór sceny i animacje. Ograniczony ruch w samochodzie; zawsze działający tryb statyczny.

Przybliżony koszt pełnej bitmapy 1672×941 RGBA8 = 6 293 408 B (~6 MiB). 2048×1152 RGBA8 = 9 437 184 B (9 MiB). Rozmiar skompresowanego PNG nie jest pamięcią po dekodowaniu. Cache LRU i aktywne tylko niezbędne warstwy; weryfikować peak heap/RSS i czas renderowania, brak pamięci nie może prowadzić do crasha. Próbne cele i FPS dopiero po pomiarze na telefonie, nie deklarujemy ich dziś jako osiągniętych.

## 5. Macierz odbioru i przypadki testowe

| Test ID | Przypadek | Oczekiwany wynik |
| --- | --- | --- |
| DD-M0-01 | Pinned build i Gradle | Zakończone kroki, testDebugUnitTest, assembleDebug, artefakt i SHA-256, logi; błąd ma diagnozę, brak logów nie jest sukcesem |
| DD-M0-02 | PNG loader: trzy BASE + sky | Faktyczne warstwy widoczne na urządzeniu, zrzut porównany do referencji, jawny fixture |
| DD-M0-03 | Wadliwy manifest, zła wersja, hash mismatch, brak PNG | Bezpieczny fallback i jawny błąd; nie ładować pakietu |
| DD-M0-04 | Pakiet z path traversal, nadmiernym rozmiarem lub nieoczekiwanym plikiem | Odrzucenie bez zapisu poza katalogiem |
| DD-VP-01 | 800×480 / 1024×600 / 1280×720 / 1920×720 | Wspólny transform, brak deformacji, ważny motyw zachowany, czytelne menu |
| DD-VP-02 | Zmiana DPI/większy tekst/orientacja | UI reaguje w dp i safe area, brak nakładania i ucięcia przycisków |
| DD-SC-01 | Auto w Żyrardowie / inne miasto / region / poza PL | Wspierane ID lub fallback; brak udawania zasięgu 49 scen w obecnym RegionResolver |
| DD-SC-02 | Granica geostrefy / stary fix / brak zgody | Histereza; ręczny wybór nadal działa; brak śledzenia |
| DD-SC-03 | Przełączenie paczki podczas renderu | Atomowo cała nowa scena, bez mieszania warstw |
| DD-WX-01 | Live / cache / stale / null / nieznany WMO | Stan czytelny, brak fałszywego CLEAR, bez crasha |
| DD-WX-02 | Drobny deszcz, ulewa, mgła, śnieg, grad | Rozróżnienie skali i intensywności po akceptacji; prawdziwe przesłanianie, opad != śnieg zalegający |
| DD-AST-01 | Świt, dzień, zmierzch, noc i zmiana strefy | Spójny czas, warstwa nieba i światło; porównanie do źródła |
| DD-AST-02 | Osiem faz Księżyca, pozycja pod/nad horyzontem | Widoczność, właściwa iluminacja i orientacja; brak fałszywej efemerydy |
| DD-LAYER-01 | Korzeń, rant, arkada, fasada, mokrość, woda/trzciny | Lokalna relacja przesłaniania, brak ghostów i szczelin; rzeczywiste kompozyty i alpha |
| DD-LAYER-02 | Cztery sezony tego samego kadru | Geometria stała; korony/rośliny i śnieg zgodnie z miejscem, brak przemalowanej architektury |
| DD-MEDIA-01 | Dwie aktywne sesje, zmiana utworu, brak akcji | Poprawny wybrany odtwarzacz i wspierane akcje, brak nieuprawnionych operacji |
| DD-NAVI-01 | Maps/Waze: trasa, brak trasy, cofnięta zgoda | Dostępna wskazówka albo jawny brak, bez podszywania się pod mapę |
| DD-PRIV-01 | Cofnięcie lokalizacji/notification access | Usunięcie danych z UI, brak sekretów i prywatnych treści w logach |
| DD-UI-01 | Home, lewy panel, Wstecz, ustawienia i reset | Duże cele dotykowe, stabilny layout, brak edytora podczas jazdy |
| DD-MOTION-01 | Reduce motion, niewidoczna aktywność, zmiana tła | Dekoracje statyczne/pauza, brak błysków i rozpraszania |
| DD-RES-01 | Mało pamięci, restart, brak sieci, uszkodzony cache | Odporność i fallback, bez pobierania niezatwierdzonych danych |
| DD-CAR-01 | Toyota Corolla na postoju po teście telefonu | Log rzeczywistych wymiarów i DPI, dostępność menu i powrotu do hosta, niezasłonięte alerty; jeśli projekcja nie działa, dokumentujemy ograniczenie |

Testy kodu i APK nie zmieniają liczników materiałów. Testy grafik nie potwierdzają działania Android Auto. Kryteria 610 rekordów pozostają w BACKLOG i OUTPUT-CONTRACTS. Potrzebne osobne dowody: test jednostkowy, odtworzony kompozyt, semantyczne QA, zdalny pełny readback, uruchomione APK i test hosta.

## 6. Wykonanie i decyzje do weryfikacji

Przywrócenie działającego natywnego środowiska (Termux/Linux lub udokumentowany runner) i dostępu do oryginalnego ImageGen to warunki produkcji, nie automatycznie naprawione przez dokumentację. [EXECUTION-ENVIRONMENT](wallpapers/EXECUTION-ENVIRONMENT.md) opisuje istniejący wrapper Termux i preflight. Nie ma połączenia z telefonem bez jego autoryzowanego uruchomienia.

Rozstrzygnięte 28.11.2026: algorytm astronomii (niskoprecyzyjna efemeryda Schlytera z głównymi perturbacjami Księżyca, `Astronomy.kt`, testy na niezależnych zdarzeniach), TTL pogody (aktualna ≤45 min, nieaktualna ≤6 h), podpis deweloperski APK. Do uzgodnienia przed implementacją: dokładny wygląd i kolejność kafli, budżety wydajności, polityka powiadomień i kalendarza, zachowanie menu w zależności od możliwości hosta, rzeczywiste możliwości AA Anything i ewentualnego AA Suite, wymagania podpisu/dystrybucji i wersje Androida. Nie dodajemy P2 lub płatnych usług, nie deklarujemy zgodności Play Store. Aktualna polityka: [PRODUCTION-PLAN](wallpapers/PRODUCTION-PLAN.md).
