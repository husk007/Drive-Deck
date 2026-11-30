# Produkcja biblioteki tapet — instrukcja wykonania

## 30.11.2026 — cztery lokalne sceny na początku kolejki

Decyzja właściciela: Wiskitki, Mszczonów, Grodzisk Mazowiecki i Skierniewice (miasta przy Żyrardowie, w których właściciel testuje aplikację) są generowane przed resztą kolejki. Zakres po decyzji: 49 scen assets-v1 (BACKLOG.json, 610 rekordów, bez zmian) + 4 sceny lokalne (BACKLOG-LOCAL.json, 48 rekordów: wiskitki-kosciol, mszczonow-kosciol, grodzisk-mazowiecki-kosciol, skierniewice-palac-prymasowski) = 53 sceny, 658 rekordów. Kolejka rozszerzenia: [BACKLOG-LOCAL.json](BACKLOG-LOCAL.json) — ten sam schemat i kontrakty wyjść co BACKLOG.json, ujemne queue_order. REF 4/4 DONE (Commons, obejrzane miniatury, licencje w reference.json); pierwsze wykonalne zadania to cztery BASE. `select_work.py` dołącza kolejkę automatycznie; agent Termux i importer obsługują ją od 30.11 (wymaga jednorazowej aktualizacji agenta na telefonie). Zadania lokalne zapisuj w BACKLOG-LOCAL.json, nie w BACKLOG.json.

## 29.11.2026 — produkcja iteracyjna i odzyskanie kandydatow

Decyzja wlasciciela: nie wymagamy idealnej fotografii na etapie mastera. Najpierw rozpoznawalne miejsce i atrakcyjny, czytelny kadr, pozniej miejscowe poprawki artystyczne, usuniecie tla i naprawa alfa, warstwy i odbior koncowy. Drobne roznice detali otoczenia, kolorystyki, perspektywy przed zamrozeniem kadru i liczby malych okien sa dopuszczalne, jesli nie zacieraja tozsamosci miejsca ani funkcji warstwy. Wady naprawialne nie sa powodem wyrzucenia calego obrazu. Zachowuj najlepsza wersje i porownuj wersje przed/po. Napraw istniejace pliki zamiast generowac od nowa, gdy to wykonalne.

Stan po migracji: 62 DONE, 28 REWORK, 1 REVIEW, 519 TODO; 49 scen / 610 rekordow. 4 niedostarczone BASE ponownie TODO, 19 istniejacych BASE REWORK do naprawy, 10 etapow warstw/shared QA do wznowienia zgodnie z zaleznosciami. 26 pozostalych BASE TODO bez dotychczasowego mastera. Zadnego nowego DONE.

Nowe zasady nadrzedne: [ITERATIVE-QA.md](ITERATIVE-QA.md). Rozdziel decyzje artystyczna (przydatny master do naprawy) od technicznego BASE DONE i pelnego QA. Polityka otwiera ponowna prace z konkretnym planem, ale nie uniewaznia usterek, zaleznosci ani wymogu faktycznych bajtow i kompozytow. Nie odrzucaj z powodu braku transportu. Podstawowy transport: LOCAL-HANDOFF.md, lokalny agent Termux; bez rclone i lokalnego Git. Nie wymieniaj gotowego runtime, dopoki poprawiona wersja nie jest sprawdzona.

## 29.11.2026 — podstawowy transport: ręczne pobranie + lokalny agent

Decyzja właściciela: po BLOCKED_FILE_REFERENCE dla wygenerowanych grafik Google Drive nie jest wymogiem produkcji. Nie ponawiaj tego samego nieudanego uploadu i nie obchodź ograniczenia. Użytkownik pobiera wyłącznie pozytywnie ocenione, faktycznie dostępne oryginały (najlepiej jeden ZIP na 1–4 mastery) i zapisuje je w /storage/emulated/0/Download/DriveDeck/. Agent DriveDeck-Agent-local.py monitoruje tylko ten folder, weryfikuje pozytywny wpis WAITING_UPLOAD z HANDOFF.json, pełne bajty i pochodzenie, zachowuje oryginał w $HOME/repos/DriveDeck/_lokalne/inbox/, uruchamia przypięty importer gh REST, otwiera draft PR i weryfikuje ponowny pełny odczyt. Nie potrzebuje rclone ani lokalnego Git. Użytkownik nie wykonuje ręcznej oceny, podziału, wysyłki ani akceptacji QA. Google Drive może nadal służyć do raportów, ale nie wymagać jego konfiguracji.

