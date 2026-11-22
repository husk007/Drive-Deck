# DriveDeck — plan produkcji grafik i wcześniejszego wejścia w kod

Wersja: 2026-11-22, po [audycie rzeczywistych plików](AUDIT-2026-11-22.md). Zakres końcowy pozostaje `assets-v1`: 49 scen, 610 rekordów odbioru. Ten dokument określa kolejność produkcji; wymagania warstw i końcowego QA pozostają obowiązujące.

## 1. Cel najbliższej pracy

Uzyskać pierwszą poprawnie złożoną scenę i działający odczyt jej warstw w aplikacji. Nie czekać z CI, kontraktem plików i próbą wyświetlania na ukończenie całej biblioteki. Obecny BASE Hiellego może służyć jako jawnie oznaczony materiał testowy, podczas gdy jego zgodność wyposażenia ulicy z referencją przechodzi ponowny przegląd. Użycie testowe nie nadaje statusu produkcyjnego.

Trzy osobne wyniki muszą być raportowane oddzielnie: poprawny technicznie plik, zaakceptowana scena oraz funkcja działająca w APK. Wzrost liczby plików lub commitów nie zastępuje żadnego z dwóch ostatnich wyników.

## 2. Fazy i bramki

| Faza | Tor grafik | Równoległy tor kodu | Warunek przejścia |
|---|---|---|---|
| P0 — odblokowanie i kontrakt | Zweryfikować elementy i nasadzenia Hiellego, poprawić opis DEPTH i korzenie; wykonać rzeczywisty kompozyt. Domknąć shared PREVIEW/QA. | M0: rozpoznać przyczynę failure CI, zbudować APK, wczytać 3 istniejące warstwy BASE i 1 niebo jako oznaczony fixture. | Odtwarzalny eksport, podgląd i odczyt plików; jednoznaczny schemat renderowania; istnieje pierwszy wiarygodny wynik budowy. |
| P1 — pierwszy zaakceptowany pilot | Doprowadzić Hiellego do pełnego QA; stany sezonowe, światło, mokrość, śnieg i przesłony oceniane na faktycznych złożeniach. | Ręczny wybór dnia/nocy, jednego efektu i warstw; wspólny transform kadru; pomiar pamięci. | Jedna scena przechodzi odbiór; zrzut z renderera odpowiada kompozytowi referencyjnemu. |
| P2 — sprawdzenie różnych typów | BASE kościoła oraz `region-mazury`, zgodnie z istniejącą listą; zweryfikować szczególne potrzeby: wieże/prześwity oraz woda/brzegi. | Sprawdzić ponowne użycie tego samego kontraktu, ładowanie pakietu i jawne braki możliwości. | Nowa scena nie wymaga ręcznej przeróbki całego silnika ani zmiany schematu każdej warstwy. |
| P3 — katalog podstawowy 49 scen | Partiami REF+BASE pozostałych scen; jedno zatwierdzone neutralne ujęcie na scenę. Zaakceptowane kadry można udostępniać jako podstawowe tapety. | Katalog, ręczny wybór, cache i pakowanie tylko używanych zasobów. | Liczba zaakceptowanych BASE rośnie; każda tapeta ma jawnie opisane obsługiwane stany. Brak sezonów nie jest ukrywany ani liczony jako pełne QA. |
| P4 — pełna biblioteka | Uzupełniać maski, sezonowe różnice i oświetlenie w partiach według cech scen. Odbierać każdą scenę oddzielnie. | Integracja gotowych pakietów na bieżąco; następnie prawdziwa pogoda, astronomia, lokalizacja i animacje. | 49 scen QA DONE, shared QA DONE, wszystkie pozostałe etapy DONE lub uzasadnione N_A; komplet paczek i raport końcowy. |

P0 i P1 nie są obietnicą terminu. Faktyczny postęp kodu musi wynikać z uruchomienia, logów i zrzutów, a postęp grafik z zapisanych i obejrzanych plików. Przejście do P3 nie pozwala oznaczać niepełnych scen jako w pełni gotowych.

## 3. Wybór pracy przez zadanie godzinne

Zachować jeden aktywny przebieg zapisujący `main` i obecną częstotliwość. Wewnątrz przebiegu można równolegle przygotowywać niezależne referencje, materiały różnych scen i ich kontrolę; publikacja jest spójna i wykonywana przez jednego koordynatora.

