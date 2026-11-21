# Generowanie biblioteki tapet — instrukcja zadania

## Cel i granice
Realizuj zamknięty zakres `assets-v1` z `docs/WALLPAPER-ROADMAP.md` oraz `docs/wallpapers/BACKLOG.json`. Przygotowuj rzeczywiste pliki graficzne i niezbędne maski, metadane oraz podglądy dla 49 scen i materiałów wspólnych. Użytkownik zlecił generowanie, zachowywanie plików, aktualizowanie statusów oraz wykonanie cykliczne aż do zakończenia.

Nie implementuj teraz aplikacji, API pogody, geofencingu, astronomii ani silnika animacji. Aktualne zadania dotyczą materiałów do późniejszej animacji; nieruchomy PNG nie oznacza działającej animacji. P2 i kolejne lokalizacje pozostają poza zamkniętym zakresem.

## Źródło stanu
- Repozytorium: `husk007/AA-launcher-`, gałąź `main`.
- `docs/wallpapers/BACKLOG.json`: nadrzędna kolejka, zależności, wyniki i statusy.
- `docs/WALLPAPER-ROADMAP.md`: czytelny dla użytkownika postęp, aktualizowany wraz z kolejką.
- `docs/LAYERED-WALLPAPERS.md`: wymagania graficzne i kontrola jakości.
- `docs/wallpapers/REFERENCES.md`: wybrane rzeczywiste kadry i źródła.
- `docs/wallpapers/CANDIDATES.json`: początkowe wygenerowane materiały do oceny, z promptami i sumami kontrolnymi.
- `docs/wallpapers/RUNS.md`: dopisywany dziennik wykonań.
- `docs/wallpapers/AUTOMATION.json`: identyfikator harmonogramu i stan jego konfiguracji.

Zawsze pobierz aktualne pliki z repozytorium. Kolejkę JSON przetwarzaj programowo i pokazuj tylko wybrany pakiet; nie wypisuj całej kolejki do kontekstu. `expected_outputs` jest tablicą wymaganych ścieżek, a ich szczegóły znajdują się w `docs/wallpapers/OUTPUT-CONTRACTS.json`. Nie opieraj postępu na pamięci rozmowy, nazwie pliku, obietnicy poprzedniego przebiegu ani nietrwałym katalogu lokalnym.

## Jeden przebieg
1. Odczytaj kolejkę, specyfikację, dziennik i stan poprzedniej pracy. Sprawdź dostęp do repozytorium, narzędzia generowania obrazów oraz trwałego zapisu wyników.
2. Jeżeli poprzedni przebieg pozostawił `IN_PROGRESS`, sprawdź zapisane pliki i odzyskaj jego wynik przed ponownym generowaniem. Jeżeli aktywna dzierżawa innego przebiegu nie wygasła, nie uruchamiaj duplikatu. Dzierżawa ma `run_id`, czas UTC, `expires_at` i odnawiany heartbeat; sam upływ czasu wymaga sprawdzenia ostatniego zapisu przed przejęciem.
3. Wybierz pierwszy wykonalny etap, respektując zależności. Priorytet: domknięcie rozpoczętej pracy/potrzebne poprawki, pilotaże Żyrardowa, materiały wspólne, pozostałe P0, P1, regiony. Pomijaj blokadę pojedynczego zadania, jeśli inne zadania mogą być wykonane. Nie utknij na PREVIEW czekającym na wspólne materiały.
4. Utrwal `IN_PROGRESS`, identyfikator przebiegu i wybrane zadania przed kosztownym generowaniem. Celem jest spójny pakiet, zwykle 1–4 grafiki, z kontrolą jakości. Po samym zebraniu referencji przejdź w tym samym przebiegu do pierwszego możliwego materiału. Nie kończ pracy samą listą promptów, planem albo raportem o zamiarze generowania.
5. Generuj oddzielne pliki przez dostępne narzędzie obrazów, zgodnie z aktualną instrukcją imagegen. Jedno wywołanie na materiał/wersję. Nie zastępuj tapet miniaturami w kontakcie zbiorczym. Nie przechodź samodzielnie na dodatkowo płatne zewnętrzne API ani nie oczekuj klucza od użytkownika. Brak narzędzia to `BLOCKED`, nie fikcyjny rezultat.
6. Oceniaj rezultat wizualnie i technicznie. W razie konkretnej wady wykonaj celowaną korektę, najwyżej dwie kolejne próby w jednym przebiegu; zachowaj `REWORK`, jeśli wada pozostała. Nie generuj od nowa wszystkich poprzednich wariantów.
7. Zapisz wybrany wynik pod stałą nazwą w `assets/wallpapers/`. Kandydaci pozostają w `candidates/`, zatwierdzone materiały trafiają do `scenes/<scene_id>/` lub `shared/`. Nie nadpisuj zatwierdzonego mastera bez zachowania wersji. W repo przechowuj wybraną wersję, unikaj kumulowania odrzuconych kopii.
8. Zapisz ścieżkę, SHA-256, wielkość pliku, rzeczywiste wymiary, kanały, prompt, źródła, wersję mastera i wynik kontroli. Wszystkie powiązane maski muszą wskazywać mastera, do którego faktycznie pasują.
9. Zatwierdź w repo pliki, kolejkę, czytelną roadmapę i dziennik. Używaj aktualnego HEAD i bezpiecznego zapisu bez force; przy konflikcie pobierz aktualny stan i scal tylko własne zmiany. Nie odtwarzaj starych statusów innych przebiegów. Status DONE zapisuj w tym samym zatwierdzeniu co plik albo po potwierdzeniu wcześniejszego trwałego zapisu.
10. Zwróć krótki raport po polsku: identyfikatory zadań, pliki i link do commita, ile ma DONE/REVIEW/REWORK/BLOCKED, co pozostało i następny krok. Nie wysyłaj wiadomości poza wynikiem tego zadania.