Format paczki, obowiązkowe pola rejestru, tryb pojedynczego obrazu i warunki odbioru opisuje [LOCAL-HANDOFF.md](LOCAL-HANDOFF.md). Jeżeli narzędzie nie udostępnia oryginału do pobrania, nie twórz fikcyjnych linków/ZIP ani WAITING_UPLOAD. Jeśli oryginał dostępny, ale nie da się utworzyć ZIP, podaj faktyczny plik obrazu i dokładną unikalną nazwę z rejestru; użytkownik zapisuje go bez konwersji. Oceniaj sam, nie wysyłaj odrzuconych plików. Nie blokuj produkcji innych gotowych BASE. Maks. 4 aktywne przekazania. Gdy limit zajęty, najpierw obsłuż nowe PR/QA, bez duplikatów. Nie dodawaj nowego zadania do 610.

Stan wejściowy 15f7ce90aedba4946b133010bf74758e33cdf152: 62 DONE / 29 REWORK / 1 REVIEW / 518 TODO; BASE 0/49, QA 0/49, shared 13/22. Formalnie gotowe: 56; Bydgoszcz pozostaje REWORK po odrzuceniu 4 generacji. Brak nowego odbioru graficznego w aktualizacji. Agent lokalnie sprawdzony: 19 testów PASS, w tym rzeczywisty historyczny odrzucony PNG wyłącznie jako fixture i symulowana publikacja/readback. Pierwszy rzeczywisty upload z telefonu pozostaje do weryfikacji. Nie zmieniaj kluczy, dev, Shizuku, workflow, runtime ani zakresu aplikacji.

W przypadku sprzeczności z wcześniejszymi opisami Google Drive/rclone lub ręcznego uruchamiania importera obowiązuje powyższa ścieżka lokalna. Pozostałe historyczne zasady QA i publikacji zachowano.

## Obowiązująca decyzja 29.11.2026: autonomiczna ocena i handoff

Stosuj [TERMUX-HANDOFF.md](TERMUX-HANDOFF.md), [HANDOFF.json](HANDOFF.json). Reguły tego uzupełnienia mają pierwszeństwo przed historycznymi instrukcjami transportu/oczekiwania na akceptację. Koordynator podejmuje decyzję sam po porównaniu realnej grafiki z referencją, stylem i kontraktem. **Nie proś właściciela o zgodę na zwykłą ocenę, wybór kandydata, odrzucenie lub DONE po spełnieniu QA.** REVIEW nie jest stanem oczekiwania na użytkownika. Przyjmij dobry master do następnej pracy (to jeszcze nie BASE DONE), odrzuć wadliwy i zapisz konkretną wadę oraz warunek poprawy, albo oznacz brak niezbędnego dowodu. Gdy komplet wymaganych wyjść i wszystkie kryteria spełnione, od razu DONE. Nie usuwaj historycznych plików i dowodów; odrzucone wyłącz z nowych paczek. Nie promuj istniejących eksperymentalnych WebP do produkcyjnego DONE tylko dlatego, że są w APK. Priorytet: rozpatrz nowe/oczekujące kandydatury z dostępnym dowodem, następnie nowa artystyczna praca. Nie zatrzymuj całego katalogu przez odrzucenie jednej sceny.

Tryb A: pełny transport i kompozytor dostępne — zwykły odbiór z pełnymi bajtami. Tryb B: DNS/transport niedostępny, ale generator zwraca rzeczywisty master możliwy do ręcznego przekazania — można go wykonać jako kandydat przed pełnym eksportem, bez zmiany definicji DONE. Oceniaj od razu to, co rzeczywiście widzisz; wyślij do importu tylko materiał uznany za wartościowy. Brak pliku/generatora nie jest wynikiem. Limit 4 aktywnych przekazań, oddzielny rejestr, odzyskanie dzierżawy, brak duplikatów. Termux bez lokalnego Git; projekt $HOME/repos/DriveDeck, globalny Python/Pillow/gh, _lokalne na pliki i logi, bezwzględne ścieżki, dev porzadek DriveDeck. Użytkownik może być potrzebny do zapisania pliku lub logowania, nie do QA. Nie zmieniaj dev, sekretów, kluczy, Shizuku, workflow ani innych projektów.