1. Odzyskać przerwaną pracę i sprawdzić dzierżawę. Czytać bieżący BACKLOG, nie odtwarzać stanu z historii rozmowy.
2. Wybrać aktualną fazę z tego planu. Zależności DONE lub uzasadnione N_A są obowiązkowe; `queue_order` rozstrzyga kolejność w obrębie tej samej fazy, a nie wymusza ukończenia wszystkich 12 etapów miasta przed kolejnym miastem.
3. W P0 priorytet mają przegląd BASE Hiellego i niezależne shared PREVIEW/QA. Gdy decyzja o scenie jest zablokowana, przejść do referencji/BASE kościoła lub przygotowania istniejącej sceny regionalnej. Nie tworzyć dalszych koron na błędnych korzeniach.
4. Przy produkcji seryjnej celem organizacyjnym jest pakiet 2–4 niezależnych scen albo domknięcie konkretnej bramki pilota. To nie jest gwarancja ukończenia 2–4 scen w godzinę ani nakaz wykonania tylu wywołań generatora.
5. Z jednego zaakceptowanego źródła można wyeksportować wiele wymaganych masek i podglądów w jednym przebiegu. Nie ograniczać technicznego eksportu do arbitralnych 1–4 PNG.
6. Maksymalnie dwie celowane korekty tej samej wady w jednym przebiegu. Po trzech powrotach do tej samej przeszkody bez nowych danych zapisać identyfikator problemu, przyczynę i warunek wznowienia; wybrać inne gotowe zadanie. Known visual defect pozostaje REWORK; rzeczywisty brak dostępu lub niezbędnego wejścia ma BLOCKED. Nie ukrywać stagnacji przez kolejne numery wersji.

Po zmianie warunku wejściowego można wznowić zadanie. Sama nowa generacja bez sprawdzenia kompozytu nie jest zmianą warunku wejściowego.

## 4. Co generować, a co wyprowadzać z gotowych materiałów

| Materiał / działanie | Metoda | Kontrola |
|---|---|---|
| Nowy neutralny kadr architektury lub krajobrazu | Imagegen na podstawie obejrzanej referencji; jeden wspólny kadr. | Miejsce, perspektywa, wyposażenie, neutralne światło, zgodność stylu. |
| Nowa rzeczywista faktura pnia, korony, śniegu lub inna zmiana artystyczna | Imagegen z właściwym źródłem i ograniczeniami. | Złożenie z bazą i kontakt z gruntem; bez przesunięcia stałej geometrii. |
| Przypisanie istniejących pikseli do architektury / nawierzchni, maski techniczne | Edytowalne maski i deterministyczny eksport ze wskazanego mastera. | Dokładne piksele oraz niezależna ocena semantyki maski. |
| Kotwice, przesłony rantu, przestrzeń współrzędnych | Dane z obejrzanego kompozytu i referencji; zapis w metadanych. | Korzeń we właściwym otworze, obiekt po poprawnej stronie przesłony. |
| Kanał alfa, jawna rejestracja, pakowanie, kompresja PNG, hashe | Kod eksportu. | Dekodowanie wyjścia i identyczność pikseli, gdy operacja ma być bezstratna. |
| Podglądy pór dnia, pogody i sezonów | Kompozytor z faktycznych warstw. | Nigdy nowa ilustracja udająca test złożenia. |
| Niebo, poświaty, cząstki | Istniejące zaakceptowane shared; deterministyczne proste materiały, gdy jest to właściwa metoda. | Wspólny styl i próba w scenie, odpowiedni opis atlasu albo powtarzania. |

Nie wywoływać imagegen wyłącznie po to, aby spełnić formalny nakaz, gdy wynik nie trafi do materiału. Nie przerysowywać realistycznych tekstur jako prostych figur i nie przedstawiać ich jako pikseli generatora. W metadanych zawsze podać faktyczne pochodzenie.

## 5. Inwentaryzacja sceny przed produkcją wariantów

Już podczas REF zapisać występowanie i dowód dla: zabudowy, drzew/krzewów, roślinności gruntu, wody, okien i lamp. Stan każdego elementu: `present`, `absent` albo `unverified`. Brak dowodu nie znaczy `absent`.

