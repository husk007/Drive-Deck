# AA Launcher / DriveDeck

Prywatny projekt eksperymentalnego pulpitu samochodowego na Androida dla testów z Android Auto w Toyocie Corolli E210 (2019).

## Dokumentacja produktu i produkcji

- [Szczegółowa specyfikacja produktu i architektury](docs/PRODUCT-SPEC.md) — funkcje, ekrany, źródła materiałów, aplikacje zewnętrzne, renderer, bezpieczeństwo, integracje i testy.
- [Kontrakty implementacyjne i plan testów](docs/IMPLEMENTATION-CONTRACT.md) — źródła danych, aplikacje, renderer, scenariusze odbioru.
- [Pełny katalog 49 lokalizacji i 22 shared](docs/wallpapers/CATALOG.md) — wykaz motywów i statusów.
- [Równoległy plan produkcji tapet](docs/wallpapers/PRODUCTION-PLAN.md) i [środowisko wykonawcze](docs/wallpapers/EXECUTION-ENVIRONMENT.md) — niezależny katalog BASE, pilot, eksport i QA, bez zmiany kryteriów 610 rekordów.
- [ROADMAP](ROADMAP.md) · [Kontrakt materiałów](docs/LAYERED-WALLPAPERS.md) · [Backlog](docs/wallpapers/BACKLOG.json).

## Stan prac

- **Baza:** [Open Car Project](https://github.com/maldos23/open-car-project), Apache License 2.0. GitHub Actions pobiera bazę w ustalonej wersji i nakłada nasze zmiany. Oryginalny kod nie jest jeszcze skopiowany do tego repozytorium.
- **Własne dodatki:** rozpoznawanie wybranych miast i regionów Polski, lokalne krajobrazy wektorowe, reakcja na porę dnia, automatyczne skalowanie do rzeczywistego rozmiaru okna.
- **Dostępne tryby:** po nałożeniu zmian w ustawieniach tapety pojawia się nowy tryb „Krajobraz zależny od lokalizacji”.
- **Dostępność:** APK będzie widoczne w standardowym selektorze aplikacji. Nie zapewnia to automatycznie działania przez AA Anything.
- **Weryfikacja:** brak jeszcze potwierdzonego sukcesu kompilacji CI oraz testu w samochodzie.

## Budowanie na GitHubie

Otwórz zakładkę **Actions → Build DriveDeck APK → Run workflow**. Po udanym zakończeniu pobierz artefakt `drivedeck-debug-apk` ze szczegółów uruchomienia.

Workflow pobiera commit `8551c3406f597ed87b4b93517a564bfa59bb7aad` repozytorium Open Car Project, kopiuje `overlay/`, uruchamia `scripts/apply_overlay.py`, kompiluje kod i wykonuje testy jednostkowe.

Możliwe jest też zbudowanie lokalne (Python 3, JDK 21, Android SDK 37):

```sh
git clone https://github.com/maldos23/open-car-project.git upstream
cd upstream && git checkout 8551c3406f597ed87b4b93517a564bfa59bb7aad && cd ..
python3 scripts/apply_overlay.py upstream
cd upstream && ./gradlew testDebugUnitTest assembleDebug
```

## Ekran Corolli

Toyota potwierdza dla Corolli E210 z 2019 r. przekątną ekranu **8 cali**, lecz nie mamy wiarygodnej rozdzielczości pikselowej konkretnej jednostki. Dlatego DriveDeck nie zakłada wartości 800×480 czy 1280×720. Wallpaper korzysta z rzeczywistych rozmiarów Canvas, a testy uwzględniają różne rozdzielczości i DPI. Po uruchomieniu rozmiar okna zostanie zapisany w logcat jako `DriveDeck/Viewport`. Zobacz [procedurę testu](docs/TOYOTA-DISPLAY.md).

## Bezpieczeństwo i licencje

DriveDeck nie zastępuje oficjalnego Android Auto. AA Anything jest rozwiązaniem nieoficjalnym; testy wykonuj wyłącznie na postoju. Zachowujemy prawa autorów i warunki Apache-2.0 po pobraniu Open Car Project. Nie kopiujemy zamkniętego kodu AA Anything ani AA Suite.
