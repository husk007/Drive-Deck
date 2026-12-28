# Środowisko wykonawcze fabryki tapet — rozdzielenie odpowiedzialności

## 29.11.2026 — podstawowy transport: ręczne pobranie + lokalny agent

Decyzja właściciela: po BLOCKED_FILE_REFERENCE dla wygenerowanych grafik Google Drive nie jest wymogiem produkcji. Nie ponawiaj tego samego nieudanego uploadu i nie obchodź ograniczenia. Użytkownik pobiera wyłącznie pozytywnie ocenione, faktycznie dostępne oryginały (najlepiej jeden ZIP na 1–4 mastery) i zapisuje je w /storage/emulated/0/Download/DriveDeck/. Agent DriveDeck-Agent-local.py monitoruje tylko ten folder, weryfikuje pozytywny wpis WAITING_UPLOAD z HANDOFF.json, pełne bajty i pochodzenie, zachowuje oryginał w $HOME/repos/DriveDeck/_lokalne/inbox/, uruchamia przypięty importer gh REST, otwiera draft PR i weryfikuje ponowny pełny odczyt. Nie potrzebuje rclone ani lokalnego Git. Użytkownik nie wykonuje ręcznej oceny, podziału, wysyłki ani akceptacji QA. Google Drive może nadal służyć do raportów, ale nie wymagać jego konfiguracji.

Format paczki, obowiązkowe pola rejestru, tryb pojedynczego obrazu i warunki odbioru opisuje [LOCAL-HANDOFF.md](LOCAL-HANDOFF.md). Jeżeli narzędzie nie udostępnia oryginału do pobrania, nie twórz fikcyjnych linków/ZIP ani WAITING_UPLOAD. Jeśli oryginał dostępny, ale nie da się utworzyć ZIP, podaj faktyczny plik obrazu i dokładną unikalną nazwę z rejestru; użytkownik zapisuje go bez konwersji. Oceniaj sam, nie wysyłaj odrzuconych plików. Nie blokuj produkcji innych gotowych BASE. Maks. 4 aktywne przekazania. Gdy limit zajęty, najpierw obsłuż nowe PR/QA, bez duplikatów. Nie dodawaj nowego zadania do 610.

Stan wejściowy 15f7ce90aedba4946b133010bf74758e33cdf152: 62 DONE / 29 REWORK / 1 REVIEW / 518 TODO; BASE 0/49, QA 0/49, shared 13/22. Formalnie gotowe: 56; Bydgoszcz pozostaje REWORK po odrzuceniu 4 generacji. Brak nowego odbioru graficznego w aktualizacji. Agent lokalnie sprawdzony: 19 testów PASS, w tym rzeczywisty historyczny odrzucony PNG wyłącznie jako fixture i symulowana publikacja/readback. Pierwszy rzeczywisty upload z telefonu pozostaje do weryfikacji. Nie zmieniaj kluczy, dev, Shizuku, workflow, runtime ani zakresu aplikacji.

W przypadku sprzeczności z wcześniejszymi opisami Google Drive/rclone lub ręcznego uruchamiania importera obowiązuje powyższa ścieżka lokalna. Pozostałe historyczne zasady QA i publikacji zachowano.

**Aktualizacja 29.11.2026:** nowa ścieżka importu Termux i autonomiczna ocena. Poniższe historyczne liczby opisują poprzedni przebieg; aktualny stan w BACKLOG i ROADMAP.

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

## Ścieżka natywna — Termux bez lokalnego Git

## Obowiązująca decyzja 29.11.2026: autonomiczna ocena i handoff