## Cel i granice

Realizuj zamknięty zakres `assets-v1`: **49 scen, 12 etapów na scenę i 22 zadania wspólne, łącznie 610 rekordów**. Przygotowuj rzeczywiste materiały, maski, metadane, podglądy i paczki zgodnie z [WALLPAPER-ROADMAP.md](../WALLPAPER-ROADMAP.md), [PRODUCTION-PLAN.md](PRODUCTION-PLAN.md) oraz [BACKLOG.json](BACKLOG.json). P2 i nowe warianty nie dochodzą do zakresu automatycznie.

**M0 CI/APK i prosty odtwarzacz PNG/manifestu rozpoczynają się równolegle z poprawą pilota.** Kod ma osobny plan i odbiór w [ROADMAP.md](../../ROADMAP.md); nie zwiększa 610 rekordów grafiki i nie wymaga ukończenia całej biblioteki. Późniejsze GPS, pogoda, astronomia i animacje mają własne etapy. Ten runbook określa produkcję i odbiór materiałów; plik PNG nie jest działającą animacją, a podgląd techniczny nie potwierdza uruchomienia aplikacji.

Ustalenia [AUDIT-2026-11-22.md](AUDIT-2026-11-22.md) muszą zostać uwzględnione przed ponownym odbiorem Hiellego. Fotografia Onet nr 1 potwierdziła orientację BASE; REVIEW dotyczy otwartej oceny wyposażenia/nasadzeń i kompletności porównania z referencją. DEPTH wymaga REWORK czterech niespójnych SHA-256 i niewystarczającej semantyki przesłon, w tym donic przed pniami. Dotychczasowe pliki wolno użyć w M0 tylko jako jawne materiały testowe (`fixtures`), ze wskazaniem źródła, wersji i ograniczeń. Nie nadaje to tym plikom produkcyjnego DONE.

## Źródła stanu

- Repozytorium: `husk007/AA-launcher-`, gałąź `main`.
- `BACKLOG.json`: zadania, zależności, oczekiwane wyniki, artefakty i statusy.
- `../WALLPAPER-ROADMAP.md`: aktualny zakres, kolejność i czytelny postęp.
- `PRODUCTION-PLAN.md` i `AUDIT-2026-11-22.md`: strategia oraz udokumentowane ustalenia kontroli.
- `../LAYERED-WALLPAPERS.md` i `OUTPUT-CONTRACTS.json`: wymagania formatów, warstw i wyników.
- `REFERENCES.md`, pliki `reference.json` i `camera.json`: rzeczywiste źródła, wybrany kadr i punkty kontrolne.
- `CANDIDATES.json`: wybrane kandydatury, pochodzenie i stan oceny; warianty zastąpione muszą być rozpoznawalne jako historyczne.
- `RUNS.md`: historia wykonania, prób, błędów i dowodów.
- `AUTOMATION.json`: identyfikator harmonogramu i jego zapisana konfiguracja.

Zawsze pobierz aktualny stan. Przetwarzaj JSON programowo i pokazuj wyłącznie wybrany pakiet, jego zależności oraz potrzebne dowody. Nie wypisuj całych 610 rekordów. Oczekiwana ścieżka nie oznacza istniejącego pliku; wcześniejszy wpis PASS nie zastępuje kontroli zakwestionowanej audytem. Starsze stwierdzenie specyfikacji o odłożeniu kodu dotyczy poprzedniej kolejności — aktualny plan dopuszcza równoległe M0, zachowując wymagania materiałów.

## Wybór pracy i wielkość pakietu

