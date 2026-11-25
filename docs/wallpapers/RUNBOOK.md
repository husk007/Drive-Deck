# Produkcja biblioteki tapet — instrukcja wykonania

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

Najpierw potwierdź źródło, rzeczywisty kadr i docelowy styl pilota, zanim uruchomisz seryjną produkcję pozostałych **48 scen**. Dopuszczalne są wcześniejsze niezależne referencje i inwentaryzacja, kontrola materiałów wspólnych oraz M0 z fixtures.

Po dowodzie działania pilota i kontraktu uruchom falę **REF+BASE wszystkich 49 scen** jako katalog podstawowych tapet. Kościół w Żyrardowie oraz `region-mazury` mogą wcześniej sprawdzić dwa inne typy scen w istniejącym zakresie. Brakujące sezony i efekty pozostają jawne; ukończone REF/BASE nie oznaczają pełnego QA/DONE sceny. Kolejne warstwy rozwijaj partiami według cech oraz gotowości. Nie kończ automatycznie wszystkich 12 etapów każdego miasta, zanim pokażesz następne.

Celem przebiegu jest **domknięcie pilota albo pakiet użytecznej pracy nad 2–4 niezależnymi scenami**, jeżeli zależności, dostęp i czas na ocenę na to pozwalają. To cel organizacji pracy, nie gwarancja ukończenia tych scen w jednym wywołaniu. Dobieraj konkretne wyjścia możliwe do zapisania i sprawdzenia. Nie wymuszaj czterech generacji; przebieg techniczny może nie wymagać żadnej.

Wybieraj zadania według **aktualnej fazy PRODUCTION-PLAN i gotowych zależności**, a `queue_order` traktuj jako rozstrzygnięcie remisu. W fazie dowodu pilota priorytet mają wskazane korekty i potrzebne materiały wspólne; w fazie katalogu podstawowego wybieraj niezależne REF/BASE, potem właściwe pakiety kolejnych warstw. Respektuj zależności DONE lub uzasadnione N_A. Zakwestionowane dane wejściowe nie uzasadniają produkcyjnego odbioru zadania zależnego. Nie blokuj pozostałych wykonalnych prac przez nieskuteczne wracanie do tej samej przeszkody.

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
3. **Wybierz i zapisz pakiet.** Ustal konkretne wyjścia, rodzaj narzędzia, kryterium oceny i następne działanie. Utrwal IN_PROGRESS oraz właściciela dzierżawy przed kosztowną pracą. Gdy odbiór pilota wymaga korekty, pakiet może dotyczyć tylko niego.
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
