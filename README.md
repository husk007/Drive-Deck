# AA Launcher / DriveDeck

Prywatny projekt eksperymentalnego pulpitu samochodowego na Androida dla testów z Android Auto w Toyocie Corolli E210 (2019).

## Uruchom i przetestuj

- [Instalacja APK i lista testów na telefonie](docs/app/TESTING.md) — co działa w tej wersji, jak zainstalować na Xiaomi, scenariusze testów i logi.
- Lokalny build jednym poleceniem: `scripts/build_apk.sh` (wynik `build/drivedeck-debug.apk` + SHA-256).

## Dokumentacja produktu i produkcji

- [Szczegółowa specyfikacja produktu i architektury](docs/PRODUCT-SPEC.md) — funkcje, ekrany, źródła materiałów, aplikacje zewnętrzne, renderer, bezpieczeństwo, integracje i testy.
- [Kontrakty implementacyjne i plan testów](docs/IMPLEMENTATION-CONTRACT.md) — źródła danych, aplikacje, renderer, scenariusze odbioru.
- [Pełny katalog 49 lokalizacji i 22 shared](docs/wallpapers/CATALOG.md) — wykaz motywów i statusów.
- [Równoległy plan produkcji tapet](docs/wallpapers/PRODUCTION-PLAN.md) i [środowisko wykonawcze](docs/wallpapers/EXECUTION-ENVIRONMENT.md) — niezależny katalog BASE, pilot, eksport i QA, bez zmiany kryteriów 610 rekordów.
- [ROADMAP](ROADMAP.md) · [Kontrakt materiałów](docs/LAYERED-WALLPAPERS.md) · [Backlog](docs/wallpapers/BACKLOG.json).

## Stan prac

- **Baza:** [Open Car Project](https://github.com/maldos23/open-car-project), Apache License 2.0. Build pobiera bazę w ustalonej wersji i nakłada nasze zmiany. Oryginalny kod nie jest skopiowany do tego repozytorium.
- **Własne dodatki:** tło „Krajobraz zależny od lokalizacji” (28 miast, 5 regionów, ogólna Polska), pora dnia ze wschodu/zachodu słońca, pora roku, pogoda Open-Meteo z jawnym statusem aktualności (brak danych ≠ słońce), statyczne efekty pogody, ręczny wybór sceny, tryb demo oznaczony na ekranie, diagnostyka, automatyczne skalowanie do rzeczywistego okna. Aktualizacje z GitHub upstream są wyłączone (inna aplikacja).
- **Dostępność:** APK `pl.drivedeck.launcher` jest widoczne w standardowym selektorze aplikacji. Nie zapewnia to automatycznie działania przez AA Anything.
- **Weryfikacja (28.11.2026):** lokalny build z przypiętym upstream zakończony sukcesem: `testDebugUnitTest` (144 testy, 0 błędów) i `assembleDebug`. Podgląd renderera: [docs/app/renderer-preview-2026-11-28.jpg](docs/app/renderer-preview-2026-11-28.jpg). Brak jeszcze testu na telefonie i w samochodzie.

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

DriveDeck nie zastępuje oficjalnego Android Auto. AA Anything jest rozwiązaniem nieoficjalnym; testy wykonuj wyłącznie na postoju. Zachowujemy prawa autorów i warunki Apache-2.0 po pobraniu Open Car Project. Nie kopiujemy zamkniętego kodu AA Anything ani AA Suite.