Od 28.11.2026 obowiązuje równoległy plan z [PRODUCTION-PLAN](PRODUCTION-PLAN.md). Nie czekaj na pełny odbiór pilota ani działające APK, aby rozpocząć REF+BASE innych istniejących scen. Każdy BASE nadal wymaga własnego obejrzanego kadru, stylu, neutralnego mastera, faktycznego kompozytu, pełnego readback i oceny. Nie ruszaj dalszych warstw danej sceny bez jej wymaganych zależności DONE/N_A. Katalog 49 scen nie jest automatycznie pełnym QA ani paczką runtime.

Rozdziel tory: art/REF+BASE, native export, QA/shared i osobny M0 kodu. [EXECUTION-ENVIRONMENT](EXECUTION-ENVIRONMENT.md) opisuje preflight, handoff i narzędzia. Nie ponawiaj znanego błędu bez zmiany wejścia. Formalnie gotowe ID odfiltruj przez potwierdzone możliwości (referencje, generator lub konkretny gotowy master, dostęp do pełnych bajtów, kompozytor). Read-only scripts/wallpapers/select_work.py wspiera wybór; nie zatwierdza dowodów. Priorytet Hiellego po odzyskaniu możliwości, następnie niezależne BASE lub eksport/QA z gotowych źródeł. queue_order rozstrzyga wybór wśród wykonalnych zadań.

Cel: 2–4 sceny lub domknięcie konkretnej bramki pilota; nie licz wywołań jako efektu. Brak generatora nie wyłącza deterministycznej pracy na istniejących materiałach. Shared może przejść własny odbiór na dowolnej właściwej zaakceptowanej scenie z udokumentowaną DEPTH i zgodnymi wejściami; fixture jedynie REVIEW. Jeżeli nie ma żadnej wykonalnej pracy, zakończ bez nowego commitu, bez fałszywego IN_PROGRESS i bez powielania raportu. Zgłoś nowy problem lub zmianę warunku, zachowaj harmonogram.

Niezależne analizy, generacje oraz kod można wykonywać równolegle, jeżeli nie zapisują tych samych plików. Kanoniczny stan i publikacja mają jednego właściciela dzierżawy; równoległość nie oznacza równoczesnego nadpisywania BACKLOG.

## Wczesna inwentaryzacja i wyłączenia

W REF obejrzyj wybrane źródło. Zapisz obecność budynków, drzew liściastych/iglastych, roślinności gruntu, wody, okien i lamp oraz ich położenie względem kamery. Potwierdź punkty rozpoznawcze i granice planowanego kadru. Sam temat promptu lub nazwa zabytku nie potwierdzają geometrii.

N_A wymaga powodu wynikającego z konkretnego kadru, wskazania źródła i kontroli wpływu na pozostałe warstwy. Gdy nie dotyczy tylko jeden wynik, zapisz `qa.output_waivers` i uzasadnienie w manifeście, pozostawiając wymagany etap. Nie dodawaj drzew, lamp, wody ani architektury na siłę. Brak wody nie wyłącza całego SURFACE; brak budynków nie wyłącza BASE. Pusta zimowa korona drzewa liściastego może być zamierzonym wynikiem, a nie potrzebą nowej generacji.

REF, BASE, DEPTH, PREVIEW i końcowe QA scen pozostają obowiązkowe. Końcowe QA scen i shared muszą mieć DONE; nie dopuszczają N_A. Wyłączenie nie jest wygenerowaną grafiką ani sposobem ukrycia brakującej pracy.

## Dobór narzędzia

| Rodzaj pracy | Sposób wykonania i dowód |
|---|---|
| Nowy realistyczny materiał lub edycja artystyczna | Imagegen zgodnie z aktualną instrukcją narzędzia, potwierdzonym stylem i referencją; odrębny prompt oraz pochodzenie danego materiału |
| Maska, rejestracja, rozdzielenie warstw według geometrii | Deterministyczny kod lub edytowalna maska wektorowa ze wskazanego źródła; zapis reguł, transformacji i wersji mastera |
| Podgląd, kontrolny kadr i porównanie | Złożenie faktycznych warstw; zapis kolejności, ustawień i użytych hashów; bez generowania nowej ilustracji udającej kompozyt |
| Kompresja i formatowanie wyników | Odtwarzalny eksport z oryginalnych bajtów; dla masterów bezstratny, z kontrolą alfy i porównaniem dekodowanych pikseli |
| Metadane, hashe, raporty i paczki | Programowo z rzeczywistych plików i wyników kontroli |