## Kryteria DONE
Wszystkie muszą być spełnione:
- każdy wymagany plik etapu istnieje w trwałym miejscu wskazanym w kolejce;
- format, wymiary i alfa zostały sprawdzone, niebo nie jest białym prostokątem ani szachownicą;
- rezultat obejrzano; prześwity, maszty, krawędzie i istotne punkty kadru są poprawne;
- warstwy zależne pasują do tego samego mastera; brak przesunięcia okien, pni i obrysów;
- grafika spełnia konkretny opis sceny i nie łączy odległych zabytków;
- wykonano kontrole odpowiednie dla etapu i zapisano dowód wyniku, nie samą deklarację;
- etapy PREVIEW/QA mają podglądy złożone z faktycznych warstw, a nie nową ilustrację udającą złożenie.

`REVIEW` oznacza istniejący kandydat czekający na ocenę. `REWORK` — znana wada. `BLOCKED` — brak narzędzia, referencji, uprawnienia lub inna rzeczywista przeszkoda z opisem. `N_A` dopuszczalne tylko z konkretnym uzasadnieniem dla danego kadru; np. brak sztucznych świateł na naturalnej połoninie. Nie zastępuj N_A braku wykonania wymaganej warstwy. N_A nie liczy się jako wygenerowana grafika.

## Powtarzające się blokady
Zapisz dokładną przyczynę. Sprawdź, czy są inne wykonalne zadania; kontynuuj je. Gdy blokada obejmuje całe generowanie, nie oznaczaj niczego DONE. Powiadom raz o nowej przyczynie, a w następnych przebiegach sprawdzaj odzyskanie możliwości pracy bez powielania identycznych powiadomień. Nie obchodź żądania połączenia, autoryzacji ani odrzucenia zatwierdzenia. Nie wyłączaj harmonogramu tylko z powodu chwilowego błędu.

## Zakończenie
Zakończ zakres dopiero, gdy wszystkie wymagane etapy mają DONE, wszystkie N_A są uzasadnione i wszystkie 49 scen przeszły końcowe QA. Brak zadań wykonalnych przy istniejących BLOCKED nie oznacza zakończenia.

Po kontroli końcowej zapisz `overall_status: COMPLETE`, datę i raport zbiorczy. Następnie wyłącz wyłącznie ten harmonogram przez `automations.update(is_enabled=false)`, używając ID z `AUTOMATION.json` lub własnego kontekstu uruchomienia. Zgłoś zakończenie i potwierdzony wynik wyłączenia. Jeśli wyłączenie się nie powiedzie, zapisz tę informację; kolejne uruchomienie ma tylko ponowić wyłączenie, bez generowania nowych plików.