Stosuj [TERMUX-HANDOFF.md](TERMUX-HANDOFF.md), [HANDOFF.json](HANDOFF.json). Reguły tego uzupełnienia mają pierwszeństwo przed historycznymi instrukcjami transportu/oczekiwania na akceptację. Koordynator podejmuje decyzję sam po porównaniu realnej grafiki z referencją, stylem i kontraktem. **Nie proś właściciela o zgodę na zwykłą ocenę, wybór kandydata, odrzucenie lub DONE po spełnieniu QA.** REVIEW nie jest stanem oczekiwania na użytkownika. Przyjmij dobry master do następnej pracy (to jeszcze nie BASE DONE), odrzuć wadliwy i zapisz konkretną wadę oraz warunek poprawy, albo oznacz brak niezbędnego dowodu. Gdy komplet wymaganych wyjść i wszystkie kryteria spełnione, od razu DONE. Nie usuwaj historycznych plików i dowodów; odrzucone wyłącz z nowych paczek. Nie promuj istniejących eksperymentalnych WebP do produkcyjnego DONE tylko dlatego, że są w APK. Priorytet: rozpatrz nowe/oczekujące kandydatury z dostępnym dowodem, następnie nowa artystyczna praca. Nie zatrzymuj całego katalogu przez odrzucenie jednej sceny.

Tryb A: pełny transport i kompozytor dostępne — zwykły odbiór z pełnymi bajtami. Tryb B: DNS/transport niedostępny, ale generator zwraca rzeczywisty master możliwy do ręcznego przekazania — można go wykonać jako kandydat przed pełnym eksportem, bez zmiany definicji DONE. Oceniaj od razu to, co rzeczywiście widzisz; wyślij do importu tylko materiał uznany za wartościowy. Brak pliku/generatora nie jest wynikiem. Limit 4 aktywnych przekazań, oddzielny rejestr, odzyskanie dzierżawy, brak duplikatów. Termux bez lokalnego Git; projekt $HOME/repos/DriveDeck, globalny Python/Pillow/gh, _lokalne na pliki i logi, bezwzględne ścieżki, dev porzadek Drive Deck. Użytkownik może być potrzebny do zapisania pliku lub logowania, nie do QA. Nie zmieniaj dev, sekretów, kluczy, Shizuku, workflow ani innych projektów.



Aktualny importer BASE: [DriveDeck-Termux-intake.py](../../scripts/wallpapers/DriveDeck-Termux-intake.py). Probe weryfikuje pełny odczyt historycznego pliku; nie dowodzi zapisu. Upload rzeczywistego mastera przez gh REST tworzy osobny kandydat, draft PR i receipt z odczytu pełnych bajtów. Wszelkie decyzje o jakości podejmuje koordynator, nie importer i nie właściciel. Autoryzowany Linux/runner z pełnym checkoutem nadal możliwy poza telefonem, jeśli potwierdzono działanie. Starych wrapperów wymagających git clone nie uruchamiać na telefonie. Instrukcja i ograniczenia: TERMUX-HANDOFF.

## Kryteria i dowody

Zapisuj źródłowy commit, źródła i prawa, prompt/metodę, hash mastera, rzeczywiste wymiary i alfy, kompozyt, wynik narzędziowy i ocenę wizualną, pełny SHA-256 i rozmiar po zdalnym odczycie, końcowy status. Liczniki wyłącznie z BACKLOG. Odbiór techniczny nie zalicza miejsca, odbiór sceny nie zalicza działania APK. Stany środowiska nie zmieniają REWORK istniejącej znanej wady; BLOCKED oznacza brak niezbędnego wejścia. Plan pracy nie jest dowodem produkcji.

Mierniki po realnej zmianie: liczba ukończonych BASE, pełnych QA i shared QA, generacje użyte/odrzucone, czas do kompozytu, próby tej samej wady i pełny odczyt. Pierwsze oczekiwane realne wyniki: działająca ścieżka natywnego odczytu/zapisu, co najmniej jeden nowy rzeczywisty master i jego neutralne złożenie, pierwsze zaakceptowane BASE; potem pełny pilot. Nie zakładaj tempa, dopóki nie zmierzono tych operacji.