Oddzielny plik nie oznacza obowiązkowego wywołania imagegen. Nie wywołuj generatora tylko dla potwierdzenia jego dostępności przy eksporcie technicznym. Jeśli potrzebna jest rzeczywista nowa ilustracja, wykonaj osobne wywołanie dla materiału/wersji, zachowując przeznaczenie i wspólny kadr. Nie używaj miniaturek ani kontaktówki zamiast warstw produkcyjnych.

Nie zastępuj pełnego RGB/antyaliasingu małą paletą dla obejścia problemu transferu. Zachowaj źródło i rozwiąż odczyt/zapis binarny. Rejestracja musi ujawniać transformację; nie powiększaj materiału dla pozornej zgodności z rozdzielczością. Deterministyczny podział istniejącej grafiki nie naprawia błędnej architektury — taka wada wymaga właściwej korekty artystycznej i ponownej oceny referencji.

Nie przechodź samodzielnie na dodatkowo płatne zewnętrzne API ani nie oczekuj klucza od użytkownika. Brak narzędzia blokuje pracę, która go rzeczywiście wymaga; nie blokuje automatycznie wszystkich etapów technicznych.

## Jeden przebieg

1. **Odczytaj aktualny stan i dowody.** Sprawdź audyt, zależności wybranego pakietu, ostatnie próby i warunek zakończenia. Przed kosztowną generacją potwierdź dostęp do wymaganych referencji, pełnego mastera, kompozytora i sposobu trwałego zapisu. Zapisana konfiguracja harmonogramu nie jest dowodem powodzenia bieżącego przebiegu.
2. **Odzyskaj trwającą pracę.** Jeżeli poprzedni przebieg pozostawił IN_PROGRESS, sprawdź istniejące pliki. Dzierżawa ma `run_id`, czas UTC, `expires_at` i odnawiany heartbeat. Nie przejmuj jej tylko na podstawie zegara; sprawdź, czy poprzednia praca rzeczywiście ustała. Nie duplikuj długiego wywołania generatora.
3. **Wybierz i zapisz pakiet.** Ustal konkretne wyjścia, rodzaj narzędzia, kryterium oceny i następne działanie. Utrwal IN_PROGRESS oraz właściciela dzierżawy przed kosztowną pracą. Pakiet może dotyczyć samego pilota, innej sceny lub niezależnego technicznego eksportu, jeśli jest wykonalny.
4. **Wykonaj brakującą pracę.** Zachowaj pełne źródła, natywny kadr i pochodzenie. Użyj istniejącej kandydatury, jeśli można ją ocenić lub poprawić; nowa wersja wymaga konkretnego powodu. Nie generuj od nowa poprzednich materiałów tylko z powodu nowego przebiegu.
5. **Złóż podgląd po każdej warstwie.** Po każdym nowym lub zmienionym wyniku pokaż kompozycję z właściwym masterem i sąsiadami. Skontroluj skale, styki, prześwity, obwódki, właściwe zasłanianie oraz stan po wyłączeniu efektu. Dla pnia test obejmuje donicę/podłoże i odpowiednią przesłonę. Zapisz wskazaną wadę lub dowód PASS. Podgląd roboczy nie zalicza całego PREVIEW.
6. **Ogranicz poprawki.** Dla konkretnej wady wykonaj najwyżej dwie celowane próby korekty w przebiegu. Jeśli wada zostaje, zachowaj REWORK i zapisz, czego wymaga następna próba. Brak wejścia albo możliwości oceny jest przeszkodą do usunięcia, a nie powodem generowania kolejnych wariantów.
7. **Wykonaj kontrolę etapu.** Sprawdź wszystkie obowiązujące wyjścia i uzasadnione wyłączenia. Obejrzyj wynik oraz porównaj referencję, rejestrację i semantykę; kontrola techniczna nie zastępuje tych ocen. Nie odbieraj etapu, którego dowód wejściowy został zakwestionowany.
8. **Zapisz wybrany wynik i potwierdź bajty.** Kandydaci pozostają w `assets/wallpapers/candidates/`, przyjęte materiały w `scenes/<scene_id>/` albo `shared/`. Zachowaj wersję mastera i oznacz historyczne kandydatury. Wylicz SHA-256 z plików lokalnych, opublikuj, pobierz całe pliki z zapisanej rewizji i ponownie oblicz SHA-256 oraz rozmiar. Dopiero zgodny odczyt i komplet ocen pozwalają na DONE.
9. **Zaktualizuj stan i dziennik.** Używaj aktualnego HEAD, zapisu bez force i jednej dzierżawy publikacji. Przy konflikcie scal tylko własne zmiany, zachowując cudze ukończone wpisy. Zaktualizuj BACKLOG, CANDIDATES i sekcję PROGRESS w ROADMAP; szczegółową historię dopisz do RUNS, nie na początek roadmapy. Zapisz przyczyny blokad i zwolnij dzierżawę.
10. **Sprawdź integrację i zakończenie.** Przyjęty pakiet BASE lub kolejne warstwy kieruj do oddzielnego testu odtwarzacza, z jawnymi brakami sceny. Jeżeli w tym przebiegu nie uruchomiono aplikacji, zapisz „integracja niewykonana”, bez zaliczania M0/M1. Sprawdź warunek zamknięcia biblioteki i przekaż krótki wynik po polsku z dowodami, liczbami statusów oraz następną wykonalną pracą.