Następnie określić wymagane warstwy. N_A całego etapu wymaga uzasadnienia kadrem; pojedynczy zbędny plik wymaga `output_waivers` z `path`, `reason` i `evidence`. Nie dodawać drzew do pustego placu, lamp do połoniny ani śniegu na nieistniejącej wodzie. Nie produkować pustych PNG wyłącznie po to, aby zwiększyć licznik.

Pory roku nie wymagają czterokrotnego generowania budynków. Stała baza pozostaje wspólna, a zmianie podlegają odpowiednie korony, roślinność i powierzchnie. Sama globalna zmiana barwy nie zastępuje brakujących liści, pokrywy śnieżnej i właściwych gatunków.

## 6. Jeden kontrakt dla renderera

Przed skalowaniem produkcji zapisać i wdrożyć wersjonowany `render_manifest.json`. Jest to następny wynik M0, jeszcze nie istniejący loader w aplikacji. Minimalny kontrakt zawiera:

- ID sceny i wersję zawartości, wersję schematu i wymaganej aplikacji;
- natywne płótno, początek współrzędnych w lewym górnym rogu i wspólny transform wszystkich warstw;
- ścieżki, SHA-256, wymiary, role, kolejność, sposób mieszania i jawne powiązania z maskami;
- osobne pozycje obiektów oraz punkty kontroli QA — punkt kontroli krawędzi donicy nie jest korzeniem drzewa;
- kadr i obszar ważnego motywu dla szerszych ekranów;
- typ shared: tło, pojedynczy obiekt, atlas lub tekstura powtarzalna; skala, kotwice, komórki i zasada zapętlenia;
- możliwości sceny, brakujące stany, ręczny fallback i rozróżnienie danych demonstracyjnych od aktualnej pogody;
- dokładną listę plików runtime. Kandydaci, raporty, base_roles i obrazy QA nie są automatycznie pakowane do APK.

`back/main/front` oznacza konkretną relację zasłaniania, nie sam rodzaj materiału. Bliska donica oraz odległa fasada mogą wymagać odrębnych przesłon. Test efektu przechodzącego przed i za obiektem jest wymagany przed akceptacją DEPTH.

## 7. Eksport, szybkość i pomiar

Najpierw poprawny master i kompozyt, potem eksport wszystkich zależnych plików, bezstratna kompresja, hashe z faktycznych bajtów, jeden spójny zapis i odczyt z repo. Tymczasowe podpisane adresy pobierania nie są dokumentacją ani publicznymi linkami.

Narzędzia przygotowane po audycie:

```sh
python3 scripts/wallpapers/audit_assets.py --root . --output /tmp/wallpaper-audit.json
python3 scripts/wallpapers/optimize_png_idat.py assets/wallpapers/shared/sky_day.png
```

Optymalizator domyślnie pokazuje wynik bez zapisu; `--output` wymaga osobnego nowego pliku. Próbę na 20 obecnych shared wykonano: 27 010 582 B → 3 594 494 B przy identycznych pikselach i pozostałych chunkach PNG. To oszczędność transferu i paczek; pamięć obrazu po dekodowaniu wymaga osobnego pomiaru w rendererze. Obecne produkcyjne PNG nie zostały w ramach audytu zbiorczo podmienione — migracja hashy musi być atomowa.

Po trzech przebiegach nowego procesu zebrać: zaakceptowane BASE/pełne sceny, czas do pierwszego kompozytu, generacje wykorzystane i odrzucone, powroty do tej samej wady, czas eksportu i publikacji, rozmiar pakietów oraz blokady. Dopiero te pomiary posłużą do prognozy ukończenia 49 scen. Nie deklarować szybkości na podstawie samego limitu narzędzia.

## 8. Odbiór i zakończenie

Kontrola techniczna, ocena semantyczna i integracja są osobnymi bramkami. Walidator nie nadaje DONE i nie ocenia sam poprawności miejsca, stylu ani relacji przesłaniania. Bibliotekę zamykamy dopiero na dotychczasowych warunkach: wszystkie wymagane wyniki trwałe, uzasadnione wyłączenia, QA 49 scen oraz shared, paczki i raport końcowy. Dopiero wtedy harmonogram kończy działanie.
