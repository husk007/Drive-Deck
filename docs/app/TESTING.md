# Drive Deck: instalacja, Android Auto i testy

Stan na 11.12.2026. Dotyczy APK `pl.drivedeck.launcher` zbudowanego z przypiętego Open Car Project
`8551c3406f597ed87b4b93517a564bfa59bb7aad` i overlayu z tego repozytorium. Testy w samochodzie wykonuj wyłącznie na postoju.

![Tapety graficzne na telefonie i ekran Android Auto](preview-painted-and-car.jpg)

Podgląd pochodzi z Robolectric na JVM, a nie z telefonu. Ustawienia: [preview-settings.jpg](preview-settings.jpg). Księżyc (kwadra, pełnia, sierp z 2024 r.): [preview-moon.jpg](preview-moon.jpg).

## Co jest w tej wersji

| Funkcja | Stan |
| --- | --- |
| **Aplikacja Android Auto** | Manifest deklaruje Drive Deck jako aplikację Android Auto: `com.google.android.gms.car.application` → `automotive_app_desc.xml` oraz usługę `CarAppService` w kategorii **NAVIGATION**. Tylko ta kategoria daje pełną powierzchnię do rysowania. Nie są potrzebne żadne pośredniczące aplikacje ([ORIGIN](../ORIGIN.md)). |
| Ekran Drive Deck w aucie | Tapeta (ta sama co w telefonie), układ na cały ekran (także pas pod przyciskiem Android Auto). Po lewej wąska kolumna z przyciskami **Aplikacje** (gdy w telefonie wybrano co najmniej jedną aplikację) i **Mapy** (otwiera aplikację nawigacji). Obok: duży zegar, data, pogoda z jej stanem i nazwa miejsca, pod nimi jedna karta **Powiadomienia** (licznik, nazwa aplikacji, tytuł, treść, wiek: „teraz”, „5 min”, „2 godz.”). Po prawej karta **Teraz gra** (okładka, tytuł i wykonawca; dotknięcie: pauza/odtwarzanie), **karta nawigacji** (gdy Mapy Google lub Waze prowadzą; dotknięcie otwiera tę aplikację) i aktualności. Systemowy przycisk Android Auto ma tylko dzwonek (lista powiadomień). Kolory akcentów (nazwy aplikacji, „AKTUALNOŚCI”, licznik, pasek postępu, karta nawigacji) i delikatne podbarwienie przycisków z obwódką idą za ustawieniem launchera **Kolor akcentu** (także Material You). Gdy w aucie Drive Deck ma tylko połowę ekranu (podział z inną aplikacją): zegar, data, pogoda i miejsce, pod nimi powiadomienia i aktualności, bez karty „Teraz gra” i nawigacji. Podgląd: [preview-car-news.jpg](preview-car-news.jpg) |
| Aplikacje z telefonu w aucie | Wybierasz je w telefonie (Ustawienia → Android Auto → Aplikacje na ekranie auta). W aucie: siatka ikon. **Bez Shizuku** tryb zastępczy: aplikacja otwiera się na telefonie, a w aucie widać cały ekran telefonu (MediaProjection; zgoda raz na połączenie; telefon odblokowany; tylko w czasie pokazywania Drive Deck nie pozwala zgasić ekranu i obraca go poziomo (niewidoczny piksel ukryty w otworze aparatu); dotyk przez usługę ułatwień dostępu Drive Deck). Po dotknięciu aplikacja uruchamia się na wirtualnym ekranie rysowanym w oknie Android Auto, przez **Shizuku**. Dotyk przekazywany jest jako tap; przewijanie działa w trybie przesuwania (ikona dłoni) |
| **Aktualności w aucie** | Po prawej, pod kartami „Teraz gra” i nawigacji, karta aktualności do dołu ekranu; większa czcionka, pasek postępu czytania na dole karty.
| **Tapety świąteczne** | Według daty w telefonie, bez względu na lokalizację i ręcznie wybraną scenę; styl wesoły, „sklepowy”, bez motywów religijnych. Boże Narodzenie (6 grudnia i 20 grudnia–6 stycznia, poza 31.12–1.01): Mikołaj w saniach z reniferami, choinka, chatka, bałwan, śnieg. Sylwester i Nowy Rok (31.12–1.01): fajerwerki nad miastem, kieliszki szampana, butelka z wystrzeliwującym korkiem, konfetti. Walentynki (14.02): wielkie serce, balony-serca, prezenty. Tłusty czwartek (52 dni przed Wielkanocą): latający pączek, patera z pączkami, kawa. Dzień Kobiet (8.03): bukiet tulipanów, balony, płatki. Wielkanoc (sobota–poniedziałek): zajączek, koszyk z pisankami, kurczaczki, motyle. 1–3 maja i 11 listopada: biało-czerwone flagi, girlanda, balony. Dzień Matki (26.05): tulipany, balony-serca. Dzień Dziecka (1.06): latawiec, balony, piłka, wiatraczek. Halloween (31.10): dynie ze światłem, nietoperze na tle Księżyca, liście. Rysowane wektorowo (własne rysunki), na niebie pory dnia; ziemia według pory roku. Nazwa miejsca, pogoda i aktualności nadal zależą od lokalizacji. Przełącznik „Tapety świąteczne” (domyślnie wł.); w trybie demo pole „Święto”. Podglądy: [preview-christmas.jpg](preview-christmas.jpg), [preview-holidays.jpg](preview-holidays.jpg) |
| Shizuku | Status i nadanie zgody, przycisk „Nadaj uprawnienia Drive Deck” (lokalizacja, stan telefonu, powiadomienia, dostęp do powiadomień, wyświetlanie nad aplikacjami, bez optymalizacji baterii) oraz opcjonalnie „Pokaż w Android Auto bez Nieznanych źródeł” |
| **Tapety graficzne** | 18 scen z wygenerowanych warstw: Żyrardów (Hiellego w 4 porach roku, kościół), Warszawa, Kraków, Gdańsk, Gdynia, Wrocław, Poznań, Łódź, Katowice, Szczecin, Bałtyk, Kaszuby, Mazury, Jura, Tatry, Bieszczady, Roztocze. Niebo ma 4 wersje (świt, dzień, zmierzch, noc). Pogoda i pora dnia zmieniają oświetlenie sceny. Pozostałe miejsca mają krajobraz wektorowy. Przełącznik „Tapety graficzne” |
| **Podpis** | Każdy build (lokalny i z CI) podpisany tym samym kluczem Drive Deck, więc kolejne wersje instalują się na poprzednie bez odinstalowania |
| Poprzednie funkcje | Pogoda Open-Meteo ze stanem aktualności, ręczna scena, tryb demo, diagnostyka, pulpit Open Car Project |

