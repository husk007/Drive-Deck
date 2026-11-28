# Środowisko wykonawcze fabryki tapet — rozdzielenie odpowiedzialności

Aktualizacja 28.11.2026. Właściciel publikacji: jeden koordynator harmonogramu na main. Zakres 610 rekordów bez zmian. Ten dokument nie ustanawia nowych etapów odbioru i nie dodaje zewnętrznych usług płatnych.

## Diagnoza potwierdzona

Na wejściowym HEAD a29449cca27a6085b4010b22d0b836848092b3fb brak aktywnej dzierżawy; 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO, REF 49/49, BASE 0/49, pełne QA 0/49, shared 13/22 DONE. Zależności formalnie spełnione: 56 (18 BASE REWORK, 31 BASE TODO, 7 SHARED REWORK). Formalnie gotowy nie oznacza wykonalny. W tym przebiegu ponowne git ls-remote zakończyło się Could not resolve host: github.com; złącze GitHub pozwala odczytywać i publikować tekstowe dokumenty. Raport [Hiellego](audit/2026-11-27/p0-hiellego-corrective-master-preflight.json) potwierdza jedno wywołanie ImageGen nie rozpoczęte, bez bajtów; przyczyna nieustalona. Raport [native runner](audit/2026-11-27/p0-recovered-weather-qa-runner.json): workflow failure, zero zarejestrowanych kroków i artefaktów, logi 404. Nie nazywamy tego błędem Pillow ani Gradle bez dowodu. [Odzyskane archiwa](audit/2026-11-27/p0-release-archive-recovery.json) są istniejącym źródłem fixtures, a nie automatycznym dowodem pełnego readback ani zatwierdzeniem.

## Cztery niezależne tory (nie cztery równoległe procesy zapisujące main)

1. **Art / REF+BASE:** odczyt wybranej fotografii i inwentaryzacji, poprawny art brief, ImageGen wyłącznie dla potrzebnej ilustracji/korekty z możliwością uzyskania oryginalnego PNG. Hiellego, kościół, Mazury to ważne korekty, ale pozostałe REF DONE mogą niezależnie wejść do produkcji BASE. 31 BASE TODO nie wymaga zaakceptowania Hiellego. Gdy generator niedostępny, korzystaj z autoryzowanego poprawionego mastera, jeśli taki rzeczywiście istnieje; nie udawaj realistycznej sztuki procedurą.
2. **Native export:** Python/Pillow/pełny checkout, deterministyczne maski, lokalne przesłony, alfy, rejestracja, pakiety. Testy narzędziowe na syntetycznych próbkach tylko sprawdzają narzędzia. Prawdziwy eksport wymaga istniejących oryginałów. Obowiązkowo audit_assets.py, odpowiedni optimize_png_idat.py, pełny odczyt po publikacji i hashlib.
3. **QA:** kompozyty z rzeczywistych warstw i warunki wizualne; niezależne shared na rzeczywistych fixtures jako REVIEW, nie zaliczenie shared QA. Akceptacja shared pogody może użyć dowolnej zaakceptowanej, odpowiedniej sceny z prawdziwymi lokalnymi DEPTH, nie tylko Hiellego, jeśli spełnia istniejące kryteria. Nie usuwaj istniejących zależności. Nie powtarzaj starych wariantów. Gdy pojawi się nowe wejście, zapisz dowód i warunek wznowienia dla konkretnego ID.
4. **Kod i integracja:** M0 oddzielnie (CI, APK, prosty odtwarzacz PNG). Praca techniczna nie musi czekać na wszystkie grafiki; nie zwiększa liczby DONE materiałów. Ten harmonogram może dostarczyć narzędzia eksportu i fixtures, nie wdraża sam GPS, pogody API, astronomii ani Android Auto.

## Preflight bez kosztownej powtórki

Odczytaj HEAD i BACKLOG, odtwórz przerwaną pracę, sprawdź aktywną dzierżawę, 610 ID i graf zależności. Zbierz **rzeczywiste** możliwości: oglądanie referencji, generator z dostępem do natywnych bajtów, autoryzowany odczyt/zapis pełnych plików i SHA-256 z ponownego odczytu, Python/Pillow/kompozytor. Nie testuj dostępności ImageGen nieużywaną generacją. Jeden krótki preflight transportu na środowisko/przebieg jest dopuszczalny; nie powtarzaj starych wielkich pobrań i workflow bez zmiany wejścia. Narzędzia planowania nie wywołują generatora, nie nadają DONE i nie pozyskują uprawnień.

W checkout wykonaj read-only:
```sh
python3 scripts/wallpapers/select_work.py --root .
```
Z podanymi wyłącznie rzeczywiście potwierdzonymi możliwościami, np. --capability reference --capability native_io --capability compose. --capability imagegen tylko z potwierdzonym dostępem do wynikowych bajtów. --master 'SCENE:BASE=opis dowodu i hash' dopuszcza eksport istniejącego mastera bez generatora. --changed 'TASK_ID=link i nowe konkretne wejście' wznawia ocenę istniejącej blokady; --input 'TASK_ID=sprawdzone wejścia i metoda' deklaruje, że wykonawca sprawdził właściwy komplet wejść dla danego etapu shared/warstwy. To wskazówki planowania, nie walidacja prawdziwości dowodu. Operator sprawdza dowody i warunki wznowienia, rezerwuje wybrany pakiet, nie wykonuje całej listy.

