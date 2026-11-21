# AA Launcher / DriveDeck — szczegółowa ROADMAP

## Aktualny priorytet — materiały graficzne (22 listopada 2026)

Na polecenie użytkownika najpierw powstaje pełna biblioteka **warstwowych tapet**, a mechanizmy aplikacji wrócą po niej. Aktualny plan wykonawczy to [WALLPAPER-ROADMAP.md](docs/WALLPAPER-ROADMAP.md), z kolejką [BACKLOG.json](docs/wallpapers/BACKLOG.json) i [specyfikacją warstw](docs/LAYERED-WALLPAPERS.md).

Zakres assets-v1: **34 miasta, 14 regionów, 49 scen (w tym dwie osobne sceny Żyrardowa)**. Osobno powstają niebo, ciała niebieskie i materiały do animacji chmur, deszczu, mgły, gradu i śniegu. Status DONE wymaga zapisanych plików i kontroli jakości. Konfigurację zadania godzinnego zapisuje [AUTOMATION.json](docs/wallpapers/AUTOMATION.json); postęp i ograniczenia opisuje [dziennik](docs/wallpapers/RUNS.md).

Poniższe etapy aplikacji zachowują kontekst projektu, ale nie blokują przygotowania grafiki. Istniejące ilustracje koncepcyjne i kandydaci do warstw nie są jeszcze kompletną biblioteką ani wdrożonym silnikiem.

Wersja 1.0 • 21.11.2026 • status: plan produktu i backlog wdrożenia

## 1. Wizja i granice
DriveDeck to własny, minimalistyczny pulpit samochodowy działający jako aplikacja na telefonie Android i — po potwierdzeniu zgodności — wyświetlany na ekranie Android Auto. Projekt nie zastępuje firmware samochodu ani systemowego launchera Android Auto. Priorytety: czytelność w ruchu, bezpieczeństwo, wydajność, offline-first, prostota i estetyka. Docelowe środowisko testowe: Xiaomi 13T Pro / Android 16, Toyota Corolla E210 2019, AA Anything, Shizuku (opcjonalnie). Pierwsze testy tylko na postoju.

## 2. Architektura ekranu
### 2.1 Ekran główny
- Pełnoekranowa, adaptacyjna tapeta za przyciemnionymi widżetami; motyw jasny/ciemny.
- Lewy stały, wąski pasek: Home, Aplikacje, Nawigacja, Media, Telefon, Pogoda, Ustawienia. Po dotknięciu rozwija się boczny panel z podmenu; zawartość główna pozostaje widoczna i odpowiednio się zwęża. Wąskie ekrany: panel nakładany, z przyciskiem zamknięcia.
- Górny pasek: godzina, miasto/region, temperatura i symbol pogody, status łączności, opcjonalnie stan baterii telefonu.
- Centrum: duży skrót nawigacji / następny manewr tylko jeśli legalnie i technicznie dostępny z API; w przeciwnym razie przycisk otwierający nawigację. Kafelki pogody, kalendarza (opcjonalnie), ulubionych aplikacji.
- Dolny obszar: odtwarzacz (tytuł, wykonawca, play/pauza, poprzedni/następny), tylko przez dostępne i dozwolone API sesji multimedialnej.
- Edytor układu w telefonie: kolejność kafelków, rozmiar, widoczność, liczba kolumn; w samochodzie tylko proste akcje.
- Brak reklam, agresywnych powiadomień i drobnych elementów dotykowych.

### 2.2 Lewy panel i podmenu (inspiracja AnyAuto)
- Aplikacje: przypięte, ostatnie, wszystkie kompatybilne; wyszukiwarka i zmiana kolejności wyłącznie na telefonie/postoju.
- Nawigacja: skróty do dostępnych aplikacji i zapisanych miejsc; nie obiecujemy osadzania map obcych aplikacji.
- Media: lista dostępnych aplikacji, sterowanie aktywną sesją.
- Telefon: bezpieczne skróty do systemowego dialera/połączeń, bez własnego nieautoryzowanego dostępu do komunikacji.
- Pogoda: dziś, prognoza godzinowa, ostrzeżenia pogodowe.
- Narzędzia: zegar, kompas (opcjonalnie), diagnostyka rozdzielczości i połączenia.
- Ustawienia: motyw, tapeta, animacje, prywatność, cache, diagnostyka.
- Panel obsługuje dotyk, przycisk Wstecz i kontroler pokrętła, jeśli platforma dostarcza zdarzenia; stan panelu jest zachowywany przy przełączaniu ekranów.