Czego nie ma: dźwięku z aplikacji wyświetlanych w aucie (idzie jak zwykle z telefonu przez Android Auto), klawiatury w aucie, lewego panelu ze specyfikacji, sezonowych warstw dla scen innych niż Hiellego, animacji.

## Na co reaguje tapeta

| Wejście | Co się dzieje | Źródło i ograniczenia |
| --- | --- | --- |
| **Lokalizacja** | Scena miasta (32 strefy, w tym Wiskitki, Mszczonów, Grodzisk Mazowiecki i Skierniewice wokół Żyrardowa) albo regionu (10), poza nimi ogólna Polska. Zmiana po dwóch zgodnych odczytach co minutę | Przybliżona lokalizacja telefonu, bez historii i bez wysyłania. Bez aktualnego odczytu GPS pokazywane jest ostatnie znane miejsce (zapisane w telefonie: ID sceny i pozycja zaokrąglona do ~10 km). Malowane: 25 miast (w tym Wiskitki, Mszczonów, Grodzisk Mazowiecki) i 7 regionów, reszta wektorowa (m.in. Skierniewice, Toruń). Ręczny wybór sceny ma pierwszeństwo |
| **Pora dnia** | Świt, dzień, zmierzch i noc: inne niebo i oświetlenie sceny, gwiazdy w nocy | Z wysokości Słońca liczonej w telefonie (offline): powyżej 6° dzień, poniżej −6° noc, pomiędzy świt lub zmierzch |
| **Słońce** | Tarcza w prawdziwym kierunku i na prawdziwej wysokości, nisko pomarańczowa | Efemeryda (dokładność ok. 0,01°). Widok jak na południe: wschód po lewej, zachód po prawej. Wysokość przeskalowana do wolnego nieba nad budynkami i górami |
| **Księżyc** | Prawdziwa faza i oświetlona część; cień (terminator) skierowany od Słońca; słaba poświata ciemnej części; widoczny też w dzień (bledszy); niewidoczny pod horyzontem | Efemeryda (kilka minut kątowych), sprawdzona w testach na zaćmieniach i pełniach z 2000–2024. Tarcza z materiałów `shared/moon_disc`. Tarcza trafia w wolny fragment nieba nad linią horyzontu danej sceny. Gdy w kierunku Księżyca nieba nie ma (np. Tatry), przesuwa się do najbliższego wolnego nieba i w razie potrzeby nieco się zmniejsza |
| **Pogoda** | Bezchmurnie, częściowe zachmurzenie, pochmurno (chmury, szare niebo, ciemniejsza scena), mżawka, deszcz, burza (opady), śnieg, mgła. Słońce, Księżyc i gwiazdy tylko przy bezchmurnym lub częściowo zachmurzonym niebie | Open-Meteo co 15–20 min. Stan „aktualna” do 45 min, „nieaktualna” do 6 h, potem brak danych, czyli neutralne niebo (nigdy udawane słońce) |
| **Pora roku** | Żyrardów (Hiellego): inne korony drzew w każdej porze roku, zimą gołe pnie. Sceny wektorowe: kolor terenu, zimą ośnieżone szczyty | Pozostałe malowane sceny nie mają jeszcze warstw sezonowych ani śniegu na ziemi |

