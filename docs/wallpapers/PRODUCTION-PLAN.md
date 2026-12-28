# Drive Deck — równoległy plan produkcji i odblokowanie środowiska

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

Tryb A: pełny transport i kompozytor dostępne — zwykły odbiór z pełnymi bajtami. Tryb B: DNS/transport niedostępny, ale generator zwraca rzeczywisty master możliwy do ręcznego przekazania — można go wykonać jako kandydat przed pełnym eksportem, bez zmiany definicji DONE. Oceniaj od razu to, co rzeczywiście widzisz; wyślij do importu tylko materiał uznany za wartościowy. Brak pliku/generatora nie jest wynikiem. Limit 4 aktywnych przekazań, oddzielny rejestr, odzyskanie dzierżawy, brak duplikatów. Termux bez lokalnego Git; projekt $HOME/repos/DriveDeck, globalny Python/Pillow/gh, _lokalne na pliki i logi, bezwzględne ścieżki, dev porzadek Drive Deck. Użytkownik może być potrzebny do zapisania pliku lub logowania, nie do QA. Nie zmieniaj dev, sekretów, kluczy, Shizuku, workflow ani innych projektów.

Wersja: 2026-11-28, po audycie 22.11.2026 i stagnacji 27.11.2026. Zastępuje wcześniejszą sekwencyjną bramkę katalogu. Zakres assets-v1 pozostaje 34 miasta, 35 scen miejskich, 14 regionów, 49 scen, 610 rekordów. Żadne zależności, wymagane wyjścia ani kryteria QA nie są usuwane. [Specyfikacja produktu](../PRODUCT-SPEC.md), [środowisko wykonawcze](EXECUTION-ENVIRONMENT.md).

## 1. Cel i równoległe tory

Uzyskać pierwsze zaakceptowane BASE i pełny pilot, równolegle przywrócić niezawodny natywny eksport, odczyt/zapis i kompozycje. Jednocześnie rozpocząć REF+BASE wszystkich 49 scen, w ramach istniejącego zakresu, gdy własne zależności i wejścia są gotowe. **Nie czekamy na pełny odbiór Hiellego, shared QA ani działający APK, aby wykonać i ocenić niezależny BASE.** Wspólny format, pojedynczy kadr, referencja, styl i kontrakt etapu nadal obowiązują. Pełne QA scen i runtime mają swoje dotychczasowe bramki.

| Tor równoległy | Praca | Warunek odbioru |
| --- | --- | --- |
| P0 pilot / kontrakt | Hiellego: kadr, wyposażenie, nasadzenia, lokalne DEPTH i korzenie; prawdziwy kompozyt | Każdy etap z kompletem wyjść i oceną, bez koron na odrzuconych korzeniach |
| Katalog REF+BASE (dotychczas P3, od teraz równolegle z P0/P1) | Wszystkie istniejące 49 scen; naprawy 19 BASE REWORK po nowym wejściu, 30 BASE TODO po preflight; kościół i Mazury jako istniejące odrębne przypadki | Własna referencja, master, geometria, neutralne warstwy, kompozyt, pełny readback i QA etapu |
| Native export / shared | Eksport i QA z dostępnych źródeł, poprawione warstwy wspólne, testy widoczności i lokalnego zasłaniania | Pełne bajty, kompozycje i istniejące zależności; fixture nie zalicza produkcji, shared może użyć dowolnej właściwej zaakceptowanej sceny z DEPTH |
| P1/P4 dalsze warstwy | TRUNKS, sezony, LIGHT/SURFACE, PREVIEW/QA na gotowych zależnościach dowolnej sceny | Odbiór per etap; bez pełnego shared QA nie ma końcowego PREVIEW scen według BACKLOG |
| M0–M5 kod (osobny plan) | Najpierw CI/APK i PNG/manifest, ręczny wybór, viewport, pamięć; następnie rzeczywiste dane i integracja | Logi, uruchomienie, testy i screeny z aplikacji; nie liczone jako nowe rekordy grafiki |

Oznaczenia historycznych faz P0–P4 są identyfikatorami w starszych raportach; nie dodajemy P2 ani nowych lokalizacji. Dotychczasowy etap sprawdzenia różnych typów (kościół/Mazury) jest częścią istniejącego katalogu i testów kontraktu, nie globalną bramką. Produkcja, techniczny eksport, ocena sceny i integracja APK to osobne dowody. Pierwsza pełna scena i działający manifest pozostają istotnymi kamieniami milowymi integracji, nie blokadą niezależnego wytwarzania materiałów.

## 2. Wybór pracy

Jeden koordynator, jeden aktywny zapis do main, bez force i z expected HEAD. Odczytać aktualny BACKLOG, odzyskać przerwaną pracę, sprawdzić lease, wykonalność i potwierdzone wejścia. Zależności DONE lub uzasadnione N_A obowiązują bez wyjątków. W ramach równoległych torów queue_order rozstrzyga wybór spośród faktycznie wykonalnych zadań, a nie spośród wszystkich formalnie gotowych. Utrwalić IN_PROGRESS i lease przed kosztowną pracą. Nie rezerwować pustego pakietu.

Hiellego ma pierwszeństwo po spełnieniu konkretnego warunku wznowienia, ale nie monopolizuje czasu. Wybierać 2–4 niezależne sceny lub konkretną bramkę pilota. Gdy ImageGen nie działa, wykonać techniczną pracę na istniejących oryginałach (jeżeli da się uzyskać i utrwalić pełne bajty); gdy transport natywny nie działa, rozważyć autoryzowany natywny checkout lub odzysk istniejących plików, a nie powtarzać identyczne warianty. Przy nowej ilustracji zapewnić dostęp do wynikowych natywnych bajtów i realne złożenie. Utrata narzędzia nie jest zgodą na zaniżenie jakości.

## 3. Ochrona przed stagnacją

Read-only selektor scripts/wallpapers/select_work.py rozdziela formalną gotowość od możliwości środowiska, uwzględnia stan lease i istniejące failure_key, przyjmuje udokumentowane nowe wejścia, nie modyfikuje BACKLOG. Wykonawca weryfikuje konkretne dowody i wynik selektora. Dwie celowane korekty na wadę w przebiegu; po trzech powrotach do niezmienionej przyczyny kwarantanna do czasu nowego wejścia. REWORK zachowuje znaną wadę, BLOCKED brak niezbędnego wejścia. Nie resetować historii przy zmianie wersji. Odczyt stanu bez nowej pracy nie tworzy nowego commitu ani kolejnego identycznego raportu. Jeżeli brak możliwych działań, harmonogram pozostaje aktywny, informuje tylko o zmianie dostępu/blokady lub istotnym wyniku. Nie wyłączać przed COMPLETE.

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