## 3. Tapety — biblioteka i silnik
### 3.1 Model warstw
- Baza lokalizacji: miasto/region + charakterystyczna architektura lub krajobraz.
- Sezon: wiosna (zieleń i kwiaty), lato, jesień (żółte/pomarańczowe liście), zima (śnieg, gołe drzewa).
- Doba: rzeczywisty wschód/zachód na podstawie współrzędnych i daty, świt, dzień, zmierzch, noc.
- Pogoda: bezchmurnie, zachmurzenie, deszcz, śnieg, mgła, burza; źródło Open-Meteo lub inne API po sprawdzeniu licencji i warunków. Kod WMO z datą aktualizacji. Brak danych nie oznacza bezchmurnej pogody.
- Księżyc: faza i oświetlenie; przybliżona faza jest już w kodzie, precyzyjny kierunek i wysokość nad horyzontem wymagają obliczeń astronomicznych.
- Subtelne animacje: chmury, deszcz, śnieg, liście, refleksy, delikatne falowanie morza; brak błysków i gwałtownych ruchów. Domyślnie redukcja ruchu podczas jazdy.
- Zmiana lokalizacji: geofencing z histerezą, brak skakania tapety na granicach miast; fallback do regionu, a potem do uniwersalnego krajobrazu Polski.
- Offline: ostatni pakiet pogodowy z datą pobrania, bazowe sceny dostępne lokalnie, aktualizacja w tle tylko gdy jest sieć.
- Grafiki w kilku warstwach (tło, sylwetka miasta, roślinność, atmosfera, księżyc), WebP/AVIF/SVG/vector zależnie od wsparcia; ograniczenia pamięci, cache LRU.

### 3.2 Lokalizacje — priorytetowe
P0: Żyrardów (zabytkowe zakłady włókiennicze / architektura ceglana), Warszawa (Pałac Kultury i Nauki / skyline), Kraków (Wawel / Sukiennice), Gdańsk (Żuraw / nabrzeże), Wrocław (ratusz / mosty), Poznań (ratusz), Łódź (Manufaktura / przemysł), Katowice (Spodek), Gdynia (port), Szczecin (Wały Chrobrego).
P1: Bydgoszcz, Toruń, Lublin, Rzeszów, Białystok, Olsztyn, Opole, Kielce, Radom, Częstochowa, Bielsko-Biała, Gliwice, Zabrze, Sopot, Elbląg, Kalisz, Gorzów Wielkopolski, Zielona Góra, Płock, Legnica, Tarnów, Koszalin, Słupsk, Wałbrzych.
P2: pozostałe miasta wojewódzkie, miasta powiatowe według popytu, kolejne rozpoznawalne lokalizacje.
Regiony: Tatry, Beskidy, Bieszczady, Karkonosze/Sudety, Bałtyk, Mazury, Kaszuby, Jura Krakowsko-Częstochowska, Puszcza Białowieska, Roztocze, Pojezierze Pomorskie, Żuławy, Dolina Wisły, Mazowsze.
Każdy pakiet lokalizacji ma: ID, współrzędne/obszar, nazwę, źródła referencyjne zabytków, licencje, grafikę bazową, wersję, fallback i testy czytelności. Obrazy generowane przez AI oznaczamy jako interpretacje, nie zdjęcia ani wierne rekonstrukcje.