Ruch: brak. Tapeta jest statyczna i odświeża się co minutę (zegar, Słońce, Księżyc), przy zmianie pogody i przy zmianie miejsca.

## Język

Cała aplikacja jest po polsku: 301 tekstów Open Car Project i wszystkie teksty Drive Deck. Polski działa automatycznie przy polskim języku telefonu, można go też wybrać w Ustawienia → Język → **Polski**. Ekran w aucie używa języka telefonu.

## 1. Instalacja

- Plik: **Releases** w repozytorium [husk007/Drive-Deck](https://github.com/husk007/Drive-Deck/releases/latest) (`drive-deck-<wersja>.apk` i suma SHA-256), także link na [husk-labs.com](https://husk-labs.com). Do testów: `build/drive-deck-<wersja>.apk` z `scripts/build_apk.sh` albo artefakt `drive-deck-apk` z GitHub Actions.
- Każdy build jest podpisany tym samym kluczem, więc nowa wersja instaluje się na starą bez odinstalowania (ustawienia zostają).
- Bez komputera: otwórz APK w Menedżerze plików i zezwól na instalację. Przez ADB: `adb install -r drive-deck-<wersja>.apk`.

## 2. Android Auto: żeby Drive Deck pojawił się w aucie

Android Auto pokazuje bez dodatkowych kroków tylko aplikacje, których źródłem instalacji jest Sklep Play. Plik APK otwarty w Menedżerze plików ma inne źródło, dlatego po takiej instalacji Drive Deck znika z menu auta. Wybierz **jedną** z dróg:

**A. Aktualizacje z Drive Deck przez Shizuku (zalecane, bez dodatkowych aplikacji)**
1. Uruchom Shizuku (rozdział 3) i zezwól Drive Deck na dostęp.
2. Pierwszy raz: Ustawienia → Android Auto → „Pokaż w Android Auto bez Nieznanych źródeł”. Drive Deck zainstaluje się ponownie ze Sklepem Play jako źródłem i zamknie się; ustawienia zostaną.
3. Kolejne wersje: Ustawienia → **Aktualizacje** → „Sprawdź aktualizacje” → „Pobierz i zainstaluj”. Drive Deck pobiera APK z najnowszego wydania i instaluje go przez Shizuku od razu ze Sklepem Play jako źródłem. Aplikacja się zrestartuje i nadal będzie w menu Android Auto. Bez działającego Shizuku aktualizacja przejdzie przez zwykły instalator Androida i trzeba będzie powtórzyć krok 2.
4. Gdy mimo to zainstalujesz nowszy APK z pliku: przy działającym Shizuku Drive Deck sam przywróci źródło „Sklep Play” zaraz po aktualizacji (raz na wersję).

**B. „Nieznane źródła” w Android Auto (oficjalna opcja dewelopera)**
1. Telefon: w ustawieniach systemu wyszukaj **Android Auto** (na Xiaomi zwykle: Połączenie i udostępnianie → Android Auto). Z Drive Deck: Ustawienia → Android Auto → „Ustawienia Android Auto”, a stamtąd „Dodatkowe ustawienia w aplikacji”.
2. Przewiń na dół i dotknij **Wersja** 10 razy, potwierdź tryb dewelopera.
3. Menu ⋮ → **Ustawienia dewelopera** → włącz **Nieznane źródła**. To ustawienie zostaje włączone po aktualizacjach Drive Deck.
4. Odłącz i podłącz telefon do auta. Jeśli ikony nie ma: Android Auto → Dostosuj program uruchamiający → zaznacz Drive Deck.

Droga A to obejście filtru Android Auto: działa na wielu wersjach systemu, ale Google może je zablokować. Jedyna droga zawsze bez obejść to dystrybucja przez Sklep Play (np. ścieżka testów wewnętrznych w Google Play Console).

## 3. Shizuku (dla aplikacji z telefonu na ekranie auta)

1. Zainstaluj **Shizuku** (Sklep Play: „Shizuku”, autor RikkaApps).
2. Uruchom je przez **debugowanie bezprzewodowe**: Shizuku → „Parowanie”, w opcjach programisty włącz Debugowanie bezprzewodowe i wpisz kod parowania z powiadomienia. Na Xiaomi włącz też „Debugowanie USB (ustawienia zabezpieczeń)”. Po restarcie telefonu Shizuku trzeba uruchomić ponownie.
3. Drive Deck → Ustawienia → **Shizuku** → „Zezwól”. Status zmieni się na „Shizuku połączone”.
4. „Nadaj uprawnienia Drive Deck”: wynik w formie „Gotowe: udane kroki X z 8”. Niektóre kroki mogą się nie udać na danej wersji systemu, to nie jest błąd krytyczny.
5. „Aplikacje na ekranie auta” → **Wybierz**: zaznacz np. Spotify, YouTube Music, Waze. Kolejność zaznaczania to kolejność w aucie.

Jak to działa: Shizuku tworzy w procesie z prawami `adb shell` zaufany wirtualny ekran, który rysuje bezpośrednio w oknie Drive Deck w Android Auto. Wybrana aplikacja jest na nim uruchamiana (`am start --display`), a dotknięcia ekranu auta trafiają do niej (`input -d <ekran> tap`). Bez Shizuku auto pokazuje pulpit Drive Deck z tapetą, zegarem i pogodą.

## 4. Lista testów

| ID | Krok | Oczekiwany wynik |
| --- | --- | --- |
| DD-M0-01 | Instalacja i start na telefonie | Brak crasha, pulpit i dock |
| DD-ART-01 | Settings → Background → Krajobraz zależny od lokalizacji; scena ręczna „Kraków” | Malowane Sukiennice; diagnostyka: „Scena malowana” |
| DD-ART-02 | Demo: pora dnia Noc, pogoda Deszcz, potem Mgła | Scena przyciemniona, deszcz lub mgła na obrazie, plakietka DEMO |
| DD-ART-03 | Scena „Żyrardów – Hiellego”, pora roku Wiosna/Lato/Jesień/Zima | Drzewo w każdej z 9 donic, pośrodku otworu, coraz mniejsze w głąb ulicy; inne korony w każdej porze roku, zimą gołe pnie; budynki bez zmian. Podgląd: [preview-hiellego-trees.jpg](preview-hiellego-trees.jpg) |
| DD-ART-04 | Przełącznik „Tapety graficzne” wył. | Wraca krajobraz wektorowy |
| DD-SC-01 | Scena „Automatycznie”, zgoda na lokalizację | Miasto/region z lokalizacji; jeśli ma grafikę, to malowana |
| DD-SC-04 | Jazda Żyrardów → Wiskitki / Mszczonów / Grodzisk Mazowiecki / Skierniewice (nazwa miejsca na ekranie auta albo diagnostyka) | W mieście: jego nazwa i własna sylwetka z wieżą kościoła; między miastami „Mazowsze”; zmiana po dwóch zgodnych odczytach (do ok. 2 min). Strefy od centrum: Żyrardów 4,5 km, Wiskitki 2 km, Mszczonów 3 km, Grodzisk 4,5 km, Skierniewice 5,5 km; przy nakładaniu wygrywa najbliższe miasto. Podgląd: [preview-towns-near-zyrardow.jpg](preview-towns-near-zyrardow.jpg) |
| DD-SC-05 | Scena „Automatycznie”: odczyt w Wiskitkach, potem wyłączona lokalizacja (albo garaż/tunel) i ponowne uruchomienie aplikacji lub Android Auto | Dalej Wiskitki, diagnostyka „ostatnia znana lokalizacja (teraz brak GPS)”; po nowym odczycie scena z bieżącej pozycji. Bez nigdy zapisanego miejsca: „Polska” |
| DD-AA-01 | Android Auto z „Nieznanymi źródłami” (lub B) | Drive Deck widoczny w menu aplikacji Android Auto |
| DD-AA-02 | Otwórz Drive Deck w aucie | Zegar, data, pogoda i nazwa miejsca u góry po lewej (ta sama wielkość co wcześniej), pod nimi jedna karta powiadomień; po prawej „Teraz gra” z tytułem i wykonawcą, karta nawigacji przy aktywnej trasie, aktualności; górny pas ekranu wykorzystany; nic nie nachodzi na siebie ani na przycisk Android Auto |
| DD-AA-09 | Otwórz aplikację z telefonu (z Shizuku i bez) | Przyciski **Wstecz** i **Zamknij** Drive Deck w kolumnie po lewej (przy kierowcy); przycisk Android Auto po prawej to **Aplikacje** (przełączenie na inną aplikację), bez drugiego ✕; obraz aplikacji między nimi, nic go nie zasłania |
| DD-AA-13 | Pulpit w aucie | Po lewej kolumna Drive Deck: **Aplikacje** (gdy wybrano aplikacje) i **Mapy**; przycisk Android Auto tylko z dzwonkiem; żaden przycisk się nie powtarza |
| DD-AA-10 | Z Shizuku: aplikacja tylko pionowa (np. Messenger) | Pokazuje się prosto, w pionowym pasie pośrodku, nie bokiem |
| DD-AA-11 | Z Shizuku: dotknij pola tekstowego | Klawiatura pokazuje się na ekranie auta (Android 13+ z Shizuku); pisanie stukaniem działa |
| DD-AA-12 | Podziel ekran Android Auto (pulpit Drive Deck w węższej karcie) | Jedna kolumna: belka, zegar, data, pogoda, miejsce, pod spodem powiadomienia; nic nie ucięte w połowie słowa ani pod ikonami. Podgląd: [preview-car-layouts.jpg](preview-car-layouts.jpg) |
| DD-AA-08 | Dotknij belki powiadomień albo przycisku „Powiadomienia” | Lista ostatnich powiadomień w aucie (tylko odczyt); bez dostępu do powiadomień jawny komunikat |
| DD-AA-14 | W ustawieniach launchera zmień **Kolor akcentu** (np. pomarańczowy, potem Material You) przy podłączonym Android Auto | Na ekranie auta w ciągu chwili: nazwy aplikacji w powiadomieniach, licznik, „AKTUALNOŚCI”, pasek postępu i karta nawigacji w nowym kolorze; przyciski Aplikacje/Mapy (i Wstecz/Zamknij przy aplikacji z telefonu) lekko podbarwione z cienką obwódką w tym kolorze |
| DD-AA-15 | W Android Auto ustaw podział ekranu: Drive Deck i druga aplikacja (Drive Deck w lewej karcie), włącz muzykę | Cały układ w widocznej karcie (nic nie ucięte przy prawej krawędzi): zegar, data, pogoda i miejsce (mniejsze niż na pełnym ekranie), pod nimi powiadomienia i aktualności, tapeta ułożona dla karty; brak karty „Teraz gra” (i nawigacji); po powrocie do pełnego ekranu karty wracają. Logcat `DriveDeck/CarViewport`: „visible area” i „stable area” |
| DD-NEWS-01 | Otwórz Drive Deck w aucie z siecią w telefonie, scena Żyrardów (albo ręcznie Gdańsk, Kraków) | Po kilku–kilkunastu sekundach karta „AKTUALNOŚCI” z pełnym artykułem (tytuł, źródło, data, licznik np. 1/12); najpierw lokalne źródło (zyrardow.pl, Radio Gdańsk, Radio Kraków); tekst stoi kilka sekund, płynnie się przewija, krótki artykuł stoi co najmniej 10 s; po ostatnim wraca pierwszy |
| DD-NEWS-02 | Dotknij karty aktualności; potem wyłącz sieć w telefonie i uruchom Android Auto ponownie | Dotknięcie: następny artykuł. Bez sieci: ostatnio pobrane artykuły z pamięci; bez nich komunikat „Aktualności niedostępne: brak połączenia” |
| DD-NAV-01 | W czasie nawigacji w Mapach Google (albo Waze) dotknij karty nawigacji na pulpicie Drive Deck | Otwiera się ta aplikacja nawigacyjna z telefonu na ekranie auta, jak z siatki „Aplikacje” (z Shizuku na osobnym ekranie, bez niego obraz telefonu); „Zamknij” wraca do pulpitu. Gdy aplikacji nie da się uruchomić: lista powiadomień |
| DD-NEWS-03 | Aktywna nawigacja w Mapach Google, muzyka i kilka powiadomień | Jedna karta powiadomień pod zegarem (bez osobnej belki u góry); po prawej „Teraz gra”, karta nawigacji (zwężona obok przycisku Android Auto) i aktualności; nic nie nachodzi na siebie ani na przycisk Android Auto; tekst bez znaczników HTML (`&nbsp;`, `<h2>`); przełącznik „Aktualności na ekranie auta” wył. chowa kartę aktualności |
| DD-AA-03 | Brak wybranych aplikacji (albo wszystkie odinstalowane) | W pasku akcji auta nie ma przycisku „Aplikacje”; po wybraniu aplikacji w telefonie przycisk pojawia się sam |
| DD-AA-04 | Shizuku **wyłączone**, „Wyświetlanie nad innymi aplikacjami” włączone, dotknij ikonę aplikacji w aucie | Telefon pyta o zgodę na nagrywanie ekranu (potwierdź na postoju); aplikacja otwiera się na telefonie, a w aucie widać cały ekran telefonu; telefon obraca się poziomo (także przy wyłączonym autoobracaniu) i ekran nie gaśnie; po „Zamknij” telefon wraca do zwykłej orientacji i usypiania; w telefonie powiadomienie „Drive Deck pokazuje ekran telefonu w aucie” |
| DD-AA-04b | Jak wyżej, z włączoną usługą „Drive Deck: dotyk z ekranu auta” | Stuknięcia i przesuwanie w aucie działają na telefonie; „Wstecz” cofa; bez usługi komunikat „tylko podgląd” |
| DD-AA-04c | Shizuku wyłączone i brak uprawnienia do wyświetlania nad innymi aplikacjami | Komunikat w aucie z prośbą o to uprawnienie, brak crasha |
| DD-AA-05 | Shizuku **gotowe**, dotknij np. Spotify | Spotify na ekranie auta, tap działa, „Wstecz” cofa w aplikacji, „Zamknij” wraca do siatki |
| DD-AA-06 | Przewijanie listy w aplikacji: ikona dłoni (pan) i przeciągnięcie | Lista się przewija (z opóźnieniem ok. 0,2–0,5 s) |
| DD-AA-07 | Logcat `DriveDeck/CarViewport` | Rzeczywista rozdzielczość i DPI ekranu Corolli |
| DD-SH-01 | „Nadaj uprawnienia Drive Deck” | „udane kroki X z 8”, pogoda i powiadomienia działają bez pytań |
| DD-AST-01 | Bezchmurna noc z Księżycem nad horyzontem, scena z dużym fragmentem nieba (np. Bałtyk, Mazury) | Tarcza z fazą zgodną z kalendarzem, oświetlona od strony Słońca, po lewej, gdy Księżyc jest na wschodzie |
| DD-XMAS-01 | Między 20 grudnia a 6 stycznia otwórz Drive Deck w telefonie i w aucie (o zmierzchu albo w nocy) | Tapeta świąteczna: sanie Mikołaja z reniferami na niebie, choinka, chatka, bałwan, świecące lampki; nazwa miejsca pod zegarem i aktualności jak dla prawdziwej lokalizacji; wyłączenie „Tapeta świąteczna” przywraca scenę miejsca; od 7 stycznia scena miejsca wraca sama |
| DD-HOL-01 | Ustawienia Drive Deck, tryb demo: w polu „Święto” wybieraj kolejno każde święto (telefon i auto) | Tapeta danego święta zamiast sceny miejsca, motyw na niebie nie zasłania zegara; „Przywróć automat” wraca do sceny według daty |
| DD-HOL-02 | W dniu święta (np. 14 lutego, tłusty czwartek, Wielkanoc) otwórz Drive Deck | Właściwa tapeta świąteczna sama się pokazuje; następnego dnia wraca scena miejsca; wyłączenie „Tapety świąteczne” wyłącza wszystkie |
| DD-LANG-01 | Telefon po polsku albo Ustawienia → Język → Polski | Wszystkie ekrany i ustawienia po polsku |
| DD-UPD-01 | Zainstaluj kolejny build tej samej gałęzi | Instaluje się na poprzedni (ten sam podpis), ustawienia zostają |
| DD-UPD-04 | Shizuku działa, zainstalowana starsza wersja; Ustawienia → Aktualizacje → „Sprawdź aktualizacje” → „Pobierz i zainstaluj” | Drive Deck pobiera APK z wydania, restartuje się w nowej wersji (Ustawienia → Aktualizacje: „Zainstalowana wersja …”), w Ustawienia → Android Auto: „źródło instalacji Sklep Play”; Drive Deck nadal w menu Android Auto bez „Nieznanych źródeł”; log `DriveDeck/Install`: „update with Play Store as installer: scheduled” |
| DD-UPD-02 | Shizuku działa; instalacja nowszego APK z pliku (Menedżer plików) | Po kilku sekundach Drive Deck sam instaluje się ponownie ze Sklepem Play jako źródłem (log `DriveDeck/Install`) i nadal jest w menu Android Auto. Najwyżej raz na build: gdy system nie zachowa źródła, nie ma pętli ponownych instalacji. Bez Shizuku: w ustawieniach ostrzeżenie „Zainstalowany z pliku…” i przycisk do ręcznego użycia |
| DD-UPD-03 | Otwórz ustawienia launchera kilka razy (Shizuku działa, Drive Deck zainstalowany z pliku) | Ustawienia zostają otwarte; Drive Deck nie zamyka się i nie instaluje ponownie sam z ekranu ustawień |

## 5. Logi (ADB)

```sh
adb logcat -s DriveDeck/Scene DriveDeck/Viewport DriveDeck/CarViewport DriveDeck/Mirror DriveDeck/Shizuku DriveDeck/Art
```

- `DriveDeck/CarViewport`: rozmiar i DPI ekranu Android Auto, czyli rzeczywisty ekran Corolli.
- `DriveDeck/Mirror`: wynik utworzenia wirtualnego ekranu i uruchomienia aplikacji. Przy błędzie zawiera powód.
- `DriveDeck/Art`: brakujący lub zmodyfikowany plik tapety (sprawdzana suma SHA-256).

## 6. Znane ograniczenia i ryzyka

- **Nic z Android Auto i Shizuku nie zostało jeszcze sprawdzone na prawdziwym telefonie ani w aucie.** Kod się kompiluje, testy jednostkowe przechodzą, a ekran auta został wyrenderowany na JVM. Wirtualny ekran przez Shizuku korzysta z ukrytych API Androida. Na Android 16 / HyperOS może wymagać poprawek; komunikat błędu pokaże się w aucie i w logcat `DriveDeck/Mirror`.
- Kategoria NAVIGATION to jedyny sposób, by aplikacja Android Auto dostała własną powierzchnię do rysowania. Takiej aplikacji nie da się opublikować w Sklepie Play bez prawdziwej nawigacji. Do prywatnego użytku nie ma to znaczenia.
- Aplikacje z ochroną treści (DRM wideo, bankowe) mogą pokazywać czarny ekran na wirtualnym wyświetlaczu.
- Dotyk przez `input` ma opóźnienie rzędu 0,2–0,5 s. Wystarcza do przycisków, gorzej sprawdza się przy szybkim przewijaniu.
- Tapety to materiały ze statusem REVIEW/REWORK z procesu produkcji grafik. Włączone do aplikacji z Twojej decyzji (28.11.2026). Na Roztoczu usunięto fioletowe resztki tła z koron drzew. Tatry i Bieszczady różnią się kadrem od zdjęć referencyjnych.
- Aktualności czyta się tylko na postoju lub czyta pasażer. Źródła zależą od stron, które mogą zmienić format: Radio Opole odrzuca automatyczne pobieranie (na Opolszczyźnie zostają wiadomości krajowe); Radio Katowice nie ma kanału RSS, dla Śląska używana jest TVS; Skierniewice i Mszczonów nie mają własnego kanału (Radio Łódź / żyrardow.pl i RDC). Radio Lublin daje część pełnych tekstów.
- Klucz podpisu `signing/drivedeck-dev.jks` jest w repozytorium (hasło w `scripts/apply_overlay.py`). To klucz deweloperski do prywatnego projektu. Przy publikacji podpisuj kluczem z sekretów (`RELEASE_KEYSTORE_*`, obsługiwane przez build).
