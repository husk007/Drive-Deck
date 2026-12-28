# Pochodzenie kodu i zależności Drive Deck

Stan na 28.11.2026. Ten dokument mówi wprost, co w aplikacji jest cudze, co nasze i od czego zależy działanie.

## 1. Kod w APK

| Część | Pochodzenie | Licencja | Gdzie |
| --- | --- | --- | --- |
| Ekran telefonu: siatka modułów, dock, szuflada aplikacji, ustawienia, moduły nawigacji, odtwarzacza i powiadomień, kamera cofania, klimatyzacja, wyspa muzyki, pobieranie pogody Open-Meteo, odczyt sesji multimediów i powiadomień | **[Open Car Project](https://github.com/maldos23/open-car-project)**, commit `8551c3406f597ed87b4b93517a564bfa59bb7aad` (155 plików Kotlin). Pobierany przy budowaniu, nie leży w tym repozytorium. | Apache 2.0 | `build/upstream` po `scripts/build_apk.sh` |
| Tapety (silnik, malowane sceny, efekty pogody, Słońce i Księżyc), wybór sceny, tryb demo, aplikacja Android Auto (ekran auta, siatka aplikacji, powiadomienia w aucie), integracja z Shizuku, ustawienia Drive Deck, polskie tłumaczenie | **Drive Deck** (pliki Kotlin, zasoby, skrypty) | wszelkie prawa zastrzeżone, [LICENSE](../LICENSE) | `overlay/`, `scripts/` |
| Zmiany w plikach Open Car Project (8 plików) | Drive Deck, nakładane skryptem `scripts/apply_overlay.py` | Apache 2.0 (zmienione pliki oznaczone w [NOTICE](../NOTICE)) | lista w [NOTICE](../NOTICE) |

Kod Drive Deck korzysta z siedmiu klas Open Car Project: `WeatherSource` i `CurrentWeather` (pogoda), `Weather`, `WeatherCondition` (model pogody), `MediaSessionSource` (odtwarzana muzyka), `LauncherNotificationListener` (powiadomienia i wskazówki Map/Waze) oraz `hasNotificationAccess`. Nazwa pakietu kodu `org.opencarproject.launcher` pochodzi z Open Car Project; identyfikator aplikacji na telefonie to `pl.drivedeck.launcher`.

## 2. Biblioteki dołączone do APK (oprócz zależności Open Car Project)

| Biblioteka | Po co | Licencja |
| --- | --- | --- |
| AndroidX Car App Library 1.7.0 (Google) | Aplikacja Android Auto | Apache 2.0 |
| Shizuku API i provider 13.1.5 (RikkaApps) | Połączenie z aplikacją Shizuku | Apache 2.0 |
| HiddenApiBypass 6.1 (LSPosed) | Wirtualny ekran w procesie Shizuku | Apache 2.0 |
| jsoup 1.17.2 | Aktualności w aucie (RSS i strony) | MIT |

## 3. Od czego zależy działanie

| Program lub usługa | Potrzebny? | Do czego |
| --- | --- | --- |
| Android Auto (Google) | **Tak, w aucie** | To sama projekcja na ekran samochodu; Drive Deck jest zwykłą aplikacją Android Auto. Telefon działa bez niego. |
| Shizuku | **Opcjonalnie** | Uruchamianie aplikacji z telefonu na ekranie auta, nadawanie uprawnień jednym przyciskiem, oznaczenie instalacji jako ze Sklepu Play. Bez Shizuku działa tryb zastępczy: wybrana aplikacja otwiera się na telefonie, a cały ekran telefonu jest odbijany w aucie (MediaProjection, zgoda na telefonie raz na połączenie z autem; uprawnienie „wyświetlanie nad innymi aplikacjami” utrzymuje włączony ekran; dotyk przez usługę ułatwień dostępu Drive Deck) |
| Open-Meteo (usługa sieciowa) | Opcjonalnie | Pogoda; bez sieci tapeta pokazuje „brak danych” |

## 4. Czego Drive Deck nie używa

| Program | Kod w APK | Potrzebny | Uwagi |
| --- | --- | --- | --- |
| AA Anything | nie | nie | Dawniej rozważany sposób wyświetlania; zbędny, bo Drive Deck sam jest aplikacją Android Auto |
| AnyAuto | nie | nie | Żadnego kodu ani zasobów. Podobny pomysł (aplikacje telefonu w aucie przez Shizuku) zrealizowano od zera |
| AA Suite | nie | nie | Nie używany |
| „Unknown Auto” lub podobne narzędzia | nie | nie | „Nieznane źródła” w instrukcji to opcja w ustawieniach dewelopera samego Android Auto; zamiast zewnętrznych narzędzi Drive Deck ma własną opcję przez Shizuku |
