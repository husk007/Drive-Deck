# DriveDeck — instalacja i test na telefonie

Stan na 28.11.2026. Dotyczy debug APK `pl.drivedeck.launcher` zbudowanego z przypiętego Open Car Project
`8551c3406f597ed87b4b93517a564bfa59bb7aad` i overlayu z tego repozytorium. Testy w samochodzie wyłącznie na postoju.

## Co jest w tej wersji

| Funkcja | Stan |
| --- | --- |
| Pulpit Open Car Project (siatka modułów, dock, szuflada aplikacji, media, nawigacja z powiadomień, pogoda Open-Meteo, ustawienia) | z upstream, bez zmian |
| Tło „Krajobraz zależny od lokalizacji” (Settings → Background) | wektorowe sceny: 28 miast, 5 regionów, ogólna Polska |
| Ręczny wybór sceny | Settings → Background → regionalne → „Scena”; zapamiętany po restarcie |
| Pogoda na tapecie | z pogody pobieranej przez dock (Open-Meteo); gdy jej nie ma przez 20 min, tapeta pobiera ją sama. Status: aktualna ≤ 45 min, nieaktualna ≤ 6 h, potem „brak danych”. Brak danych = neutralne niebo, nigdy „słonecznie” |
| Pora dnia | ze wschodu/zachodu słońca z Open-Meteo; bez nich z zegara |
| Efekty | gwiazdy, Księżyc (faza przybliżona), słońce (położenie umowne), chmury, mżawka/deszcz/burza, śnieg, mgła, światła w oknach o zmierzchu i w nocy, ośnieżone szczyty zimą. Wszystko statyczne: bez animacji i błysków |
| Tryb testowy (demo) | ręczna pora dnia, pora roku, pogoda; ekran oznaczony **DEMO** |
| Diagnostyka | przełącznik: scena i jej źródło, pogoda i jej świeżość, pora dnia i roku na tapecie; logcat `DriveDeck/Scene` i `DriveDeck/Viewport` |
| Aktualizacje z GitHub upstream | wyłączone (upstream to inna aplikacja i inny podpis) |

Czego nie ma: warstw PNG z katalogu tapet (BASE 0/49), lewego panelu z PRODUCT-SPEC, potwierdzonej pracy z Android Auto / AA Anything.

Podgląd renderera (Robolectric, 1024×600, 1100×412, 800×480): [renderer-preview-2026-11-28.jpg](renderer-preview-2026-11-28.jpg).

## 1. Skąd wziąć APK

- **GitHub Actions:** Actions → *Build DriveDeck APK* → *Run workflow* (dowolna gałąź) albo push zmian w `overlay/`. Po zakończeniu pobierz artefakt `drivedeck-debug-apk` (zawiera APK i plik `.sha256`). Workflow uruchamia się teraz dla każdej gałęzi.
- **Lokalnie** (Linux/macOS, JDK 21, Android SDK z `platforms;android-37.0` i `build-tools;37.0.0`):

  ```sh
  export ANDROID_HOME=~/Android/Sdk
  scripts/build_apk.sh            # wynik: build/drivedeck-debug.apk + SHA-256
  ```

## 2. Instalacja na Xiaomi 13T Pro

1. Ustawienia → O telefonie → kilka razy „Wersja OS”, aby włączyć opcje programisty (tylko dla ADB).
2. **Przez ADB:** w opcjach programisty włącz „Debugowanie USB” i „Instaluj przez USB”, potem:

   ```sh
   adb install -r build/drivedeck-debug.apk
   ```

   **Bez komputera:** skopiuj APK na telefon, otwórz w Menedżerze plików i zezwól tej aplikacji na instalację z nieznanych źródeł.
3. Pakiet `pl.drivedeck.launcher` nie koliduje z oryginalnym Open Car Project. Ikona w szufladzie aplikacji: **AA Launcher (DriveDeck)**.
4. Nie musisz ustawiać DriveDeck jako domyślnego ekranu głównego. Można go uruchomić jak zwykłą aplikację. Jeśli system zapyta o domyślny Home, wybierz „tylko raz” albo swój dotychczasowy launcher.

## 3. Pierwsze uruchomienie

