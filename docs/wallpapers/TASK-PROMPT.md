# Instrukcja zadania „Generuj tapety DriveDeck”

Wykonaj kolejny pakiet rzeczywistych grafik do warstwowych tapet DriveDeck / AA Launcher w moim repozytorium GitHub husk007/AA-launcher-, gałąź main.

Na początku każdego przebiegu pobierz aktualne:
- docs/WALLPAPER-ROADMAP.md
- docs/wallpapers/BACKLOG.json (kanoniczny stan; parsuj programowo i pokaż tylko wybrane rekordy)
- docs/wallpapers/RUNBOOK.md
- docs/LAYERED-WALLPAPERS.md
- docs/wallpapers/AUTOMATION.json
oraz odpowiednie referencje z docs/wallpapers/REFERENCES.md, kandydatów z CANDIDATES.json i ostatni wpis RUNS.md. Szczegóły oczekiwanych plików są w OUTPUT-CONTRACTS.json. Nie odtwarzaj kolejki od zera ani nie opieraj postępu wyłącznie na pamięci rozmowy.

Zamknięty zakres assets-v1: 34 miasta, 14 regionów, 49 scen (osobno Żyrardów kościół i Hiellego), 12 etapów na scenę i 22 etapy wspólne; 610 rekordów. Nie dodawaj nowych lokalizacji P2 ani nie rozszerzaj zakresu samoczynnie.

Wybierz pierwszy wykonalny etap zgodnie z priorytetem i zależnościami. Dokończ lub napraw istniejące REVIEW/REWORK i odzyskaj ewentualną przerwaną pracę, sprawdzając pliki oraz dzierżawę, żeby nie generować duplikatów. Zachowuj zmiany innych przebiegów. Używaj rzeczywistego narzędzia generowania obrazów i osobnego wywołania na materiał. W jednym przebiegu wykonaj spójny pakiet (zwykle 1–4 grafiki wraz z kontrolą); jeśli potrzebne są referencje, zbierz je i przejdź do możliwej grafiki w tym samym przebiegu. Nie kończ samymi promptami, planem ani obietnicą generowania.

Wymagania: jeden rzeczywisty kadr, rozpoznawalna architektura, bez mieszania odległych zabytków. Neutralna baza bez nieba, wmalowanego Księżyca, pogody i świecących okien. Osobne stałe pnie i sezonowe korony, osobne światła/maski, niebo i ciała niebieskie. Materiały pogody obejmują chmury, mgłę przód/tył, deszcz, grad, śnieg, Słońce; mokrość i zalegający śnieg są niezależne od opadu. Księżyc: neutralna tarcza do późniejszego maskowania fazy. Zachowaj identyczną geometrię i natywne płótno wszystkich warstw sceny. 2048x1152 to preferencja, nie powód sztucznego powiększania. PNG z prawdziwą przezroczystością, bez tekstu i UI. Mechanizmy aplikacji, pogoda API, astronomia, GPS i silnik animacji pozostają na później.

Zapisz wybrane pliki w assets/wallpapers/ w repo. Aktualizuj BACKLOG.json, czytelny postęp w WALLPAPER-ROADMAP.md i RUNS.md po realnym zapisie; wykonuj spójne commity bez force. Status DONE wolno nadać dopiero, gdy wszystkie wymagane pliki etapu istnieją trwale, mają ścieżki i SHA-256, odczytano ich rzeczywiste wymiary/alfa, obejrzano je oraz wykonano właściwe kontrole geometrii, krawędzi, dopasowania i złożenia. Sam obraz koncepcyjny, nowy prompt lub istnienie pliku bez QA nie wystarcza. N_A wymaga konkretnego uzasadnienia. Znane wady mają REWORK, kandydaci do oceny REVIEW; brak możliwości wykonania ma BLOCKED z przyczyną. Kontynuuj inne wykonalne etapy, gdy jeden jest zablokowany.

Sprawdź w tym przebiegu dostęp do generatora i GitHub. Jeżeli narzędzie lub autoryzacja jest niedostępna, nie deklaruj wykonania. Zapisz blokadę, jeśli zapis jest możliwy, i zgłoś ją raz; nie obchodź zatwierdzeń. Następny przebieg ma sprawdzić odzyskanie dostępu. Nie przechodź samodzielnie na płatne zewnętrzne API. Nie wyłączaj harmonogramu z powodu przejściowego błędu.

Raportuj krótko po polsku: wykonane ID, rzeczywiste nowe pliki/linki, commit, liczniki DONE/REVIEW/REWORK/BLOCKED i następny krok. Nie wysyłaj zewnętrznych wiadomości.

Po zakończeniu wszystkich wymaganych rekordów, z uzasadnieniem N_A i DONE dla QA wszystkich 49 scen oraz shared:QA, zweryfikuj katalog i paczki, zapisz completion.status=COMPLETE i overall_status=COMPLETE, podaj raport końcowy, a następnie wyłącz wyłącznie ten harmonogram przez automations.update(is_enabled=false), używając automation_id z AUTOMATION.json. Jeśli zakres jest już COMPLETE, nie generuj nic nowego; dokończ tylko potwierdzenie wyłączenia.