## Hash i zdalny odczyt

SHA-256 liczymy z rzeczywistych bajtów, np. `hashlib.sha256(Path(path).read_bytes()).hexdigest()`. Zapisz ścieżkę, trwały adres, rewizję, liczbę bajtów, media type, wymiary/kanały, czas weryfikacji, źródło, wersję mastera oraz prompt albo przepis eksportu.

Po publikacji pobierz pełny plik z docelowej rewizji, sprawdź jego rozmiar i ponownie oblicz hash przez hashlib. Zapisz wynik odczytu i porównania. Nie kopiuj oczekiwanego hasha jako wyniku pomiaru. Sam Git blob SHA-1, nazwa pliku, podgląd przeglądarkowy ani metadane złącza nie zastępują pełnego odczytu i SHA-256. Jeżeli pełnego readback nie można wykonać, nie deklaruj jego powodzenia i nie nadawaj DONE; zapisz konkretną przeszkodę.

Zerowa różnica złożenia warstw z masterem potwierdza tylko odtworzenie tego mastera. Nie dowodzi zgodności budynku z referencją, właściwych przesłon, stylu ani integracji w aplikacji. W raporcie podaj, co faktycznie porównano, i nie rozszerzaj wniosku na niesprawdzone własności.

## Kryteria DONE

Wszystkie muszą być spełnione:

- Każdy wymagany wynik istnieje trwale; wyłączenia są konkretne, uzasadnione i zapisane.
- Pełny zdalny odczyt, SHA-256 z bajtów i liczba bajtów są zgodne z manifestem; format, natywny kadr, kanały i profil zostały sprawdzone.
- Alfa została obejrzana na jasnym, ciemnym i kolorowym tle. Nie ma wmalowanego tła, szachownicy ani niezamierzonych obwódek.
- Źródło, kadr i rozpoznawalna geometria odpowiadają referencji, a styl ma potwierdzenie dla danej produkcji. Nie połączono odległych motywów.
- Warstwy pasują do właściwej wersji mastera. Okna, pnie, korony, prześwity i przesłony zostały sprawdzone w złożeniu; podział klasy pikseli nie jest wystarczającym testem głębi.
- Etap ma właściwe kontrole i dowody. Końcowe PREVIEW/QA zawierają rzeczywiste wymagane kompozycje, a nie nową ilustrację.
- Nie pozostała znana wada istotna dla kontraktu etapu ani zakwestionowany dowód zależności.

Odbiór pliku/etapu, końcowe QA sceny i odbiór integracji są rozdzielone. Brak testu w aplikacji nie może zostać opisany jako działający renderer. Test na fixtures nie zatwierdza ich do produkcji.