1. Zezwól na **lokalizację przybliżoną** (pogoda i dobór sceny). Odmowa jest dopuszczalna: wtedy scena ogólna lub ręczna.
2. Otwórz ustawienia (ikona zębatki w docku) → **Background** (ustawienia upstream są po angielsku) → **Krajobraz zależny od lokalizacji**.
3. Poniżej pojawi się sekcja **Tapeta DriveDeck**. Włącz **Diagnostyka na tapecie**: u góry ekranu zobaczysz scenę, źródło i stan pogody.

Teksty upstream są po angielsku (lub w języku wybranym w ustawieniach aplikacji), teksty DriveDeck po polsku przy polskim języku systemu.

## 4. Lista testów na dziś

Zaznacz wynik i dopisz uwagi (zrzut ekranu: Power + Ciszej).

| ID | Krok | Oczekiwany wynik |
| --- | --- | --- |
| DD-M0-01 | Instalacja i start | Brak crasha, widoczny pulpit i dock |
| DD-SC-01 | Diagnostyka włączona, scena „Automatycznie”, lokalizacja przyznana | Scena = Twoje miasto/region albo „Polska (domyślna)”; źródło „lokalizacja” |
| DD-SC-02 | Odbierz zgodę na lokalizację w ustawieniach systemu, wróć | Brak crasha; scena domyślna albo ręczna nadal działa |
| DD-SC-03 | Wybierz ręcznie „Żyrardów”, zamknij i otwórz aplikację | Scena nadal Żyrardów, źródło „ręcznie” |
| DD-WX-01 | Tryb samolotowy, odczekaj, otwórz Home | Pogoda „brak danych” lub „nieaktualna”, neutralne niebo (nie słońce) |
| DD-WX-02 | Demo pogody: kolejno Mżawka, Deszcz, Burza, Śnieg, Mgła | Wyraźnie różne obrazy; plakietka DEMO; brak błysków i animacji |
| DD-AST-01 | Demo pory dnia: Świt, Dzień, Zmierzch, Noc | Zmiana nieba; okna świecą o zmierzchu i w nocy; Księżyc tylko w nocy przy dobrej pogodzie |
| DD-LAYER-02 | Demo pory roku: 4 sezony na jednej scenie | Kadr bez zmian, zmienia się kolor terenu; zimą ośnieżone szczyty w górach |
| DD-MOTION-01 | „Wyłącz demo” | Plakietka DEMO znika, wraca stan automatyczny |
| DD-VP-02 | Obróć telefon / zmień rozmiar czcionki | Tapeta wypełnia ekran bez rozciągania, UI czytelne |
| DD-RES-01 | Zamknij aplikację z listy ostatnich, uruchom ponownie | Ustawienia sceny i demo zachowane |
| DD-CAR-01 | (na postoju) AA Anything → DriveDeck | Zapisz wynik: czy widać, czy dotyk działa, wymiary z logcat. Brak projekcji to też wynik |

## 5. Logi (opcjonalnie, przez ADB)

```sh
adb logcat -s DriveDeck/Scene DriveDeck/Viewport
```

`DriveDeck/Viewport` podaje rzeczywisty rozmiar okna w px i dp (ważne przy teście na ekranie Corolli). `DriveDeck/Scene` wypisuje każdą zmianę stanu tapety: scena, źródło, pora, sezon, pogoda, demo. Bez współrzędnych.

## 6. Znane ograniczenia tej wersji

- Pozycja słońca jest umowna, a faza Księżyca przybliżona (bez efemerydy). Sam Księżyc pokazuje się tylko w nocy.
- Pogoda dla tapety ma odbiór co ok. 15–20 min; stuknięcie w pogodę w docku wymusza odświeżenie.
- Granica miasta: zmiana sceny po dwóch zgodnych odczytach co minutę (histereza).
- Wszystkie funkcje upstream (kamera cofania, klimatyzacja CAN, hotspot, moduł mapy przez root ADB) są obecne, ale nie są zakresem DriveDeck i nie były testowane.
- Testy jednostkowe (144, w tym 10 nowych DriveDeck) i podgląd Robolectric nie potwierdzają działania na prawdziwym ekranie ani w samochodzie.