### 3.3 Przykład Żyrardowa
21 listopada, noc, bezchmurnie: ceglane zakłady, żółto-pomarańczowe drzewa, delikatne światło latarni, niebo i księżyc wyliczony z daty. Przykład nie oznacza, że warunki są aktualnie takie same. Przy deszczu: ciemniejsze niebo i dyskretne krople; zimą: gałęzie bez liści i śnieg, jeśli pogoda go wskazuje.

## 4. Integracja z AnyAuto i projektami bazowymi
- Inwentaryzacja funkcji AnyAuto: ekran informacyjny, lewy panel, nawigacja po podmenu, przełączanie aplikacji, przekazywanie dotyku, konfiguracja i połączenie z Android Auto.
- Osobna analiza kodu, licencji, zależności, kompatybilności z Android 16 i polityk Android Auto.
- Nie przenosimy pakietów ani uprawnień 1:1. Tworzymy adapter interfejsu i niezależne moduły, które można uruchamiać w trybie demonstracyjnym na telefonie.
- Open Car Project pozostaje obecną bazą eksperymentalną; AnyAuto i AA Anything są źródłami pomysłów/ewentualnych legalnie dostępnych integracji.
- Ryzyko krytyczne: Android Auto może nie zezwolić na pełnoekranowy, swobodny launcher, uruchamianie dowolnych aplikacji i osadzanie ich widoków. Shizuku nie gwarantuje obejścia ograniczeń hosta. Zapewniamy tryb telefonu i testowy tryb projekcji bez obietnicy zgodności.

## 5. Architektura techniczna
- Kotlin + Jetpack Compose; moduły: ui-shell, navigation-menu, widgets, wallpaper-engine, weather, location, media, settings, persistence, car-bridge.
- Stan UI jednokierunkowy, rozdzielony od źródeł danych; repozytoria z cache i obsługą błędów.
- Lokalizacja: wyłącznie uprawnienia potrzebne do działania, preferowana przybliżona; użytkownik może ręcznie wybrać miasto; żadnego ukrytego śledzenia.
- Pogoda: jawny dostawca i częstotliwość aktualizacji, cache i timestamp; offline fallback.
- Media: Android MediaSession i dostępne API; bez obchodzenia DRM.
- Ustawienia: DataStore; testy logiki lokalizacji i pogody, UI screenshot tests, testy dostępności.
- Ekran: pomiar faktycznej powierzchni projekcji; układ responsywny, nie zakładamy 800x480 jako specyfikacji Toyoty; duże cele dotykowe >=48 dp i wysokie kontrasty.
- Wydajność: animacja ograniczana do niewielu FPS, pauza przy braku widoczności, brak kosztownego renderingu w tle; logowanie czasu klatki i zużycia pamięci.
- Prywatność: brak analityki domyślnie, lokalizacja nie trafia do logów, klucze API poza repo.