Wybieraj między torami, najpierw użyteczny niezależny pakiet, następnie queue_order wśród faktycznie wykonalnych zadań. Nieznane możliwości = brak potwierdzenia, nie automatyczny sukces. Przy gotowych wejściach 2–4 sceny lub konkretny pilot; po trzech powrotach bez zmiany warunku blokada pozostaje w kwarantannie. Zależności DONE/N_A i pełna ocena pozostają. Jeżeli nie ma żadnego możliwego działania, po sprawdzeniu nie zmieniaj BACKLOG ani RUNS dla samego heartbeat, nie publikuj powtarzającego się raportu. Zgłoś tylko nową przyczynę, odzyskany dostęp albo realny wynik. Nie wyłączaj harmonogramu z powodu przejściowego problemu.

## Ścieżka natywna — autoryzowany komputer / Termux

Preferowane niezależne środowisko: Linux z Git, Python 3, Pillow i GitHub CLI, pełny dostęp do repozytorium i archiwów. Na telefonie Termux może być stanowiskiem eksportu, ale nie generatorem artystycznym. Warunki: sieć, miejsce na dysku, właściciel zalogowany do GitHub. Nie umieszczaj tokenów w plikach/raportach i nie wysyłaj ich do czatu. Jeżeli środowisko wymaga logowania, zrób to samodzielnie na urządzeniu zgodnie z oficjalnym procesem. Przykład przygotowania, nie potwierdzenie wykonania:
```sh
pkg update
pkg install git gh python python-pillow
gh auth status -h github.com
# Gdy nie zalogowano: gh auth login (interaktywnie, przez wlasciciela)
gh repo clone husk007/AA-launcher-
cd AA-launcher-
git switch main
git pull --ff-only
git rev-parse HEAD
python3 scripts/wallpapers/select_work.py --root .
python3 scripts/wallpapers/audit_assets.py --root . --output /tmp/wallpaper-audit.json
```
W Termux ścieżka /tmp może nie istnieć; w takim razie użyć "$TMPDIR/wallpaper-audit.json". Pełny odczyt/zapis i porównanie hashów wymagają rzeczywistych plików, nie samej instalacji. Używać wyłącznie zakresu dostępu nadanego przez właściciela. W osobnym terminalu roboczym i bez aktywnego innego publikującego zachować snapshot HEAD i sprawdzić wszystkie źródła. Nie wykonywać force push. Dla istniejącego odzyskanego QA jest gotowy skrypt scripts/wallpapers/termux_native_weather_qa.py, który wymaga git/gh/Pillow, klonuje main do katalogu roboczego, uruchamia build_recovered_weather_qa.py, waliduje 10 kompozytów/arkusz/raport, tworzy oddzielną gałąź i PR jako **fixture** i ponownie odczytuje bajty. Nie aktualizuje statusów produkcji. Nie uruchamiać go ponownie na identycznych plikach jeśli gałąź lub dowód istnieją; koordynator weryfikuje PR przed ewentualnym włączeniem. Ścieżka PR stanowi jawny handoff, wyłącznie koordynator publikuje kanoniczne main. Nie uruchomiono tej procedury w tym przebiegu.

Można użyć autoryzowanego GitHub Actions runnera, ale dopiero po potwierdzonym wykonaniu kroków i czytelnych logach/artefaktach. Stary recovered-weather-native-qa nie będzie automatycznie ponawiany. Dla handoff ZIP pobierz pełne bajty przez dozwolone narzędzie, sprawdź SHA-256, manifest, bezpieczne ścieżki, PNG i archiwum, a nie sam digest z metadanych Release. Nie przenoś kandydatów do runtime.

## Kryteria i dowody

Zapisuj źródłowy commit, źródła i prawa, prompt/metodę, hash mastera, rzeczywiste wymiary i alfy, kompozyt, wynik narzędziowy i ocenę wizualną, pełny SHA-256 i rozmiar po zdalnym odczycie, końcowy status. Liczniki wyłącznie z BACKLOG. Odbiór techniczny nie zalicza miejsca, odbiór sceny nie zalicza działania APK. Stany środowiska nie zmieniają REWORK istniejącej znanej wady; BLOCKED oznacza brak niezbędnego wejścia. Plan pracy nie jest dowodem produkcji.

Mierniki po realnej zmianie: liczba ukończonych BASE, pełnych QA i shared QA, generacje użyte/odrzucone, czas do kompozytu, próby tej samej wady i pełny odczyt. Pierwsze oczekiwane realne wyniki: działająca ścieżka natywnego odczytu/zapisu, co najmniej jeden nowy rzeczywisty master i jego neutralne złożenie, pierwsze zaakceptowane BASE; potem pełny pilot. Nie zakładaj tempa, dopóki nie zmierzono tych operacji.
