# Drive Deck

Pulpit samochodowy na Androida z własnym ekranem w **Android Auto**. Telefon dostaje launcher z żywą tapetą, a ekran auta: zegar, datę, pogodę i miejsce, powiadomienia, odtwarzaną muzykę, wskazówki nawigacji, lokalne aktualności i aplikacje z telefonu. Projekt powstał dla Toyoty Corolli E210 (2019), działa z każdym autem z Android Auto.

**[Pobierz najnowszą wersję (APK)](https://github.com/husk007/Drive-Deck/releases/latest)** · [husk-labs.com](https://husk-labs.com)

## Co potrafi

- **Ekran w aucie** na całą szerokość: duży zegar, data, pogoda i miejsce, jedna karta powiadomień, karta „Teraz gra” (okładka, tytuł, wykonawca, pauza), karta nawigacji z Map Google lub Waze, aktualności z okolicy. Przy podzielonym ekranie Android Auto układ mieści się w widocznej karcie.
- **Żywe tapety** z lokalizacji: malowane sceny polskich miast i regionów, pora dnia według wysokości Słońca, prawdziwa faza Księżyca, deszcz, śnieg i mgła z prognozy Open-Meteo. W święta (Boże Narodzenie, Sylwester, Walentynki, Wielkanoc, 11 listopada i inne) tapety okolicznościowe.
- **Aplikacje z telefonu na ekranie auta** przez Shizuku (bez Shizuku: odbicie ekranu telefonu).
- **Kolor akcentu** z ustawień launchera także w aucie.
- **Aktualizacje z aplikacji**: Ustawienia → Aktualizacje. Z działającym Shizuku nowa wersja instaluje się tak, że Android Auto dalej widzi Drive Deck.
- Pełny język polski.

## Instalacja

1. Pobierz `drive-deck-<wersja>.apk` z [wydań](https://github.com/husk007/Drive-Deck/releases/latest) i otwórz go na telefonie.
2. W Android Auto: Drive Deck pojawi się w menu auta po jednym z kroków opisanych w [instrukcji](docs/app/TESTING.md#2-android-auto-żeby-drive-deck-pojawił-się-w-aucie): przez Shizuku (zalecane) albo z włączonymi „Nieznanymi źródłami” w ustawieniach dewelopera Android Auto.
3. Kolejne wersje: Ustawienia → **Aktualizacje** → „Sprawdź aktualizacje”.

Każda wersja jest podpisana tym samym kluczem, więc instaluje się na poprzednią bez utraty ustawień. Korzystaj z aplikacji w aucie bezpiecznie; konfigurację i testy wykonuj na postoju.

## Dokumentacja

- [Instalacja, Android Auto, Shizuku i lista testów](docs/app/TESTING.md)
- [Pochodzenie kodu i zależności](docs/ORIGIN.md)
- [Specyfikacja produktu i architektury](docs/PRODUCT-SPEC.md) · [Kontrakty implementacyjne](docs/IMPLEMENTATION-CONTRACT.md) · [Ekran Corolli](docs/TOYOTA-DISPLAY.md)
- Tapety: [katalog scen](docs/wallpapers/CATALOG.md), [plan produkcji](docs/wallpapers/PRODUCTION-PLAN.md), [kontrakt materiałów](docs/LAYERED-WALLPAPERS.md), [roadmapa tapet](docs/WALLPAPER-ROADMAP.md), przekazywanie grafik z telefonu: [lokalny agent](docs/wallpapers/LOCAL-HANDOFF.md), [Termux](docs/wallpapers/TERMUX-HANDOFF.md)
- [ROADMAP](ROADMAP.md)

## Budowanie (dla autora)

Build pobiera [Open Car Project](https://github.com/maldos23/open-car-project) w przypiętej wersji `8551c3406f597ed87b4b93517a564bfa59bb7aad`, nakłada `overlay/` skryptem `scripts/apply_overlay.py`, uruchamia testy jednostkowe i składa APK.

- GitHub: **Actions → Build Drive Deck APK** (także automatycznie po zmianach w `overlay/`), artefakt `drive-deck-apk`.
- Lokalnie (Python 3, JDK 21, Android SDK z `platforms;android-37.0` i `build-tools;37.0.0`):

```sh
export ANDROID_HOME=~/Android/Sdk
scripts/build_apk.sh            # build/drive-deck-<wersja>.apk + SHA-256
```

Wersja aplikacji jest w pliku [VERSION](VERSION). Nowe wydanie: podnieś wersję, dopisz opis zmian w `docs/releases/<wersja>.md`, scal na `main` i uruchom **Actions → Release Drive Deck → Run workflow**. Workflow zbuduje APK, uruchomi testy i opublikuje wydanie `v<wersja>` z plikiem APK i sumą SHA-256; aplikacja znajdzie je w „Sprawdź aktualizacje”.

## Licencja

**Wszelkie prawa zastrzeżone.** Aplikację można bezpłatnie pobierać i instalować do użytku osobistego. Nie wolno wykorzystywać kodu ani materiałów z tego repozytorium bez pisemnej zgody autora. Szczegóły: [LICENSE](LICENSE).

Ekran telefonu pochodzi z [Open Car Project](https://github.com/maldos23/open-car-project) (Apache License 2.0); te części i biblioteki zachowują swoje licencje, opisane w [NOTICE](NOTICE) i [docs/ORIGIN.md](docs/ORIGIN.md). Pogoda: [Open-Meteo.com](https://open-meteo.com) (CC BY 4.0). Drive Deck nie jest produktem Google ani Toyoty.

---

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/husk/husk-lockup-light.svg">
  <img src="brand/husk/husk-lockup-dark.svg" alt="huSk" width="120">
</picture>

Zrobione przez **huSk**
