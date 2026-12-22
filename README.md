# AA Launcher / DriveDeck

**Transport grafik 29.11.2026:** [lokalny agent Termux](docs/wallpapers/LOCAL-HANDOFF.md). Pobieraj tylko pozytywnie ocenione oryginały do Download/DriveDeck. Bez rclone i lokalnego Git. Agent weryfikuje i publikuje kandydatów na osobnej gałęzi; odbiór jakościowy autonomiczny.

**Produkcja 29.11.2026:** [autonomiczny odbiór i Termux handoff](docs/wallpapers/TERMUX-HANDOFF.md), [importer](scripts/wallpapers/DriveDeck-Termux-intake.py), [rejestr](docs/wallpapers/HANDOFF.json). Telefon: $HOME/repos/DriveDeck, globalny Python/Pillow/gh, bez lokalnego Git. Właściciel nie musi zatwierdzać pojedynczych grafik; koordynator rozstrzyga jakość. Pełny odbiór materiałów odrębny od eksperymentalnego runtime WebP.

Prywatny projekt eksperymentalnego pulpitu samochodowego na Androida dla testów z Android Auto w Toyocie Corolli E210 (2019).

## Uruchom i przetestuj

- [Pochodzenie kodu i zależności](docs/ORIGIN.md): co pochodzi z Open Car Project, co jest nasze, czego aplikacja potrzebuje.

- [Instalacja, Android Auto, Shizuku i lista testów](docs/app/TESTING.md).
- Lokalny build jednym poleceniem: `scripts/build_apk.sh` (wynik `build/drivedeck-debug.apk` + SHA-256, zawsze ten sam podpis DriveDeck).
- Tapety w APK: `python3 scripts/build_runtime_wallpapers.py` składa warstwy z `assets/wallpapers` do `overlay/app/src/main/assets/drivedeck` (`--check` sprawdza, czy źródła się nie zmieniły).

## Dokumentacja produktu i produkcji

- [Szczegółowa specyfikacja produktu i architektury](docs/PRODUCT-SPEC.md) — funkcje, ekrany, źródła materiałów, aplikacje zewnętrzne, renderer, bezpieczeństwo, integracje i testy.
- [Kontrakty implementacyjne i plan testów](docs/IMPLEMENTATION-CONTRACT.md) — źródła danych, aplikacje, renderer, scenariusze odbioru.
- [Pełny katalog 49 lokalizacji i 22 shared](docs/wallpapers/CATALOG.md) — wykaz motywów i statusów.
- [Równoległy plan produkcji tapet](docs/wallpapers/PRODUCTION-PLAN.md) i [środowisko wykonawcze](docs/wallpapers/EXECUTION-ENVIRONMENT.md) — niezależny katalog BASE, pilot, eksport i QA, bez zmiany kryteriów 610 rekordów.
- [ROADMAP](ROADMAP.md) · [Kontrakt materiałów](docs/LAYERED-WALLPAPERS.md) · [Backlog](docs/wallpapers/BACKLOG.json).

## Stan prac

- **Baza:** [Open Car Project](https://github.com/maldos23/open-car-project), Apache License 2.0. Build pobiera bazę w ustalonej wersji i nakłada nasze zmiany. Oryginalny kod nie jest skopiowany do tego repozytorium.
- **Własne dodatki:** aplikacja **Android Auto** (Car App Library, kategoria nawigacja, deklaracja w manifeście): na ekranie auta tapeta, zegar, data i pogoda oraz siatka aplikacji wybranych w telefonie, uruchamianych na ekranie auta przez **Shizuku**. Do tego konfiguracja uprawnień przez Shizuku i opcjonalna instalacja z oznaczeniem Sklepu Play. **18 tapet graficznych** z wygenerowanych warstw (10 miast, 7 regionów, Żyrardów w 4 porach roku) reagujących na lokalizację, porę dnia (wysokość Słońca), pogodę oraz prawdziwe położenie i fazę Księżyca (efemeryda offline); poza nimi krajobraz wektorowy. Pełny język polski (także w wyborze języka). Pogoda Open-Meteo ze stanem aktualności (brak danych ≠ słońce), ręczny wybór sceny, tryb demo, diagnostyka, stały podpis APK. Aktualizacje z GitHub upstream są wyłączone.
- **Dostępność:** APK `pl.drivedeck.launcher` działa jako launcher na telefonie i jako aplikacja Android Auto. Spoza Sklepu Play pokazuje się po włączeniu „Nieznanych źródeł” w ustawieniach dewelopera Android Auto (szczegóły w instrukcji).
- **Weryfikacja (28.11.2026):** build z przypiętym upstream zakończony sukcesem: `testDebugUnitTest` (160 testów, 0 błędów) i `assembleDebug`. Podgląd telefonu i ekranu auta z Robolectric: [docs/app/preview-painted-and-car.jpg](docs/app/preview-painted-and-car.jpg). Brak jeszcze testu na telefonie, z Shizuku i w samochodzie.

## Budowanie na GitHubie

Otwórz zakładkę **Actions → Build DriveDeck APK → Run workflow** (dowolna gałąź; push zmian w `overlay/` uruchamia build automatycznie). Po udanym zakończeniu pobierz artefakt `drivedeck-debug-apk` (APK + `.sha256`) ze szczegółów uruchomienia.

Workflow pobiera commit `8551c3406f597ed87b4b93517a564bfa59bb7aad` repozytorium Open Car Project, kopiuje `overlay/`, uruchamia `scripts/apply_overlay.py`, kompiluje kod i wykonuje testy jednostkowe.

Możliwe jest też zbudowanie lokalne (Python 3, JDK 21, Android SDK z `platforms;android-37.0` i `build-tools;37.0.0`):

```sh
export ANDROID_HOME=~/Android/Sdk
scripts/build_apk.sh
```

## Ekran Corolli

Toyota potwierdza dla Corolli E210 z 2019 r. przekątną ekranu **8 cali**, lecz nie mamy wiarygodnej rozdzielczości pikselowej konkretnej jednostki. Dlatego DriveDeck nie zakłada wartości 800×480 czy 1280×720. Wallpaper korzysta z rzeczywistych rozmiarów Canvas, a testy uwzględniają różne rozdzielczości i DPI. Po uruchomieniu rozmiar okna zostanie zapisany w logcat jako `DriveDeck/Viewport`. Zobacz [procedurę testu](docs/TOYOTA-DISPLAY.md).

## Bezpieczeństwo i licencje

DriveDeck jest aplikacją działającą w Android Auto, a nie jego zamiennikiem; testy w aucie wykonuj na postoju. Ekran telefonu pochodzi z [Open Car Project](https://github.com/maldos23/open-car-project) (Apache 2.0); zmienione pliki i biblioteki wymienia [NOTICE](NOTICE). Pełny opis, co jest cudze, co nasze i od czego zależy działanie: [docs/ORIGIN.md](docs/ORIGIN.md). W działaniu DriveDeck potrzebuje tylko Android Auto (w aucie) i opcjonalnie Shizuku; nie używa kodu ani aplikacji AA Anything, AnyAuto, AA Suite ani innych narzędzi do „nieznanych źródeł”.

---

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/husk/husk-lockup-light.svg">
  <img src="brand/husk/husk-lockup-dark.svg" alt="huSk" width="120">
</picture>

Zrobione przez **huSk** · ekran telefonu oparty na Open Car Project (Apache 2.0)
