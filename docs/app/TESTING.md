# DriveDeck: instalacja, Android Auto i testy

Stan na 28.11.2026. Dotyczy APK `pl.drivedeck.launcher` zbudowanego z przypiętego Open Car Project
`8551c3406f597ed87b4b93517a564bfa59bb7aad` i overlayu z tego repozytorium. Testy w samochodzie wykonuj wyłącznie na postoju.

![Tapety graficzne na telefonie i ekran Android Auto](preview-painted-and-car.jpg)

Podgląd pochodzi z Robolectric na JVM, a nie z telefonu. Ustawienia: [preview-settings.jpg](preview-settings.jpg).

## Co jest w tej wersji

| Funkcja | Stan |
| --- | --- |
| **Aplikacja Android Auto** | Manifest deklaruje DriveDeck jako aplikację Android Auto: `com.google.android.gms.car.application` → `automotive_app_desc.xml` oraz usługę `CarAppService` w kategorii **NAVIGATION**. Tylko ta kategoria daje pełną powierzchnię do rysowania. Nie trzeba AA Anything. |
| Ekran DriveDeck w aucie | Tapeta (ta sama co w telefonie), duży zegar, data, pogoda z jej stanem, nazwa miejsca, plakietka DEMO. Przycisk **Aplikacje** w pasku akcji |
| Aplikacje z telefonu w aucie | Wybierasz je w telefonie (Ustawienia → Android Auto → Aplikacje na ekranie auta). W aucie: siatka ikon. Po dotknięciu aplikacja uruchamia się na wirtualnym ekranie rysowanym w oknie Android Auto, przez **Shizuku**. Dotyk przekazywany jest jako tap; przewijanie działa w trybie przesuwania (ikona dłoni) |
| Shizuku | Status i nadanie zgody, przycisk „Nadaj uprawnienia DriveDeck” (lokalizacja, stan telefonu, powiadomienia, dostęp do powiadomień, wyświetlanie nad aplikacjami, bez optymalizacji baterii) oraz opcjonalnie „Pokaż w Android Auto bez Nieznanych źródeł” |
| **Tapety graficzne** | 18 scen z wygenerowanych warstw: Żyrardów (Hiellego w 4 porach roku, kościół), Warszawa, Kraków, Gdańsk, Gdynia, Wrocław, Poznań, Łódź, Katowice, Szczecin, Bałtyk, Kaszuby, Mazury, Jura, Tatry, Bieszczady, Roztocze. Niebo ma 4 wersje (świt, dzień, zmierzch, noc). Pogoda i pora dnia zmieniają oświetlenie sceny. Pozostałe miejsca mają krajobraz wektorowy. Przełącznik „Tapety graficzne” |
| **Podpis** | Każdy build (lokalny i z CI) podpisany tym samym kluczem DriveDeck, więc kolejne wersje instalują się na poprzednie bez odinstalowania |
| Poprzednie funkcje | Pogoda Open-Meteo ze stanem aktualności, ręczna scena, tryb demo, diagnostyka, pulpit Open Car Project |

Czego nie ma: dźwięku z aplikacji wyświetlanych w aucie (idzie jak zwykle z telefonu przez Android Auto), klawiatury w aucie, lewego panelu ze specyfikacji, efemerydy Słońca i Księżyca.

## 1. Instalacja

**Ważne przy pierwszej instalacji tej wersji:** jeśli masz już DriveDeck z poprzedniego pliku (inny podpis), najpierw go odinstaluj. Później aktualizacje instalują się już bez tego.

- Plik: `build/drivedeck-debug.apk` z `scripts/build_apk.sh` albo artefakt `drivedeck-debug-apk` z GitHub Actions.
- Przez ADB: `adb install -r drivedeck-debug.apk`. Bez komputera: otwórz APK w Menedżerze plików i zezwól na instalację.

## 2. Android Auto: żeby DriveDeck pojawił się w aucie

Android Auto pokazuje bez dodatkowych kroków tylko aplikacje zainstalowane ze Sklepu Play. Dla DriveDeck wybierz **jedną** z dróg:

**A. „Nieznane źródła” w Android Auto (zalecane, oficjalna opcja dewelopera)**
1. Telefon: w ustawieniach systemu wyszukaj **Android Auto** (na Xiaomi zwykle: Połączenie i udostępnianie → Android Auto). Z DriveDeck: Ustawienia → Android Auto → „Ustawienia Android Auto” otwiera informacje o aplikacji, a stamtąd „Dodatkowe ustawienia w aplikacji”.
2. Przewiń na dół i dotknij **Wersja** 10 razy, potwierdź tryb dewelopera.
3. Menu ⋮ → **Ustawienia dewelopera** → włącz **Nieznane źródła**.
4. Odłącz i podłącz telefon do auta. Jeśli ikony nie ma: Android Auto → Dostosuj program uruchamiający → zaznacz DriveDeck.