## Powtarzające się przeszkody

Nadaj przeszkodzie stabilny opis: konkretne brakujące wejście, odczyt, publikacja, metoda lub niezaliczona ocena. Licz powroty do tej samej przyczyny między przebiegami; zmiana nazwy wersji, formatu lub nowa generacja nie zeruje historii, jeśli przyczyna pozostała.

**Po trzech powrotach do tej samej przeszkody w tych samych warunkach przejdź do innego wykonalnego zadania.** Zapisz próby, przyczynę, warunek wznowienia i potrzebną zmianę. Brak dostępu/narzędzia oznacz BLOCKED; znaną wadę obrazu pozostaw REWORK z informacją, dlaczego kolejna próba jest wstrzymana. Następny powrót wymaga nowego wejścia, poprawionej metody albo odzyskanego dostępu, nie samego upływu godziny.

Nie myl limitu dwóch korekt w przebiegu z prawem do nieskończonego powtarzania tej samej pracy co godzinę. Jeśli inne zadanie jest wykonalne, kontynuuj je. Pusta kolejka przy istniejących brakach oznacza blokadę, nie zakończenie. O nowej przyczynie powiadom raz i nie powielaj identycznych komunikatów. Nie obchodź żądań połączenia, autoryzacji ani odrzuconych zatwierdzeń; chwilowy błąd nie jest powodem wyłączenia całej produkcji.

## Raportowanie i zakończenie

W RUNS zapisuj identyfikator, start/koniec, obsłużone zadania, rzeczywiste nowe i ponownie użyte pliki, generacje wykorzystane/odrzucone, wyniki kontroli, potwierdzenia readback, przyrost odebranych etapów, przeszkody i następne działanie. Liczniki statusów i QA scen wyliczaj z JSON. DONE i N_A pokazuj oddzielnie. Raportuj faktyczne wyniki; nie obiecuj tempa na podstawie częstotliwości harmonogramu. Nie wysyłaj wiadomości poza wynikiem zadania.

Zakres kończy się, gdy wszystkie 610 rekordów ma DONE albo uzasadnione N_A, wszystkie 49 scen i shared mają końcowe QA=DONE, a trwały katalog, raport i paczki zostały ponownie odczytane i sprawdzone. Nie może zostać nierozwiązana wymagana praca, niespójność hashów ani brak dowodu odbioru.

Wtedy zapisz `overall_status: COMPLETE`, datę i raport zbiorczy. Wyłącz wyłącznie właściwy harmonogram przez `automations.update(is_enabled=false)`, używając istniejącego ID z AUTOMATION lub kontekstu uruchomienia. Zgłoś potwierdzony wynik. Jeśli wyłączenie nie powiedzie się, zapisz to; następne uruchomienie ponawia wyłączenie bez nowych generacji. Zamknięcie materiałów nie zalicza automatycznie kamieni milowych aplikacji.


## Odczyt i zapis dużego BACKLOG

Gdy `fetch_file` zwraca pustą treść z niepustym SHA (m.in. plik powyżej 1 MiB), nie traktuj kolejki jako pustej. Pobierz pełną treść przez Git blob o zwróconym SHA, przypiętym do bieżącego HEAD; sparsuj JSON i sprawdź 610 unikalnych ID, zależności, statusy i dzierżawę. Odczyt zakresów linii nie przywraca treści, jeżeli endpoint Contents jej nie dostarczył. Przy zapisie utrzymuj czytelny format: jeden rekord w wierszu w tablicach `tasks` i `scenes`, pozostałe pola po jednym wierszu na klucz główny. Nie usuwaj historii ani dowodów w celu zmniejszenia pliku. Jeżeli ponownie przekroczy 1 MiB, użyj pełnego blobu, nie obcinaj danych. Przed aktualizacją ref sprawdź HEAD i użyj wyłącznie fast-forward z expected SHA; po publikacji odczytaj pełny BACKLOG i zweryfikuj zachowanie wszystkich rekordów. Zmiana formatowania nie jest postępem produkcji ani etapem DONE.