## 6. Etapy i kryteria odbioru
### M0 — audyt i uruchomienie CI (po etapie materiałów)
[ ] Kompilacja APK w GitHub Actions, testy jednostkowe zielone.
[ ] Audyt istniejącego kodu Open Car Project oraz AnyAuto, licencji i wykonalności integracji.
[ ] APK uruchamia się na Xiaomi 13T Pro bez crashy.
[ ] Zrzuty ekranu z testów 800x480, 1024x600, 1280x720, 1920x720; rzeczywisty viewport Corolli dopiero po pomiarze.
### M1 — shell pulpitu i lewy panel (MVP)
[ ] Home z informacjami, zegarem i statycznymi kafelkami.
[ ] Lewy pasek i rozwijane podmenu: Aplikacje, Nawigacja, Media, Pogoda, Ustawienia.
[ ] Obsługa Wstecz, panel overlay/adaptive, zapamiętywanie wyboru.
[ ] Ekran ustawień na telefonie, brak martwych przycisków.
### M2 — tapety adaptacyjne (MVP+)
[x] Przybliżone regiony i lista miast (częściowa).
[x] Sezonowa kolorystyka i przybliżone fazy Księżyca w kodzie.
[ ] Wiarygodne dane pogodowe z API i jawny stan „brak danych”.
[ ] Animacje z trybem redukcji ruchu.
[ ] Osobne, zatwierdzone ilustracje Żyrardowa i 9 kolejnych lokalizacji.
[ ] Astronomiczny wschód/zachód, rzeczywista pozycja Księżyca.
### M3 — widżety i integracje
[ ] Sterowanie mediami i status odtwarzania.
[ ] Pogoda dziś / godziny, alerty.
[ ] Skróty do nawigacji, ulubionych i aplikacji dostępnych w danym środowisku.
[ ] Konfigurowalne kafelki, kolejność i wielkość.
### M4 — biblioteka PL
[ ] Pakiety P1 i regiony, sprawdzone odniesienia architektoniczne.
[ ] Cache, pobieranie paczek, fallback bez internetu, budżet pamięci.
[ ] Testy wariantów pór roku, pogody i faz Księżyca.
### M5 — integracja samochodowa i stabilizacja
[ ] Test na postoju w Corolli: projekcja, przyciski, dotyk, pasek systemowy, rozdzielczość.
[ ] Testy jasność/noc, połączenie/rozłączenie, utrata GPS, utrata sieci, dłuższa sesja.
[ ] Bezpieczeństwo i zgodność z ograniczeniami platformy; ewentualne funkcje niedozwolone pozostają tylko na telefonie.
[ ] Wersja beta APK, changelog i instrukcja instalacji.

## 7. Priorytety MoSCoW
MUST: stabilne uruchomienie, ekran główny, lewe menu, poprawny layout, lokalizacja/fallback, podstawowe tapety, tryb offline, bezpieczne sterowanie.
SHOULD: pogoda na żywo, faza Księżyca, sezony, 10 lokalizacji, media, ustawienia.
COULD: dodatkowe miasta, subtelne animacje, własne paczki tapet, kalendarz, diagnostyka.
WON'T w pierwszej wersji: odtwarzanie wideo podczas jazdy, obchodzenie blokad Android Auto, uruchamianie dowolnych aplikacji z gwarancją działania, własny system nawigacji.

## 8. Definicja ukończenia
Funkcja jest „gotowa” dopiero gdy kod jest w repo, CI przechodzi, istnieją testy/QA, UI działa na telefonie, brak krytycznych błędów i opisano ograniczenia Android Auto. Sam commit nie oznacza ukończonego etapu.

## 9. Rejestr ryzyk
R1 Krytyczne: restrykcje Android Auto i brak zgodnej projekcji; mitigacja: prototyp i test M0/M5, fallback telefon.
R2 Wysokie: niezgodne zależności upstream / CI; mitigacja: przypięty commit i szybkie poprawki.
R3 Średnie: nieaktualna pogoda/GPS; mitigacja: cache, timestamp, ręczne miasto.
R4 Średnie: rozproszenie kierowcy; mitigacja: mały ruch, prosty UI, duże cele, brak błysków.
R5 Średnie: prawa do materiałów graficznych; mitigacja: licencje i własne ilustracje.
R6 Średnie: bateria/temperatura telefonu; mitigacja: redukcja FPS, pauzowanie, profilowanie.

## 10. Najbliższa kolejność prac

1. Realizować assets-v1 zgodnie z docs/WALLPAPER-ROADMAP.md i aktualnym BACKLOG.json.
2. Dokończyć osobne warstwy obu zatwierdzonych kadrów Żyrardowa oraz wspólny zestaw nieba i pogody.
3. Uzupełnić wszystkie pozostałe miasta P0, P1 i 14 regionów; zapisywać statusy i wyniki kontroli po każdym przebiegu.
4. Po odbiorze 49 scen i materiałów wspólnych zamknąć bibliotekę i wyłączyć zadanie generujące.
5. Następnie wrócić do CI/APK, audytu AnyAuto, powłoki pulpitu, menu i renderowania warstw.
6. W kolejnym etapie dodać pogodę, astronomię, GPS i animacje oraz sprawdzić rzeczywisty ekran Toyoty.