**B. Przez Shizuku: „Pokaż w Android Auto bez Nieznanych źródeł”**
Przycisk instaluje ponownie ten sam APK, zapisując Sklep Play jako źródło instalacji. DriveDeck się zamknie, a ustawienia zostaną. To obejście filtru Android Auto na Twoim telefonie. Działa na wielu wersjach, ale Google może je zablokować w aktualizacji. Jeśli A działa, B nie jest potrzebne.

## 3. Shizuku (dla aplikacji z telefonu na ekranie auta)

1. Zainstaluj **Shizuku** (Sklep Play: „Shizuku”, autor RikkaApps).
2. Uruchom je przez **debugowanie bezprzewodowe**: Shizuku → „Parowanie”, w opcjach programisty włącz Debugowanie bezprzewodowe i wpisz kod parowania z powiadomienia. Na Xiaomi włącz też „Debugowanie USB (ustawienia zabezpieczeń)”. Po restarcie telefonu Shizuku trzeba uruchomić ponownie.
3. DriveDeck → Ustawienia → **Shizuku** → „Zezwól”. Status zmieni się na „Shizuku połączone”.
4. „Nadaj uprawnienia DriveDeck”: wynik w formie „Gotowe: udane kroki X z 8”. Niektóre kroki mogą się nie udać na danej wersji systemu, to nie jest błąd krytyczny.
5. „Aplikacje na ekranie auta” → **Wybierz**: zaznacz np. Spotify, YouTube Music, Waze. Kolejność zaznaczania to kolejność w aucie.

Jak to działa: Shizuku tworzy w procesie z prawami `adb shell` zaufany wirtualny ekran, który rysuje bezpośrednio w oknie DriveDeck w Android Auto. Wybrana aplikacja jest na nim uruchamiana (`am start --display`), a dotknięcia ekranu auta trafiają do niej (`input -d <ekran> tap`). Bez Shizuku auto pokazuje pulpit DriveDeck z tapetą, zegarem i pogodą.

## 4. Lista testów

| ID | Krok | Oczekiwany wynik |
| --- | --- | --- |
| DD-M0-01 | Instalacja i start na telefonie | Brak crasha, pulpit i dock |
| DD-ART-01 | Settings → Background → Krajobraz zależny od lokalizacji; scena ręczna „Kraków” | Malowane Sukiennice; diagnostyka: „Scena malowana” |
| DD-ART-02 | Demo: pora dnia Noc, pogoda Deszcz, potem Mgła | Scena przyciemniona, deszcz lub mgła na obrazie, plakietka DEMO |
| DD-ART-03 | Scena „Żyrardów – Hiellego”, pora roku Wiosna/Lato/Jesień/Zima | Inne korony drzew, zimą gołe pnie; budynki bez zmian |
| DD-ART-04 | Przełącznik „Tapety graficzne” wył. | Wraca krajobraz wektorowy |
| DD-SC-01 | Scena „Automatycznie”, zgoda na lokalizację | Miasto/region z lokalizacji; jeśli ma grafikę, to malowana |
| DD-AA-01 | Android Auto z „Nieznanymi źródłami” (lub B) | DriveDeck widoczny w menu aplikacji Android Auto |
| DD-AA-02 | Otwórz DriveDeck w aucie | Tapeta, zegar, data, pogoda, nazwa miejsca; przyciski hosta po prawej nie zasłaniają tekstu |
| DD-AA-03 | „Aplikacje” bez wybranych | Komunikat, jak wybrać aplikacje w telefonie |
| DD-AA-04 | Wybrane aplikacje, Shizuku **wyłączone**, dotknij ikonę | Komunikat o Shizuku, brak crasha |
| DD-AA-05 | Shizuku **gotowe**, dotknij np. Spotify | Spotify na ekranie auta, tap działa, „Wstecz” cofa w aplikacji, „Zamknij” wraca do siatki |
| DD-AA-06 | Przewijanie listy w aplikacji: ikona dłoni (pan) i przeciągnięcie | Lista się przewija (z opóźnieniem ok. 0,2–0,5 s) |
| DD-AA-07 | Logcat `DriveDeck/CarViewport` | Rzeczywista rozdzielczość i DPI ekranu Corolli |
| DD-SH-01 | „Nadaj uprawnienia DriveDeck” | „udane kroki X z 8”, pogoda i powiadomienia działają bez pytań |
| DD-UPD-01 | Zainstaluj kolejny build tej samej gałęzi | Instaluje się na poprzedni (ten sam podpis), ustawienia zostają |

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
- Klucz podpisu `signing/drivedeck-dev.jks` jest w repozytorium (hasło w `scripts/apply_overlay.py`). To klucz deweloperski do prywatnego projektu. Przy publikacji podpisuj kluczem z sekretów (`RELEASE_KEYSTORE_*`, obsługiwane przez build).
