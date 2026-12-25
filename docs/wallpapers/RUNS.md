
## 2026-12-21 — techniczna bramka pustej alfy

Naprawiono rzeczywisty fałszywy PASS w `audit_assets.py`: poprawny SHA-256, format i kanał alfa nie wystarczają, gdy wszystkie piksele mają alfa=0. Nowy błąd `EMPTY_VISIBLE_PNG`; brak fizycznego obiektu nadal obsługiwany udokumentowanym waiverem. Testy na dokładnej wersji źródłowej (zweryfikowanej po Git blob SHA): przed 4/8 PASS, po 8/8 PASS. Zachowano miękką alfę, nieprzezroczyste RGB nieba i kontrolę braku alfy. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-21/empty-alpha-production-gate.json). Brak nowych grafik, zmian statusów i odbiorów; 62/610 DONE, BASE 0/49, QA 0/49, brak aktywnych PR/handoffów. Natywny DNS nadal niedostępny, pełny produkcyjny audyt i korekta artystyczna pozostają niezweryfikowane. Nie powtarzać tych testów bez zmiany kodu. Nie zmieniono agenta, importera, runtime, workflow ani harmonogramu.

## 2026-12-21 — Żuławy: doprecyzowanie naprawy portalu

Odczytano i obejrzano rzeczywisty master i wcześniejszy V1 crop (2/2 pełne SHA-256 zgodne). Ponownie obejrzano referencję lotniczą z 2022 r. Nowe zbliżenie pokazuje cofnięte zamknięte drewniane wrota pod półkolistym sklepieniem; opis z 13.09.2023 potwierdza zamykane wrota po obu stronach przejazdu. Nie wymagać usuwania drzwi: stan otwarcia jest tolerowany; naprawić prostą niską sylwetkę ceglanego łuku, nadmiernie ozdobną attykę/murki i kontakt z trawiastym zboczem. Zachować oryginał i opcjonalny V1, bez powtarzania wcześniejszego warpu. ACCEPT_FOR_REPAIR / REWORK / QUEUED; nie zmieniono pikseli, kamery, runtime ani statusów. Natywny DNS nadal blokuje dostęp do plików w Pythonie, brak aktywnych PR/handoffów; 62/610 DONE, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-21/zulawy-portal-door-reference-gate.json).

## 2026-12-20 — Śnieg i grad: kontrola jednakowej masy alfa

Na 8+8 istniejących sprite'ach wyrównano masę alfa do 17 823 jednostek (grad ×0,620578, bez zmiany RGB i zasięgu maski). 768/768 uporządkowanych par według kształtu dla każdego wariantu gradu (3 skale × 4 przesunięcia subpikselowe); wynik opisowy, nie skuteczność rozpoznawania. Przy skali 0,5 średni szczyt alfa gradu spadł z 178,594 do 110,531, na jasnym tle różnica jest subtelna. Zachować poprzednie atlasy jako najlepsze, nowy wariant wyłącznie jako kontrolę; HOLD powtórzeń aż do dostępności pełnych atlasów i zaakceptowanej BASE+DEPTH z rzeczywistym kompozytem/ruchem. 2/2 pełne readbacki PNG zgodne z lokalnym SHA-256. Bez zmian kanonu, runtime, generacji, handoffów i DONE; 62/610 DONE, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/far-particle-equal-mass.json).

## 2026-12-20 — Śnieg i grad: selekcja dalekich cząstek

Dwa podzbiory 8/20 istniejących artystycznych sprite’ów, 40×20 RGBA, bez zmiany pikseli źródłowych. Rozdzielenie według ilorazu wartości własnych kowariancji alfa: 299/400 par (74,75%) przed selekcją, 64/64 (100%) po selekcji; wynik opisowy na tych samych danych, nie skuteczność rozpoznawania. Obejrzano próbki przed/po na jasnym i ciemnym tle; przy skali natywnej efekt subtelny, grad ma większą masę alfa. 2/2 pełne readbacki zgodne z lokalnym SHA-256. ACCEPT_FOR_REPAIR / REWORK / QUEUED; następnie rzeczywisty kompozyt BASE+DEPTH, wyrównanie masy alfa/gęstości i test ruchu po odzyskaniu pełnych atlasów. Bez zmian kanonu, runtime, generacji, handoffów i DONE; 62/610, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/far-particle-separation.json).

## 2026-12-20 — Bieszczady: odzyskanie pełnego oryginału i materiałów V1

Odzyskano komplet 5/5 plików manifestu (4 895 868 B, wszystkie pełne SHA-256 i rozmiary zgodne, RGB master 1672×941). Obejrzano oryginał oraz przypiętą fotografię Pudelka i szerszy kadr z tej samej minuty, 1.09.2016 (CC BY-SA 4.0). Zachować oryginał jako użyteczny donor; odtworzyć spójny wypukły grzbiet i rzeczywiste podłoże pod roślinnością przed separacją. ACCEPT_FOR_REPAIR / REWORK / HOLD do uzyskania zarejestrowanego donora lub ograniczonej korekty artystycznej z możliwością QA. Brak nowych pikseli, eksportu, handoffów i DONE; 62/610 DONE, 0/49 BASE, 0/49 QA. DNS natywny nadal niedostępny. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/bieszczady-full-source-recovery.json).

## 2026-12-20 — Lublin: kwalifikacja alternatywnego kadru i zwieńczenia

Odczytano pełny V2 (2 412 802 B, SHA-256 zgodny, 1672×941 RGBA8) i obejrzano rzeczywisty master oraz fotografie z 12.06.2009 i nową z 29.09.2021. Nowe zdjęcie i inwentarz NID z 28.06.2024 potwierdzają pełną iglicę z monogramem SAR, balkon pod zegarem, węższe półbaszty i płaską elewację przedbramia. Zapisano przybliżony alternatywny kadr 16:9 (96 px zapasu nad iglicą i 84 px pod stykiem bramy z gruntem po przeskalowaniu; wskazówka, nie zamrożona kamera). Zachować V2 i oryginał, odtworzyć brakującą iglicę, balkon i proporcje półbaszt w nowej ograniczonej korekcie artystycznej; samo przesunięcie/zmniejszenie nie odtworzy brakującego detalu. Bez zmian pikseli, nowych handoffów, DONE, runtime lub harmonogramu. ACCEPT_FOR_REPAIR / REWORK / QUEUED; 62/610 DONE, 0/49 BASE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/lublin-alternate-camera-reference-gate.json).

## 2026-12-20 — Szczecin: rzeczywisty kompozyt z niebem shared

Domknięto wcześniej zablokowany RPC pilot diagnostyczny. Sekwencyjnie odczytano cztery przypięte PNG, sprawdzono SHA-256, CRC i Adler, odtworzono dokładnie wcześniejszą poprawkę 14 pikseli i złożono rzeczywiste niebo `sky_day`, teren dalszy/bliższy i architekturę na 1672×941. Pełne porównanie RGB: 14 zmienionych pikseli, 0 poza poprawką, max różnica kanału 37. Obejrzany [podgląd 836×470](https://github.com/husk007/AA-launcher-/blob/main/assets/wallpapers/fixtures/szczecin-shared-day-composite-20261220/preview-day.png) potwierdza zachowanie sceny. Zdjęcia miejskiego serwisu zabytków potwierdzają wysuniętą nieckę i kolumny na dolnym placu oraz odrębny górny taras z rzeźbą. Nadal wymagane są miejscowe korekty artystyczne niszy, figur, niecki, kolumn i prześwitów. Brak nowej korekty pikseli (odtworzenie istniejącej), brak natywnego eksportu PNG pełnego kompozytu, brak końcowego QA. [Dowód i metryki](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/szczecin-shared-day-composite.json). ACCEPT_FOR_REPAIR / REWORK / QUEUED; 62/610 DONE, 0/49 BASE, 0 nowych handoffów. Zachować źródło; nie powtarzać kompozytu bez nowego wejścia.


## 2026-12-20 — Szczecin: odwracalna korekta RGB krawędzi prześwitów

Na przypiętym najlepszym źródle architektury z 03.12 (pełne SHA-256, 1672×941) wykonano lokalną korektę 14 z 21 mieszanych pikseli alfy z cyjanowym nalotem; 7 pozostawiono bez bezpiecznego dawcy, 30 nieprzezroczystych nie zmieniono. Alfa i piksele poza domenami bez zmian, odwracalny zapis przed/po. Obejrzano źródło, fotografie pawilonów i porównanie na jasnym/ciemnym tle; poprawa niewielka. Zachowano najlepszy pełny master, nie eksportowano finalnej architektury. Wymagana odrębna korekta artystyczna fontanny, niecki, figur i kolumn oraz pełne kompozyty. ACCEPT_FOR_REPAIR / REWORK / QUEUED; natywny DNS niedostępny, próba pełnego kompozytu zakończona błędem RPC. Bez nowych DONE, generacji, handoffów i zmian runtime; 62/610, ze scenami lokalnymi 66/658, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/szczecin-aperture-edge.json).

## 2026-12-20 — Wiskitki: nowa kwalifikacja referencji nasadzeń

Dwa nowo obejrzane zdjęcia lotnicze SylwiaP84 (17.08.2022, CC BY-SA 4.0) oraz przypięty kadr Jolanty Dyr z 2013 r. potwierdzają odrębne grupy: drzewa liściaste między dzwonnicą a lewą wieżą, kolumnowe iglaki za ogrodzeniem po obu stronach wolnego wejścia, iglaki wzdłuż bocznej nawy oraz osobne rabaty poza ogrodzeniem. To ograniczenia semantyczne, nie dokładne kotwice w V4. Pełny RGB V4 i foreground 2/2 SHA-256 zgodne, oba obejrzane. Zachowano najlepszy master; potrzebny zarejestrowany donor gruntu i drzew, bez kopiowania fotografii. Nie zmieniono pikseli, runtime, DONE ani handoff. DNS natywny nadal niedostępny. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-20/wiskitki-aerial-planting-reference-gate.json).


## 2026-12-19 — Grodzisk: bramka własności materiału hełmu

Porównanie pełnego RGB V4 i technicznego foreground V4 z rzeczywistymi zbliżeniami wieży (galeria 2025, fotografia 2013 i niezależny starszy kadr) wskazuje ciemne, zamknięte płyciny z dekoracją łukową, a nie duże otwarte prześwity. Oba źródła SHA-256 zgodne z rejestrem, pełny PNG zdekodowany. W dwóch ostrożnie wybranych rdzeniach 343 px jest 90 zerowej i 146 częściowej alfy. Nie zmieniono pikseli; nie zamieniać całego balkonu na nieprzezroczysty. Zachować V4, naprawić artystycznie proporcje hełmu i tło płycin przed nową segmentacją, zachowując rzeczywiste szczeliny balustrady. REWORK / ACCEPT_FOR_REPAIR, 0 nowych BASE/DONE/handoffów. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-19/grodzisk-helm-panel-ownership-gate.json).

## 2026-12-19 — Gdynia: potwierdzenie orientacji postoju Daru Pomorza (bramka referencyjna)

Wypowiedź Stefana Krelli opublikowana 23.05.2023, oficjalna lokalizacja NMM i nowe obejrzane fotografie potwierdzają kierunek dziobu ku wyjściu w morze przy północnej stronie Mola Południowego. Widok od strony wody z nabrzeżem w tle powinien przedstawiać dziób po lewej; kadr dziobem w prawo od strony nabrzeża wymaga innego układu nawierzchni/wody/tła. Zachowano użyteczny kadłub, maszty, podział wody i V2 olinowania, bez lustrzanego odbicia. Dwa pełne źródła SHA-256 zgodne. Hiellego pozostaje HOLD. REWORK/QUEUED, bez nowej grafiki, bez DONE, 62/610. DNS nadal niedostępny w środowisku natywnym. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-19/gdynia-berth-orientation-gate.json).

## 2026-12-19 — Hiellego: nowy datowany zestaw referencyjny (bez zmiany grafiki)

Odnaleziono i obejrzano trzy zdjęcia SchiDD z 10.08.2019 na CC BY-SA 4.0, niewystępujące wcześniej pod tymi identyfikatorami w sprawdzonych rejestrach. Kadr nr 2 jest zgodny kierunkowo z wybranym Onet, ale dalszy i pionowy; nr 1 (portal), nr 3 (kierunek odwrotny) są potwierdzeniem kontekstu, nie matrycą pikseli. Zestaw doprecyzowuje cofniętą barierkę przy wysokim budynku, drzewa i przenośne donice po stronie lokali oraz otwarty daleki prześwit obok jasnego budynku. Nie kopiowano pikseli fotografii. Obejrzano faktyczny endpoint-v2 i potwierdzono pełne 2 837 910 B, 1672×941, SHA-256 zgodny z rejestrem (JS, bez natywnego hashlib). Zachowano najlepszy master, istniejącą poprawkę górnego muru i HOLD wyczerpanych metod. Nowy cel: ograniczona oryginalna korekta artystyczna albo nowy zarejestrowany donor; bez fikcyjnego domykania ulicy i bez przenoszenia współrzędnych nasadzeń z innych kadrów. Nie wykonano naprawy pikselowej, generacji, eksportu, handoffu ani DONE; brak nowych PR i aktywnych przekazań, DNS nadal EAI_AGAIN. 62/610 DONE, 4/48 lokalne, BASE/QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-19/hiellego-dated-reference-gate.json).


## 2026-12-18 — Bydgoszcz: odwracalna korekta prowadnicy ostrołukowego szczytu

Pełny odczyt i SHA-256 przypiętego V2 oraz jego zdekodowanych pikseli zgodne. Obejrzano faktyczny master i zdjęcia trzech spichrzy; mniejszy holenderski spichlerz po prawej ma charakterystyczny łukowy szczyt. Wykonano dwie ograniczone próby poziomego remapu istniejącego materiału: V1 (24 916 zmienionych pikseli) odrzucono jako grafikę z powodu wygiętych belek i zdeformowanych okien. V2 chroni środkowe 80% połowy szerokości gable, przy zachowaniu wypukłego konturu: **12 343 zmienione piksele, 0 zmian poza cropem, 0 zmian alfy**, 2/2 pełne SHA-256 staged readback. Obejrzano rzeczywiste porównanie 3 paneli. V2 to tylko odwracalna prowadnica dla artysty, ponieważ ciemna krawędź jest zbyt szeroka, skrajne belki zdeformowane, połać boczna nadal niepoprawna. Nie zastępuje najlepszego pełnego V2 i nie wchodzi do runtime. Zachować poprzednią korektę wody. Następny krok: autentyczna lokalna korekta bryły i połaci z prostą siatką belek; nie powtarzać warpu na niezmienionym wejściu. ACCEPT_FOR_REPAIR / REWORK / QUEUED, lease zwolniony. 62/610 DONE, 4/48 lokalne, produkcyjne BASE i QA 0/49; 0 nowych generacji/handoffów. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-18/bydgoszcz-gable-guide.json).


## 2026-12-18 — Bydgoszcz: lokalna neutralizacja tonalna Brdy

Na przypiętym masterze V2 (pełne SHA-256) i rzeczywistej masce 242 340 pikseli wykonano ograniczoną korektę RGB wody: **239 555 zmienionych pikseli, 0 zmian poza maską, 0 zmian alfy**. RMS szerokich różnic luminancji spadł z 23,10 do 14,85 (-35,7%), RMS sąsiednich pikseli 6,901 → 6,903. Obejrzano faktyczne porównanie: słabsze pasy odbić, zachowana drobna faktura i nabrzeże; nadal widoczne odbicia elewacji i roślin. Zapisano lokalny patch RGBA 1672×167 w x0 y774 oraz podgląd w `assets/wallpapers/fixtures/bydgoszcz-water-tone-20261218/`; pełny staged readback SHA-256 2/2. ACCEPT_FOR_REPAIR / REWORK / QUEUED; zachowano najlepszy pełny V2. Nie powtarzać filtra, potrzebna odrębna artystyczna korekta holenderskiego spichrza (ostrołukowy szczyt), neutralny materiał wodny, rozdzielenie roślinności i końcowy kompozyt. Natywny DNS niedostępny, brak finalnego audytu. 62/610 DONE, 4/48 lokalne, produkcyjne BASE i QA 0/49; 0 nowych generacji/handoffów. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-18/bydgoszcz-water-tone.json).


## 2026-12-18 — Białowieża: indywidualne kontury widocznych liści

Zweryfikowano pełny oryginał RGB (4 043 687 B, SHA-256 zgodny z receipt), obejrzano rzeczywisty master i fotografię J. Karczmarza z 2010 r. Na dwóch zarejestrowanych fragmentach centralnego pnia obrysowano 13 pojedynczych konturów liści z konserwatywnym marginesem: **358 pikseli pewnego rdzenia, 1259 niepewnych pikseli krawędzi, 0 zmian RGB oryginału**. Dwa lokalne trimapy, porównanie źródło/nakładka/wyizolowany rdzeń oraz odtwarzalna specyfikacja w `assets/wallpapers/fixtures/bialowieza-leaf-contours-20261218/`; staged pełny SHA-256 4/4. Brak poprzedniego archiwum masek, więc nie liczono tego jako nowe niepokrywające się piksele ani poprawę produkcyjnej alfy. ACCEPT_FOR_REPAIR / REWORK / HOLD dla tej metody do porównania z wcześniejszymi maskami lub nowego materiału dla zasłoniętej kory. Zachowano oryginał, 62/610 DONE, 4/48 lokalne, 0/49 produkcyjne BASE i QA, 0 nowych handoffów/generacji. Raport: [bialowieza-leaf-contours.json](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-18/bialowieza-leaf-contours.json).


## 2026-12-17 — Mszczonów: pełny replay gruntu i rzeczywiste niebo

Pełne bajty RGB V2, patch 1352×50 oraz wspólne nieba dzień/noc: SHA-256 4/4. Odtworzenie dokładnie 22 857 wcześniejszych zmian w x180 y812, raw RGB SHA-256 zgodny z raportem poprzedniej próby, 0 nowych edycji artystycznych. Dwa nowe porównania w fixtures, pełny staged readback 2/2. Na rzeczywistych tłach widać lepsze podparcie dolnej części ogrodzenia, ale prosty brzeg pasa trawy nadal tworzy sztuczną półkę, niebo prześwituje w górnych polach, brak podłoża, roślin i poprawnych miękkich krawędzi. Wersja V2 i lokalny patch zachowane, ACCEPT_FOR_REPAIR / REWORK / HOLD dla tej metody; wznowienie z nowym zarejestrowanym materiałem dziedzińca, bez kolejnego identycznego replay. Diagnostyczne mieszanie chroma, nie gotowa alfa ani nocne oświetlenie. DNS natywny niedostępny, brak finalnego audytu. Bez generacji/handoffów/DONE; 62/610, ze scenami lokalnymi 66/658, BASE/QA 0/49. Raport: docs/wallpapers/audit/2026-12-17/mszczonow-ground-full-replay.json.


## 2026-12-17 — Wiskitki: uzupełnienie widocznego rdzenia podstawy latarni

Pełny przypięty RGBA 1672×941 i poprzednia maska 48×310 zweryfikowane SHA-256. Na podstawie rzeczywistej sylwetki dolnego cokołu y846–871 dodano 143 nieprzypisane, nieprzezroczyste piksele (3403 → 3546); zero zmian dotychczasowej maski i oryginału. Obejrzano faktyczne porównanie 4×: pełniejsza dolna krawędź, lecz schodkowy prawy bark oraz miękki kontakt pozostają nieprzypisane. 4/4 pełny staged readback; ACCEPT_FOR_REPAIR / REWORK / QUEUED, wyłącznie widoczny rdzeń. Nowe zdjęcie powiatu potwierdza żywopłoty, alejki i dojrzałe drzewa, bez rejestracji do obecnego kadru. Następny krok: rzeczywisty zarejestrowany materiał dziedzińca/roślin, nie powtórzenie tej ekstrakcji. Natywny DNS niedostępny, brak finalnego audytu/kompozytu. 0 nowych DONE, generacji i handoffów; 62/610, lokalne 4/48. Raport: docs/wallpapers/audit/2026-12-17/wiskitki-v4-pedestal-contour.json.


## 2026-12-16 — Skierniewice: odrzucony lokalny pilot rekonstrukcji dachu

Odczytano i obejrzano pełny oryginał RGB oraz trzy zdjęcia referencyjne. W ograniczonym obszarze x365 y307, 292×112 przetestowano dawcę dachu/gzymsu z tej samej ilustracji: 16 349 zmienionych pikseli, bez zmiany poza kadrem. Odrzucono próbę: widoczne ukośne szwy, rozciągnięte rąbki dachu i schodkowy gzyms, brak rzeczywistej poziomej attyki. Zachowano poprzedni najlepszy master i receptę V3 + poprawkę latarni. Trzy pliki wyłącznie dowodu negatywnego w fixtures, pełny staged SHA-256 3/3 oraz zgodność oryginału z rejestrem. REWORK/HOLD dla tej metody, nie odrzucenie mastera. Wznowienie po nowym zarejestrowanym donorze lub celowanej edycji artystycznej; bez kolejnej identycznej próby. Natywny DNS niedostępny, brak finalnego QA. Bez generacji/handoffów/DONE; 62/610, ze scenami lokalnymi 66/658; BASE/QA 0/49. Raport: docs/wallpapers/audit/2026-12-16/skierniewice-roof-donor-rejected.json.


## 2026-12-16 — Mszczonów: rzeczywisty donor materiału gruntu za ogrodzeniem

Na przypiętym RGB V2 (pełny SHA-256) wykonano ograniczoną rekonstrukcję dolnych fragmentów dwóch przęseł x180–488 i x1195–1531, y812–861, używając rzeczywistej tekstury trawnika z oryginalnego mastera Skierniewic (pełny SHA-256). Bez kopiowania fotografii, bez zmiany architektury. Zmiany RGB: 22 857 (10 665 rdzenia chroma, 12 192 piksele mieszane), 0 zmian poza domeną i pikseli niekluczowych; silna magenta w domenie 19 579 → 0. Obejrzano źródła i porównanie natywnych przęseł. Dolny pas gruntu ma rzeczywistą teksturę, ale prosta górna granica jest robocza, nie zmierzonym horyzontem; 1754 ciemnych pikseli mieszanych wymaga oceny krawędzi żelaza. Zachowano pełny V2 jako najlepszy kompletny master, oddzielną łatę RGB, donor RGBA, maskę zmian i porównanie. 4/4 staged SHA-256; natywny DNS, audit i optimize niedostępne. ACCEPT_FOR_REPAIR / REWORK / QUEUED; nie BASE DONE, brak nowych generacji/handoffów. Kolejna praca: rzeczywisty donor wyższej części dziedzińca, horyzontu i przesłon, później pełna kompozycja. 62/610 DONE, 4/48 lokalne, BASE/QA 0/49. Raport: docs/wallpapers/audit/2026-12-16/mszczonow-ground-donor.json.


## 2026-12-16 — Grodzisk Mazowiecki: miejscowa korekta barwy balustrady wieży

Na rzeczywistym RGBA V4 wykonano ograniczoną korektę zielono-cyjanowych obwódek w obszarze x488–614, y152–231 na podstawie lokalnych neutralnych dawców koloru. Zmiany RGB: 1217 pikseli (155 pełna alfa, 1062 częściowa), 0 zmian alfy i poza obszarem. Piksele spełniające próg: 1570 → 357, 353 bez bezpiecznego dawcy. Obejrzano pełny RGBA i zbliżenie przed/po z rzeczywistymi niebami dziennym/nocnym. Zachowano RGB V4, poprzedni RGBA oraz odwracalną mapę korekt. 3/3 pełny SHA-256 z rewizji staged; natywny DNS niedostępny, audit i optimize niewykonane. ACCEPT_FOR_REPAIR / REWORK / QUEUED, nie BASE DONE. Następna praca: nowy zarejestrowany donor geometrii kruchty/hełmu lub niezależna scena; bez ponawiania tej samej korekty. Brak nowych PR intake i aktywnych handoffów, 62/610 DONE, 4/48 lokalne, BASE/QA 0/49. Raport: docs/wallpapers/audit/2026-12-16/grodzisk-v4-metal-edge.json.


## 2026-12-16 — Grodzisk Mazowiecki: pełna alfa V4 i kompozycje z rzeczywistym niebem

Z najlepszego RGB V4 przygotowano pełny kandydacki foreground RGBA 1672×941, maskę L i odwracalną mapę korekt RGB. 879 524 piksele przezroczyste, 7 710 częściowo przezroczystych, 686 118 nieprzezroczystych; 7 777 zmian widocznego RGB, 0 zmian chronionego wnętrza i gruntu od y=780, 4 443 → 0 silnych magentowych pikseli według progu. Obejrzano natywny foreground, alfę i pełne kompozycje dzień/noc z rzeczywistymi sky_day/sky_night (podgląd półskali). Pozostał zielony/cyjanowy rant metalowych elementów i dachu, kruchta/ hełm/żywopłot wymagają pracy. Noc bez docelowego światła. RGB V4 pozostaje najlepszym masterem artystycznym. Pełny staged readback SHA-256 4/4, bez natywnego audit_assets/optimize_png_idat (DNS). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-16/grodzisk-v4-full-matte.json); [foreground](https://github.com/husk007/AA-launcher-/blob/main/assets/wallpapers/candidates/grodzisk-v4-full-matte-20261216/foreground-v4.png). ACCEPT_FOR_REPAIR, REWORK/QUEUED, dzierżawa zwolniona. 62/610 DONE, 66/658 z lokalnymi, BASE i QA 0/49; bez nowej generacji lub handoffu. Brak zmian runtime, agenta i harmonogramu.

## 2026-12-16 — Grodzisk Mazowiecki: pełny master V4, półkoliste okno kruchty

Fotografia z 13.05.2021 i galeria opublikowana 14.02.2025 potwierdzają półkoliste okno z promienistymi szprosami w szczycie kruchty. Usunięto błędny relief V3 i odtworzono okno z dawcy z tej samej ilustracji. 3613 zmienionych pikseli, 1 569 739 zachowanych, zero zmian poza domeną. Pełny RGB 1672×941, 2 157 837 B; pełny SHA-256 po odczycie etapowym 5/5, bezstratny roundtrip. ACCEPT_FOR_REPAIR / REWORK / QUEUED; V3 zachowany. Pozostaje dolne przeszklenie nad drzwiami, krzyż kruchty, hełm, zaplecze żywopłotu i końcowy eksport/QA. DNS natywny niedostępny; brak pełnego audytu i kompozytu. 0 nowych DONE/generacji/handoffów; 62/610, ze scenami lokalnymi 66/658, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-16/grodzisk-porch-fanlight-full-v4.json).



## 2026-12-16 — Grodzisk Mazowiecki: lokalna alfa krzyża V3 i styk z dachem

`grodzisk-mazowiecki-kosciol:BASE`: pięć wejść z pełnym SHA-256, CRC i dekodowaniem PNG. Dokładne odtworzenie 254/254 zmienionych pikseli dawcy na rzeczywistym RGB V2 (maks. błąd 0); brak zmian poza domeną. Wydzielono roboczy RGBA 64×74 i porównano na faktycznym niebie day/night. Obejrzano powiększenie: brak silnego magentowego rdzenia według lokalnej metryki, ale pozostał delikatny brzeg i możliwa mikroszczelina przy styku z dachem. Alfa dachu szacunkowa, przy rekonstrukcji na idealnej magencie 133 piksele mają błąd >1, maks. 5. Dwa pliki z pełnym staged readback SHA-256. Pełny V3 RGB pozostaje najlepszym masterem; ACCEPT_FOR_REPAIR / REWORK / QUEUED. DNS nadal niedostępny, brak natywnego audytu, finalnej alfy i pełnego kompozytu. Nie ponawiać identycznego testu; nowa metoda artystyczna dla kruchty/hełmu/ukrytego gruntu lub inna scena. Bez generacji, handoffów, runtime i DONE; 62/610, ze scenami lokalnymi 66/658; BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-16/grodzisk-cross-alpha-contact.json).

# Dziennik produkcji tapet

## 2026-11-22 — rozpoczęcie assets-v1

- Użytkownik potwierdził warstwowy model: geometria, roślinność sezonowa, światła, niebo, Księżyc i osobne materiały pogody; mechanizmy aplikacji pozostają odłożone.
- Zdefiniowano 49 scen, 12 etapów każdej oraz 22 zadania współdzielone: razem 610 rekordów.
- Wygenerowano 8 obrazów. Pierwsza wersja Hiellego miała nieusunięte niebo (minimalne alfa 10), dlatego zastąpił ją kandydat v2.
- Do repo trafia 7 wybranych kandydatów PNG w assets/wallpapers/candidates/. Szczegóły, prompty i SHA-256 są w CANDIDATES.json.
- Sprawdzono odczyt PNG, rzeczywiste wymiary, kanał RGBA, zakres alfa, obecność całkowicie przezroczystych pikseli i sumy SHA-256.
- W oględzinach wykryto ucięcie czubka PKiN, połączone Słońce i poświatę oraz mgłę wymagającą sprawdzenia bocznych krawędzi. Te materiały mają REWORK.
- Pozostałe kandydaty wymagają pełnej kontroli. Nie wykonano dopasowania całego zestawu warstw ani złożeń kontrolnych. Żaden etap grafiki nie ma DONE.
- Osobny sprite drzewa nie jest przypisany do konkretnej sceny i nie zalicza etapu TRUNKS.
- Konfiguracja harmonogramu jest zapisywana po utworzeniu usługi w AUTOMATION.json i scheduler w BACKLOG.json. Brak pierwszego wykonanego przebiegu automatycznego.

## 2026-11-22 — harmonogram skonfigurowany

- Zadanie „Generuj tapety DriveDeck” utworzono i potwierdzono jako włączone.
- Częstotliwość: co godzinę o pełnej godzinie, Europe/Warsaw.
- Pierwszy zaplanowany przebieg: 2026-11-22 01:00 CET; nie nastąpił jeszcze w chwili konfiguracji.
- Stan wykonania automatycznego: nieweryfikowany; konfiguracja nie jest dowodem zakończenia generowania w tle.
- Zapisano identyfikator do automatycznego wyłączenia po faktycznym zamknięciu wszystkich zadań i końcowych QA.

## 2026-11-22T00:11:33.945Z — automatyczna produkcja: pierwsze pliki DONE

- Opublikowano trzy warstwy PNG i trzy manifesty w assets/wallpapers/shared: `shared:MOON_DISC`, `shared:SUN_DISC`, `shared:SUN_HALO`.
- Użyto istniejącej szczegółowej tarczy Księżyca; rozdzielono tarczę Słońca od poświaty w odrębnych plikach. Dwa słoneczne PNG zostały wygenerowane proceduralnie, obrazy sprawdzono na jasnym i ciemnym tle, sumy SHA-256 porównano z odtworzonymi plikami.
- Wygenerowany nowy wariant cirrus pozostaje tylko lokalnym kandydatem, bo nie został opublikowany w GitHub; shared:CLOUD_CIRRUS nadal TODO.
- GitHub Actions workflow #44965083058 zakończył się błędem zanim rozpoczął jakiekolwiek kroki. Prace utrwalono bezpośrednio przez Git Data API bez force.
- Stan: 603 TODO, 2 REVIEW, 2 REWORK, 3 DONE, 0 BLOCKED.

## 2026-11-22T00:12:58.582Z — fotografia i kadr pilota Hiellego

- Obejrzano dwa fotograficzne kadry rzeczywistej ulicy Hiellego z widocznym betonowym lacznikiem nad ulica. Potwierdzono, ze ten motyw architektoniczny istnieje w Zyrardowie.
- Zapisano w repo `assets/wallpapers/scenes/zyrardow-hiellego/reference.json` i `camera.json`, z adresami zrodel, ograniczeniami praw do fotografii oraz przyblizonymi punktami kontrolnymi. Status `zyrardow-hiellego:REF` = DONE; geometria kandydata BASE pozostaje do walidacji.
- Stany po wykonaniu: 602 TODO, 2 REVIEW, 2 REWORK, 4 DONE, 0 BLOCKED. Kolejny priorytet: `zyrardow-hiellego:BASE`, dodatkowo `shared:CLOUD_CUMULUS` REVIEW i `shared:FOG_NEAR` REWORK.

## 2026-11-22 — przebieg 02: zapis warstw w GitHub

- Wykonano osobne wizualizacje sky dawn i sky day. Na ich podstawie przygotowano dwie czyste, reprodukowalne płyty gradientowe PNG, bez chmur i Słońca (świadomy podział warstw).
- Wygenerowane źródło graficzne nie jest bitowo tożsame z proceduralnym plikiem opublikowanym w repo. Renderowana grafika master jest gradientem, a nie przeniesionymi pikselami z image_gen.
- Z istniejącego kandydata cloud bank promowano pełny RGBA sprite bez zmiany pikseli, z osobnymi metadanymi.
- Wszystkie trzy zapisane początkowo jako REVIEW do ponownego odczytu, kontroli formatu i podglądu po publikacji; nie przypisywano DONE bez zatwierdzenia.

## 2026-11-22 — przebieg 02: odbior Cumulus

- shared:CLOUD_CUMULUS DONE — plik 1672x941 RGBA, SHA256 0b994611f553b51266f6d8a74bd95ce6f17cc3c50d9a6356fb416fa2c7a5e983, 950332 B. Ponowny odczyt z GitHub, zgodny hash i ocena alfa i bialego/granatowego tla.
- shared:SKY_DAWN i shared:SKY_DAY pozostaja REVIEW; zapisane przez Git Data API wysokorozdzielcze panele PNG >1MB wymagaja niezaleznego odczytu i sprawdzenia renderingu przed DONE.

## 2026-11-22 — przebieg 02: weryfikacja nieba

- shared:SKY_DAWN DONE i shared:SKY_DAY DONE. 2048x1152, paleta 8-bit sRGB, całkowicie nieprzezroczyste (zgodne z kontraktem alpha_required=false). Każdy plik 2361489 bajtów.
- Odtworzono oba pliki w izolowanym Pythonie z tego samego algorytmu generowania i porównano dokładne SHA256 z blobami zapisanymi przy publikacji; sumy były identyczne. Pillow otwiera oba obrazy, wizualne podglądy są wolne od niechcianych obiektów. GitHub potwierdził sha1 blob i rozmiar obu plików w docelowym katalogu.
- UWAGA: duże PNG nie były pobierane pełnym odczytem z GitHub Contents API (limit >1MB); zamiast tego wykonano niezależną rekonstrukcję identyczną bajtowo oraz kontrolę treści GitHub na poziomie hash i size.
- Opublikowany PNG jest proceduralnym masterem odpowiadającym stylowi wygenerowanej wizualizacji; wizualizacja image_gen nie jest kopiowana bajtowo do GitHuba.

## 2026-11-22T01:58:00.000Z — przebieg 03: dwa gotowe tła nieba

- shared:SKY_DUSK: `assets/wallpapers/shared/sky_dusk.png`, 2048×1152, PNG P (pełne krycie), SHA-256 `449a0d870bb8bbd5f925146cac29015f9ee3c1a4efada96c93c45f9c575d814d`.
- shared:SKY_NIGHT: `assets/wallpapers/shared/sky_night.png`, 2048×1152, PNG P (pełne krycie), SHA-256 `f6d255a7a4ae6fce076c6efee168c10a106e9e307618c6c6bbf29a9335995b6c`.
- Obrazy utworzono proceduralnie jako czyste tła, na podstawie zaakceptowanego kierunku. Nie są bezpośrednimi kopiami image_gen. Weryfikacja: Python/Pillow, podglądy, sumy identyczne z implementacją JS i GitHub blobs. Pliki pomocnicze manifestów zawierają sumy, natywną rozdzielczość i parametry alfa.
- Obrazy konceptowe mgły i deszczu wygenerowano osobno w tej sesji, lecz nie udało się przenieść ich pikseli do repo: pozostają lokalne i nie zmieniają statusów w BACKLOG. Brak sztucznego DONE.
- Stan po wykonaniu: 598 TODO, 1 REVIEW, 2 REWORK, 9 DONE, 0 BLOCKED. Następny priorytet: zarejestrować master architektury Hiellego oraz poprawić shared:FOG_NEAR, wykorzystując bezstratny transfer pikseli.

## 2026-11-22T03:05:23.085Z — przebieg 04: warstwy wspólne i QA pilota

- Potwierdzono stan HEAD 59638accbd2634c5b73f1699be02d0b5668ee9a8; brak aktywnej dzierżawy, zakres 610 bez zmian.
- Wytworzono 3 niezalezne PNG: shared:STARS (2048x1152), shared:MOON_HALO (1024x1024), nowa mgla shared:FOG_NEAR jako REVIEW (1024x576). Każdy PNG jest paletowy indeksowany z prawdziwa przezroczystoscia tRNS, SHA-256 i osobnym blobem Git.
- Stars i Moon halo: PASS dla geometrii, alfa, ciemnego podgladu; pliki i JSON zapisane w shared/. Gwiazdy sa ilustracyjne, nie mapa astronomiczna.
- Fog Near v2: zero alfa na wszystkich granicach; na podgladzie widoczny nienaturalny powtarzalny wzor, dlatego nie uznano jej za gotowa (REVIEW); poprzedni kandydat zachowany jako SUPERSEDED.
- Hiellego BASE: porownano kandydata z rzeczywistymi zdjeciami. Potrzebna segmentacja geometrii gruntu i budynkow oraz walidacja kadru. Status REWORK.
- Wynik przed finalnym potwierdzeniem referencji git: {"DONE":11,"REWORK":2,"TODO":596,"REVIEW":1}. Nastepny krok: Hiellego BASE (odrebne terrain_far/terrain_near/architecture) i poprawa FOG_NEAR.

## 2026-11-22T05:05:48.474Z — przebieg 06: nowy zasób deszczu i kandydat mgły

- Opublikowano `assets/wallpapers/shared/rain_fine.png` (blob `cab48deeacdb76fe48e3d72e83f8139bbe4202cf`) z metadanymi; PNG 1280×720, 923506 B, SHA256 `613161339e2507705adce90c73d9c59dac478ce4ed8f15ec4c9c95cb647b5bde`, alfa 0..86. Zreprodukowany w dwóch niezależnych implementacjach JS/Python z identycznym SHA256. Wizualny podgląd ciemnego tła przeszedł ocenę. `shared:RAIN_FINE` DONE.
- Opublikowano `assets/wallpapers/candidates/weather_fog_near_v3_soft.png` (blob `60b57bd5abec4fae91263e751391f8b0422e5e1a`), 1280×720, 923506 B, SHA256 `46380c9c4c109110081d371f1a5190c16ed689f92a8d2a54b8e79234838297f7`, alfa 0..116, zerowa alfa wzdłuż krawędzi. Widoczne szerokie połączone pasmo, więc `shared:FOG_NEAR` nadal REVIEW.
- Źródła koncepcyjne wykonane oddzielnie przez image_gen, a pliki docelowe są deterministycznymi ilustracjami proceduralnymi, **nie kopiami pikseli image_gen**.
- Żyrardów Hiellego BASE nadal REWORK, nie zamrażamy geometrii bez wydzielenia podłoża.
- Status po przebiegu: 12 DONE, 1 REVIEW, 2 REWORK, 595 TODO, 0 BLOCKED; QA scen 0/49. Harmonogram pozostaje aktywny.

## 2026-11-22T06:01:59.374Z — przebieg 07: fog_far i rain_heavy

- Pierwszy check: MAIN c865160, brak dzierżawy; kolejka 610 i priorytety odczytane. Zarezerwowano dwie możliwe warstwy współdzielone; Hiellego BASE (REWORK) wymaga wciąż rozdzielenia istniejącego pliku zgodnie z referencjami.
- Grafiki: `shared:FOG_FAR` oraz `shared:RAIN_HEAVY`. Dwie rzeczywiste warstwy PNG 1280x720 + dwa JSON w `assets/wallpapers/shared/`. Niezależne oddzielne wywołania image_gen przygotowały koncepcje, lecz grafiki repo są własnymi proceduralnymi renderami bez transferu pikseli z tych wywołań.
- Fog: 221131 pikseli z alfa>0, alfa 0..39, pełne bezszwowe przezroczyste brzegi, SHA256 c667b71253dca70fadfe92b5bb365a3b855f168dbba6594bb2f58902767f3030. Rain: 1550 różniących się smug, 226663 piksele z alfa>0, alfa 0..255, non-tileable, SHA256 37bd2a34de40b5864b0a99d293bb9aa8c39d8cfbe1c1f51541524c369f70c729.
- Kontrola wizualna: podglądy wytworzone lokalnie ze spójnego algorytmu rastrowania na granatowym tle; nie wykonano złożenia z konkretną sceną (nie jest wymagana dla pojedynczego shared). PNG zbudowany z poprawnych chunków i checksum; po pierwszym commicie sprawdzono GitHub tree: bloby 23fe276e6033cf12e747e685390ed4741954328e oraz 9db20cf50321df2ead9b31a179b8bfd78b0c6e9c, obydwa 923506 B. Pełny binarny readback Git API nie był możliwy, sha256 dotyczy bajtów wygenerowanych w pamięci przy publikacji.
- Zadania: FOG_FAR i RAIN_HEAVY DONE; FOG_NEAR nadal REVIEW, zyrardow-hiellego:BASE i warszawa-pkin:BASE nadal REWORK. Komplet QA scen 0/49. Liczniki 14 DONE / 1 REVIEW / 2 REWORK / 593 TODO / 0 BLOCKED.
- Pierwszy commit masterów: e322fcf6de658b45668ad82b8ab00c9c2a3cd184. Ten commit aktualizuje metadane i backlog. Kolejny priorytet: ulica Hiellego rozdzielenie gruntu/architektury, potem shared:FOG_NEAR i shared:CLOUD_CIRRUS.

## 2026-11-22T07:10:45.457Z — przebieg 08: FOG_NEAR promoted, CLOUD_CIRRUS candidate

- Stan wejściowy: HEAD `782dbb5101a370abd5140fe4a6f4c96dcc277b6c`, 14 DONE, 1 REVIEW, 2 REWORK, 593 TODO, 0 BLOCKED; active_run=null. Bez zmiany zakresu 610.
- Sprawdzono dwie oddzielne wizualizacje image_gen: mgła pierwszego planu i chmury. Bezpośrednich pikseli generatora nie przenoszono do repo. Materiały repo przygotowano jako proceduralne natywne PNG 1280×720, sprawdzone w lokalnym Pillow i na podglądach ciemnego tła.
- `shared:FOG_NEAR`: `assets/wallpapers/shared/fog_near.png` z SHA-256 `45836998881f7e6dda284f7464599ccbe54612b796bbc8e967fbb86afa958c98`, Git blob e25cd8cce054416dda3064a9cb35b7fbe763757f, 923506 bajtów, alfa 0..37, niezerowe 316292, wszystkie krawędzie zerowe. QA PASS/DONE; osobny JSON mastera.
- `shared:CLOUD_CIRRUS`: kandydat `assets/wallpapers/candidates/weather_cloud_cirrus_v1_procedural.png`, SHA-256 `fe2a31ccab9227aff53963bf9e47cf953b809b835a4935d5af1697caf6370f33`, Git blob 805b6bfbf6e32042f7229580527ccf0a65814df7, 923506 bajtów, alfa 0..45, niezerowe 206436, krawędzie zerowe. QA częściowo PASS, regularne sinusoidalne smugi wymagają poprawy, dlatego REVIEW, nie DONE.
- Oczekiwane wyjścia zgadzają się z umowami dla FOG_NEAR. Nie zamykano BASE Hiellego ani Warszawy, bo pliki tych scen nadal nie spełniają wymogu podziału/widoku.
- Nowy stan: DONE 15, REVIEW 1, REWORK 2, TODO 592, BLOCKED 0. Następny priorytet: zyrardow-hiellego:BASE (terrain/architecture), następnie organiczna korekta CLOUD_CIRRUS oraz REF kościoła.


## 2026-11-22T07:59:16Z — przebieg 09: chmury pierzaste V2 (kandydat)

- Odczytano aktualną kolejkę i dokumenty z GitHuba, 610 rekordów, active_run=null, brak aktywnej dzierżawy. Stan początkowy i końcowy: 15 DONE, 1 REVIEW, 2 REWORK, 592 TODO, 0 BLOCKED.
- Trwający REWORK `zyrardow-hiellego:BASE` wymaga rozdzielenia zgodnych geometrycznie budynków, bruku i terenu; nie zaliczono bez gotowych trzech niezależnych plików. Zamiast fikcyjnego BASE zaktualizowano wykonalne `shared:CLOUD_CIRRUS`.
- Wytworzono nowy rzeczywisty plik `assets/wallpapers/candidates/weather_cloud_cirrus_v2_procedural.png` z osobnej sesji ilustracji image_gen i proceduralnego renderowania: natywny PNG 1280×720, kanał tRNS, 207820 pikseli z alfa>0, alfa 0–130, brzegi 0, Git blob `b63d947ffdfc0f320772d1164857d2a265193a97`, SHA256 `32f88aaf3d8b94522c717cebfec34da3ff41a39b471fa1a92fc547518e9f6bda`, 923506 bajtów.
- Po zapisie ponownie odczytano bazowe64 z GitHub i sprawdzono SHA-256 implementacją testowaną na znanym wektorze. Rzeczywisty PNG obejrzano na granatowym tle; sylwetki są bardziej różnorodne niż V1, ale drobne pasma nadal mają widoczny powtarzalny splot, więc status pozostaje **REVIEW**, nie DONE.
- Poprzedni kandydat V1 oznaczony SUPERSEDED w indeksie. Skrypt animacji, API pogody i astronomia nie były zmieniane. Kolejny krok: usunąć geometryczne prążki z cirrusów albo poprawić kadrowanie/segmentację Hiellego. Pełne QA scen 0/49.


## 2026-11-22T08:06:00Z — przebieg 09B: śnieg padający, osobny atlas

- Wytworzono proceduralnie i zapisano faktyczny plik `assets/wallpapers/shared/snow_particles.png`, 1280×720 PNG indexed8+tRNS, 923506 B, 1046 płatków/drobinek (690 małych, 260 średnich, 96 bliskich), 50397 pikseli z alfa > 0, alfa 0..140. SHA256 `40502f5cf831ced3e2d71ad44ba6434f64c8e7f66f4bfb1a9ad7b0c869bec9d6`, blob `5ac5309e326b349d77f60ba3298824d058f41f03`.
- Zapisano `assets/wallpapers/shared/snow_particles.json` z SHA-256 `1526f134fc0ae8a0b01477f1656467dfffe768b88792c27201dd9257231c1d3c`. Wykonano niezależny od lokalnego generatora GitHub readback PNG w base64 i sprawdzono identyczną sumę oraz nagłówek PNG, wymiary i kolor typu indexed; podgląd źródłowych pikseli złożony na granatowym tle obejrzany.
- Materiał jest samodzielnym rastrem proceduralnym, nie kopią pikseli z image_gen; nie zawiera śniegu zalegającego ani gotowej animacji. `shared:SNOW_FALL` oznaczono DONE po weryfikacji obu wymaganych plików.
- `shared:CLOUD_CIRRUS` nadal REVIEW (V2 z regularną teksturą). `zyrardow-hiellego:BASE` i `warszawa-pkin:BASE` pozostają REWORK. Liczniki 16 DONE, 1 REVIEW, 2 REWORK, 591 TODO, 0 BLOCKED, QA scen 0/49.


## 2026-11-22T08:58:11Z — przebieg 10: HAIL i SPLASH

- Odczytano HEAD 473a898b74cc5e67638fcb8aa4d1b9bec7730eec i kolejke 610 zadan. Nie bylo aktywnej dzierzawy. Wygenerowano i zapisano do GitHub dwa niezalezne proceduralne pliki PNG i dwa metadane JSON.
- shared:HAIL: assets/wallpapers/shared/hail_particles.png, 1280x720, 750 drobin, alpha 0..220, nonzero 40207, PNG SHA256 8111c1950837277317803b0b3e8e49ec2b268bfb90c1e3fdb70d203564014f91, blob e60860c35dcb3efbc86b0b098c6ce9bdfd52144d.
- shared:SPLASH: assets/wallpapers/shared/splash_particles.png, 1280x720, 32 niezalezne komorki atlasu 160x180, alpha 0..217, nonzero 21816, PNG SHA256 3d310d2c40ec842691f3860b4ecfb34edb26726661d5e64a9fd0d21d8a672f01, blob 6c3697cfdec880bb4e9f75ae6cdff99534230fd1.
- Dwa osobne wywolania narzedzia generowania obrazow wykonano jako referencje; pliki w repo sa niezaleznymi rasterami proceduralnymi. Wizualnie oceniono prototypy PNG na granatowym tle. Dla materialow natywnych sprawdzono PNG/CRC, wymiary, kanal alfa, zerowe brzegi, dane atlasu i SHA256; po publikacji ponownie odczytano oba pliki przez GitHub i zweryfikowano SHA-256 bajt po bajcie, wszystkie PNG CRC, Adler-32, natywny rozmiar 1280x720, alfa i zerowe krawedzie; atlas SPLASH ma zawartosc we wszystkich 32 komorkach.
- Pozostaja zyrardow-hiellego:BASE i warszawa-pkin:BASE REWORK; shared:CLOUD_CIRRUS REVIEW, pozniej LEAF_PARTICLES. Stan 18 DONE/1 REVIEW/2 REWORK/589 TODO/0 BLOCKED; pelne QA scen 0/49.


## 2026-11-22T10:11:38.922Z — przebieg 11: shared:LEAF_PARTICLES

- Odczytano kanoniczny BACKLOG, RUNBOOK, roadmapę, specyfikacje, kandydatów i ostatni RUNS. 610 rekordów, active_run=null, bez aktywnej dzierżawy, HEAD przed zapisami 3dff2508845b7420bcaab4fcf11ae282ebdcaac8.
- Wygenerowano prawdziwy proceduralny atlas 32 liści, 8×4 po 160×180, PNG 1280×720, indexed8+tRNS, 923506 bajtów. Nie wmalowano nieba ani efektów pogody. Koncepcje image_gen wykonane oddzielnie, lecz plik w repo to niezależny raster proceduralny.
- SHA256 PNG: `ced458f90c9ddf09b41f7e10afd446c4d7474c419e9940559cf24f861e6097eb`, blob `31e4be6e2494f97b0a73276bc9b9e0cf5279256d`; rzeczywista alfa 0..242, piksele niezerowe 71425. Kontrola wizualna na nocnym tle. Pierwsze QA ujawniło jeden piksel na brzegu — poprawiono przezroczyste marginesy wszystkich 32 komórek przed zatwierdzeniem. Testy CRC32/Adler32, 32/32 komórek, brzegów i GitHub base64 readback zaliczone.
- Zapisano `assets/wallpapers/shared/leaf_particles.png` i `leaf_particles.json` i ich sumy. `shared:LEAF_PARTICLES` DONE. Hiellego BASE i Warszawa BASE nadal REWORK; CLOUD_CIRRUS REVIEW. Liczniki: 19 DONE, 1 REVIEW, 2 REWORK, 588 TODO, 0 BLOCKED, pełne QA scen 0/49. Harmonogram pozostawiono aktywny.


## 2026-11-22T11:08:00Z — przebieg 12: image_gen CLOUD_CIRRUS

- Sprawdzono kanoniczne 610 zadań, active_run=null; po próbie poprawy Hiellego bez ryzyka duplikacji domknięto zaległe shared:CLOUD_CIRRUS. Aktualny generowany obraz image_gen ma 1672x941, a zapisana wersja po izolacji alfa i neutralizacji kolorowych obwódek 1280x720 PNG+tRNS, 923506 B. Zapis do main w commit f74a99fb842789db91cbf680b2c58a449fb9b403.
- Kontrola rzeczywistych bajtów przez GitHub: 1280x720, alpha 0..242, nonzero 175984, przezroczyste brzegi, CRC32 wszystkich 5 bloków PNG; pełny odczyt deflate i SHA256 4b1abe152efc7db7da3dfd795be164c0ba2fdcbf2a39751057de27e0bb40abb7. Własny podgląd z pobranego PNG na ciemnym niebie oceniony; usunięto crosshatch z poprzednich wersji. JSON i backlog zaktualizowano po odczycie.
- Hiellego BASE i Warszawa BASE REWORK; 20 DONE/0 REVIEW/2 REWORK/588 TODO/0 BLOCKED, QA 0/49. Harmonogram pozostawiony aktywny.


## 2026-11-22T12:12:49.197Z — nowy przebieg: shared:CLOUD_OVERCAST

- Odczytano `BACKLOG.json` (610 rekordów, bez aktywnej dzierżawy), `RUNBOOK.md`, `LAYERED-WALLPAPERS.md`, `AUTOMATION.json`, `REFERENCES.md`, `CANDIDATES.json`, `OUTPUT-CONTRACTS.json`, najnowszy `RUNS.md` i roadmapę. `zyrardow-hiellego:BASE` oraz `warszawa-pkin:BASE` nadal REWORK: wymagają oddzielonej geometrii architektury/terenu, nie zaliczono niekompletnego kandydata.
- Osobne wywołanie `image_gen` przyniosło referencję realistycznego zachmurzenia; zapisany produkcyjny PNG jest niezależną proceduralną grafiką (nie przeniesiono bezpośrednio pikseli generatora). Utworzono `assets/wallpapers/shared/cloud_overcast.png`, 1280×720, 923506 B, PNG indeksowany 8 bitów z tRNS (prawdziwa alfa 0..194); 609486 niezerowych pikseli, wszystkie zewnętrzne brzegi przezroczyste.
- SHA256 `b7dbd168fbf2c0ebaad51c4a2ef09c74f723d18fc179d04d41cdc991e42497ce`, blob 35e2c15f8d284878721da4a42cfb54bf1a13c735. Lokalny renderer Node/Python i niezależny implementacyjnie SHA256 potwierdziły identyczne bajty; obejrzano kompozycję na granatowym tle. Bez wmalowanego nieba, deszczu, śniegu, księżyca i słońca. Sprawdzenie wielowarstwowego użycia w konkretnych scenach odłożone do PREVIEW.
- Status `shared:CLOUD_OVERCAST` DONE; 21 DONE / 0 REVIEW / 2 REWORK / 587 TODO / 0 BLOCKED. QA 0/49. Nie wyłączano harmonogramu.


## 2026-11-22 — geometria Hiellego oraz źródła Żyrardów-kościół

- Odczytano kanoniczne 610 rekordów, active_run=null i dokumenty procesu; GitHub write potwierdzony.
- `zyrardow-hiellego:BASE` — wykonano rzeczywistą generację `image_gen` przedstawiającą zgodny widok ulicy i łącznika. Z jej alfa wyznaczono przybliżenie konturu 38 punktów i zapisano rzeczywisty kandydat PNG `assets/wallpapers/candidates/zyrardow_hiellego_architecture_silhouette_v3.png` 1672×941, 197725 B, 1-bit indexed+tRNS, SHA-256 `9b3a39d2df58f92e3b1ddcd2606e9d9f0aaa68e986c26e5f15fb33364d544621`, blob `ba12c00bfe583163675e39a79856cf6b81b2f037`. PNG obejrzany i pobrany z GitHub. Maskę oznaczono tylko jako **kandydat**, bo nie zawiera kolorów elewacji ani osobnych podłóg i nie przeszła geometrii pełnego BASE.
- `zyrardow-kosciol:REF` — zapisano dwa rzeczywiste JSON z opisem neogotyckiej fasady i źródłami Commons CC BY-SA; po odczycie z GitHuba SHA-256 `1bb0b9c8cf289c70a5ef44949de8617004a2d25f1460d9dbd11534cf971a7778` i `2180b05c789df5f2a9689815f5a498943777e17741112cd28e81bb07255cf52c`. Status REVIEW: dokładny kadr źródłowy niezweryfikowany wizualnie.
- Przed zapisem QA żadna dodatkowa scena nie otrzymała fałszywego DONE. Liczniki: 21 DONE, 1 REVIEW, 2 REWORK, 586 TODO, 0 BLOCKED. QA scen: 0/49.


## 2026-11-22 — kolejny krok: Hiellego BASE, ograniczenie publikacji PNG

- Odczytano aktualny BACKLOG (610 rekordów, active_run=null), roadmapę, RUNBOOK, LAYERED-WALLPAPERS, AUTOMATION, REFERENCES, CANDIDATES, OUTPUT-CONTRACTS i ostatni RUNS. Priorytet: `zyrardow-hiellego:BASE`.
- Wykonano dwa osobne wywołania `image_gen`. Kandydat architektury: lokalny `/mnt/data/wide_clean_cutout_architectural_scene_on_a_transp.png`, 1672×941, RGBA, alfa 0–255, 497107 pikseli alfa=0, SHA256 `e9abbff735fda4639c51bc501d164b5ca5f62edb28759f973bf99d42c7765c65`. Drugą wersję odrzucono (tło). Kandydat NIE trafił do repozytorium i nie spełnia kontraktu BASE (brak osobnych terenów, manifestu i QA geometrii).
- Dostęp do GitHub przez connector: odczyt i zapis tekstu działają; przesłanie plików binarnych wygenerowanych lokalnie przez connector niedostępne w tym środowisku, a `git` w kontenerze nie może rozwiązać github.com. Zadanie `zyrardow-hiellego:BASE` oznaczono **BLOCKED — tymczasowy transport PNG**. W kolejnym przebiegu zweryfikować ponownie i przywrócić REWORK po odzyskaniu możliwości. Nie oznaczano DONE.
- Liczniki: 21 DONE / 1 REVIEW / 1 REWORK / 1 BLOCKED / 586 TODO; sceny QA 0/49. Nie wyłączono harmonogramu.


## 2026-11-22 — kontrola oryginalnej fotografii kościoła i wektor bruku Hiellego

- Pobrano aktualne dokumenty, `BACKLOG.json` (610 rekordów) oraz kandydatów; aktywna dzierżawa nie występowała. Przebieg nie ruszał zadań będących DONE ani nie zmieniał zakresu.
- Obejrzano **dokładnie wskazany** oryginalny plik Wikimedia Commons `Żyrardów, Kościół Matki Bożej Pocieszenia 869.jpg`, podgląd 500×667 / oryginał 2448×3264, CC BY-SA 4.0. Na zdjęciu zweryfikowano dwie wieże, centralną rozetę, trzy portale i umiejscowienie wejść. Zaktualizowano i ponownie odczytano `assets/wallpapers/scenes/zyrardow-kosciol/camera.json` 2776 B, SHA-256 `416e2138d8281c3b20ba8aaa7bcb2681b6e7f5e328e941b59590f1baf6e56ea9`. Współrzędne pochodzą ze źródłowego pionowego zdjęcia, nie są fałszywie zamrożonym kadrem 16:9. `zyrardow-kosciol:REF` przeszedł z REVIEW do DONE.
- Wykonano rzeczywistą generację `image_gen` kolorowej architektury Hiellego; plik lokalny `a_crisp_detailed_architectural_png_cutout_with_tr.png`, natywne 1672×941, RGBA alfa 0–255, 2504763 B, SHA-256 `e942f766d8c33a521190ae449bdb797e7b364498b693d311bb47a4d355672d15`. Przykładowe prześwity między budynkami mają alfa 0. **Nie zapisano tego obrazu w repo**, dlatego brak produkcyjnego BASE i żaden status DONE nie został za to przyznany.
- Utrwalono w repo rzeczywisty edytowalny techniczny asset: `assets/wallpapers/candidates/zyrardow_hiellego_terrain_near_vector_v1.svg`, 1672×941, przezroczyste tło, suchy bruk z perspektywą i oddzielnymi chodnikami, 83875 B, SHA-256 `94547f163e4a84760628ec61b9b34b04dc8bb7954bf551d2e15874b657ffcb53`, Git blob `9b87333721fc7a615ba5d95ceb3daa4771394496`. Zweryfikowano zgodność tekstu po odczycie z GitHuba. Kandydat techniczny REVIEW w CANDIDATES, lecz `zyrardow-hiellego:BASE` w BACKLOG nadal BLOCKED. SVG nie zastępuje PNG i nie ma pełnego QA złożenia.
- Zaktualizowano `BACKLOG.json`, `CANDIDATES.json`, `WALLPAPER-ROADMAP.md` po rzeczywistych zapisach. Stany: **22 DONE / 0 REVIEW / 1 REWORK / 1 BLOCKED / 586 TODO**, 610 rekordów, QA 0/49. GitHub jest dostępny do odczytu i zapisów tekstowych, lecz publikacja binarnego PNG przez aktualny zestaw narzędzi nadal nie jest potwierdzona. Harmonogram pozostaje włączony i ponowi test możliwości w następnym przebiegu.


## 2026-11-22 — Candidate split Hiellego, next manual step

- Przeczytano bieżące dokumenty i stan 610 zadań. Wybrano Hiellego BASE, już zgłoszone jako BLOCKED z powodu ograniczenia transferu binariów.
- Utworzono rzeczywistą grafikę image_gen: oddzielna architektura Hiellego na przezroczystości (1672x941) oraz 3 kandydackie warstwy PNG ze sprawdzonego materiału bazowego. Wszystkie pliki lokalne, wymagają trwałego transferu do repo.
- Lokalny test odtworzenia wcześniejszego mastera przez sumowanie 3 warstw: PASS, różnica 0. Dokładność separacji architektura/bruk: PENDING; nie uznawać za DONE.
- Dodano skrypt i GitHub Actions do generowania tych trzech PNG w prywatnym repozytorium bez transferu przez model. Workflow może wymagać uprawnień Actions i potwierdzenia wyniku. Harmonogram nie został wyłączony.


### Weryfikacja po commicie: workflow eksportu nie wykonał zadania

- https://github.com/husk007/AA-launcher-/actions/runs/45031912667 — conclusion=failure, job 137237139775, brak kroków w API; próba pobrania logów zwróciła 404 BlobNotFound.
- Nie przeniesiono lokalnych kandydatów PNG do repo. Zachowano status Hiellego BASE=BLOCKED. Żaden etap nie dostał fałszywego DONE.
- Commit ze skryptem i maską SVG jest trwały. Kolejny przebieg musi sprawdzić politykę GitHub Actions/runnery i możliwość zapisu, dopiero potem QA PNG i status.


## 2026-11-22 — odzyskanie zapisu PNG: Hiellego terrain_near

- Z repo pobrano roadmapę, BACKLOG, RUNBOOK, LAYERED-WALLPAPERS, AUTOMATION, REFERENCES, CANDIDATES, ostatni RUNS, OUTPUT-CONTRACTS. Kanoniczne 610 rekordów, `active_run=null`. Wybrano najwcześniejsze REWORK/BLOCKED: `zyrardow-hiellego:BASE`.
- Niezależne wywołanie image_gen wygenerowało nowy kadr naturalnego bruku do porównania (nie zastosowano jego pikseli w masterze). Zamieniono istniejący kanoniczny kandydat SVG `zyrardow_hiellego_terrain_near_vector_v1.svg` na rzeczywisty raster PNG w dokładnym płótnie 1672×941, bez upscalingu; 21 kolorów palety i transparentny indeks, 939 figur, 237442 piksele nieprzezroczyste, 1335910 przezroczyste. Zapisano do `assets/wallpapers/scenes/zyrardow-hiellego/terrain_near.png`.
- Rozwiązano przejściowy problem binariów przez GitHub Git Data API: `create_blob` + `create_tree` + `create_commit` + `update_ref` (bez force) w commit `f5f53616a0f6d6ef482476d60c5688e7b786bd5d`. GitHub po zapisie zwrócił blob `b6fc3e6676e9a63e6d23dae49f7234b46aa013d2`, rozmiar 1574569 B, nieprzycięte drzewo. SHA-256 powtórzonej deterministycznej rasteryzacji `912780e68a5e873894f84343fc5fd0e186596d3defd134cc04a5883125c62297`.
- Nie wykonano pełnej wizualnej geometrii kompozycji i brakuje 3 pozostałych plików kontraktu BASE; etap pozostaje REWORK, nie DONE. Stan 22 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 586 TODO, QA 0/49; automatyzacja aktywna.


## 2026-11-22T15:39:25.319Z — manual Hiellego BASE: native imagegen layers and QA repair

- Run manual-hiellego-base-20261122T153046770Z; prior main a9edf9f5c3f7d4ee5cd2fbb7c1fe9e986bd8fb79 held the active lease. Exact source v2 was recovered from Library and its 0537c450… hash matched the existing repository source. No duplicate source image added.
- Four separate image_gen calls produced architecture/terrain extractions and one targeted correction per material. Selected native outputs are `assets/wallpapers/candidates/hiellego_base_v5/architecture_native_v5.png` (1671x941, SHA-256 c489c350dea958cefe8f0a80d22e0b44d0660501f76ad6b085a8f5821f485ac5); `assets/wallpapers/candidates/hiellego_base_v5/terrain_clean_native_v6.png` (1602x981, SHA-256 5da8015cf4b456c47113e1a7929340438799b288adc5e74c19b243b57e37be89). Their Git blob hashes match local bytes exactly. Rejected variants are described only in QA and not accumulated in the repository.
- Architecture ground removal and terrain fixture removal improved. BASE still REWORK: source1672x941 versus architecture1671x941 and terrain1602x981; right architecture anchors shift1px; solid-wall alpha253 and trace empty pixels; far-ground cutoff fails. No resizing/upscaling or unverified DONE.
- Saved partial base_manifest.json with exact missing production layers, source recovery ID and QA links. Existing SVG-derived terrain_near remains unapproved. Geometry remains unfrozen.
- Fixed scripts/wallpapers/generate_hiellego_base.py: RGBA difference.getbbox could hide RGB differences. The replacement compares individual RGBA channels and RGB composites on black, white and blue. Five concrete regression tests PASS, including the previous false-negative case. This invalidates the old proof of identical reassembly.
- Refreshed both roadmap current counts and scene rows, CANDIDATES and BACKLOG. Status 22 DONE/0 REVIEW/2 REWORK/0 BLOCKED/586 TODO; QA scenes0/49. Lease released in this commit; hourly automation unchanged and enabled. Next: registered canvas/alpha and near/far ground completion, then genuine composite QA.

## 2026-11-22T15:56:51.577Z — Hiellego BASE v7: registered export approved

- Run `manual-hiellego-registered-export-20261122T154517956Z`; active lease was owned by this run. Work used the existing image_gen source v2 (SHA-256 `0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65`) and v5 alpha guide. No new image_gen call, RGB repainting, RGB resampling or source translation in this run.
- New reproducible exporter `scripts/wallpapers/export_hiellego_registered_layers.py` and editable `assets/wallpapers/candidates/hiellego_registered_v7/terrain_envelope.svg`. Only the semantic alpha guide is registered 1671→1672 with nearest-neighbor sampling. Source visible RGB is copied at identity coordinates into three native 1672×941 RGBA layers; terrain_far uses y<785, terrain_near y>=785, and architecture owns the permanent fixtures.
- Alpha changes are explicit: A0..2→0, A250..255→255, weak exterior pixels cleaned outside a two-pixel contour band, eroded interior made fully opaque, hidden RGB zeroed. The original core is unchanged; original RGBA identity is not claimed. `base_reference.png` is the exact normalized reconstruction target.
- Independent visual audit checked 14 critical contacts, the bridge opening, roof detail and near/far seam. A 207-pixel vertical wall component was reassigned from far ground to architecture through an SVG override; the legitimate 83-pixel sidewalk cutout was preserved unchanged. Saved PNGs were reopened and composited: 0 RGBA differing pixels, 0 differing pixels on black/white/blue, 0 unassigned visible pixels and 0 overlap.
- Published five PNGs, SVG and exporter in [asset commit f367c26](https://github.com/husk007/AA-launcher-/commit/f367c26d0b65fcd4e19f2a0a1404ec560cc7b2e7). All uploaded Git blob SHA-1 hashes match local bytes. Complete authorized downloads of all five PNG files pass exact byte count and SHA-256 checks. Exporter and SVG were re-read and match exactly. The QA report records the actual download receipts.
- Approved `base_manifest.json`, froze `camera.json` at 1672×941 and updated its artifact hash in REF. Historical conceptual camera order is labeled separately; `base_layer_order` is the approved current order. Former candidate PNG hashes now refer to historical revisions where needed; source candidates remain available for reproducibility.
- BASE moves IN_PROGRESS→DONE, active lease is released, Hiellego is 2/12. Canonical counts: **23 DONE / 0 REVIEW / 1 REWORK / 0 BLOCKED / 586 TODO** (610 tasks). Full-scene QA stays 0/49. Next eligible task is `zyrardow-hiellego:DEPTH`. Hourly automation remains enabled and unchanged.

## 2026-11-22T16:12:10.421Z — Hiellego DEPTH: 3 registered RGBA mattes

- Run `hourly-depth-20261122T160654Z`. Lease acquired after checking canonical queue; previously no active run or unfinished DEPTH output. Prior BASE v7 and frozen `base_roles.png` used unchanged. GitHub push access verified; image_gen calls work, but unregistered checkerboard art was rejected (no true alpha, incompatible source view). No image-generation result was represented as an approved matte.
- Added `occlusion_back.png` (58 937 bytes, SHA-256 `f6ff24efa066944d9a8088225e33e858ea5a02142a3a1fe9ab28a69fc2a7744e`, 66 340 opaque px), `occlusion_main.png` (67 698 bytes, SHA-256 `2bb84b8622521af25fa2c2e3b8082575c87478e7106f62b26f49fcbcd3754eba`, 1 088 653 px) and `occlusion_front.png` (57 633 bytes, SHA-256 `2d98b76632625053b9fd2971bc73688bd318a01935da20fcaefa9f915d2a97ac`, 198 572 px). All 1672x941 PNG RGBA8, true binary alpha and unchanged native geometry.
- Masks were independently generated from the three exact role values of the previously approved BASE v7 image-generation-derived ownership map; per-pixel partition of 1 353 565 visible role pixels has **0 unassigned, 0 overlapping and 0 mismatched** pixels. Direct visual checks of three PNGs after GitHub readback passed, along with PNG signature/IHDR dimensions/color type, byte counts and exact SHA-256. Mask union can reconstruct the classified source map with zero pixel error. Hard depth edges require combining with original BASE antialiasing during later compositor work.
- Binary asset commit: [4ff40a1](https://github.com/husk007/AA-launcher-/commit/4ff40a1e21009e923ed977e3fbd5b81a1fd5cd21). This metadata commit adds `depth.json`, QA evidence and queue progress; `zyrardow-hiellego:DEPTH` IN_PROGRESS→DONE, lease released. Counts: **24 DONE, 0 REVIEW, 1 REWORK, 0 BLOCKED, 585 TODO**, full scene QA 0/49. Next: `zyrardow-hiellego:TRUNKS`. Scope unchanged, schedule enabled.

## 2026-11-22T17:09:59.918Z — Hiellego TRUNKS, two image_gen candidates (REVIEW)

- Run `hourly-trunks-candidates-20261122T170959918Z`. Read current 610-task BACKLOG (no active lease), runbook, roadmap, layered contract, automation config, candidates, references, camera anchors and recent RUNS entry. Main HEAD at start: `5bb973cf5f74c6501278935f9caa5e9a09daf14e`.
- Generator successful, separate real image_gen calls for leafless back/front tree cutouts (generation IDs `467dff3e-d43a-47d1-a5f6-983a91d0ac02`, `d6ccab1d-e9c7-4c50-a2da-ca86d26ac4`). Kept winter-branch structure separate from seasonal foliage; separate summer foliage experiment generated but not committed or counted.
- Saved two image-derived candidate PNGs: `assets/wallpapers/candidates/hiellego_trunks_v1/trunks_back_candidate.png` (3514 B, 1672x941, true tRNS, SHA256 `c2ddacc43e1ad4b44d79ee6e6a7187c25e2b3e12a422b3e611dc780b45469bdc`, blob `be394bb94d0c77661770d44e49e062d6bcd85d23`) and `assets/wallpapers/candidates/hiellego_trunks_v1/trunks_front_candidate.png` (3797 B, 1672x941, true tRNS, SHA256 `2f1eefccb2944cb660440a4e786801a19c37477075e1e1553add8a20acb54c06`, blob `756e84e8ae2dbf21f1ee9c4f68ceb4866a5ce260`). Visually checked source and exported candidate; no baked UI/weather/celestials.
- Both are intentionally compact color-indexed studies (8/4 colors), not accepted production RGBA8. Complete scene BASE overlay and exact planter/tree contact QA unavailable; no verified per-pixel alignment. Anchor review file `assets/wallpapers/candidates/hiellego_trunks_v1/candidate_qa.json` lists hypotheses and missing controls. Therefore **TRUNKS TODO→REVIEW; not DONE**. Existing Warsaw BASE remains REWORK.
- Canonical counts: 24 DONE / 1 REVIEW / 1 REWORK / 0 BLOCKED / 584 TODO; full scene QA 0/49. Need inspect existing BASE and rebuild full-quality trunks_back/trunks_front and vegetation_anchors.json, compositing QA, then promote. No paid APIs used and automation remains enabled.

## 2026-11-22T18:14:03.730Z — Hiellego TRUNKS: dwa rzeczywiste binarne materiały referencyjne, REWORK

- Przebieg `hourly-trunks-qa-20261122T180604Z`: pobrano wszystkie źródła stanu na `main`, 610 rekordów, odzyskano brak poprzedniej aktywnej dzierżawy; uruchomiono dwie niezależne generacje obrazu `08bf4fcb-13f4-4c2d-a07f-902f59d5191c` i `9ab3db42-3d78-47ed-b00f-ae4dc1deb2d5`.
- Dwie rzeczywiste wygenerowane sylwetki zapisano jako osobne maski PNG w `assets/wallpapers/candidates/hiellego_trunks_v2` z prawdziwym tRNS, natywnym 1672×941, 1-bitowym alpha, bez tekstów/nieba/pogody; lokalnie obejrzano obie. Tył 1060 B, SHA-256 `df71e7574afd793fa632df52e51256669a8c1b76cbb24b62d5a61e4fc866c1f5`, Git blob `aed62cc0af449078fb18fa25aaef9ad66c7c7121`; przód 3097 B, SHA-256 `3e83816c4d3e2161f6729806ba418aad95d52cc583e18100e4ed9290228ddf4f`, Git blob `bb23c064afa93c9c76b1d4229759c1b25fe4247a`.
- Maski są technicznymi studiami geometrycznymi: nie zawierają pełnej tekstury RGB, krawędzie są progowane, kotwice 427,834 i 300,864 są hipotezami. Nie przeniesiono ich do produkcyjnych `trunks_back/front.png` i nie przypisano DONE.
- Eksperymentalny workflow [run 45053699115](https://github.com/husk007/AA-launcher-/actions/runs/45053699115) zakończył się `failure` z pustą listą kroków; nie ma kompozytów i nie można uznać automatycznego QA. Lokalnie wygenerowane obrazy źródłowe pełnej jakości nie zostały przesłane do repo i nie są zaliczane jako trwałe artefakty.
- Przesunięto TRUNKS `IN_PROGRESS → REWORK`, zwolniono dzierżawę, kolejka: 24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO. Harmonogram aktywny, kolejny przebieg sprawdza odzyskanie QA i dopasowanie do BASE; bez force.

### 2026-11-22T18:14:49.585Z — after-commit binary verification (silhouette v2)
Both 1672×941 PNG candidate files were re-read directly from `main` after commit `4f09a45`: lengths 1060/3097 bytes, Git blob SHAs equal exactly the locally calculated Git hashes; PNG signature, IHDR (1-bit indexed), transparent tRNS and remote visual previews checked. Original local SHA-256 matches the exact bytes referenced by their Git blob identities. No full-fidelity RGBA production assets or BASE composite; `zyrardow-hiellego:TRUNKS` stays REWORK; other 609 records unchanged.

## 2026-11-22T19:05:00Z — Hiellego TRUNKS: teksturowane drzewa v3 (REWORK)

- ID: `hourly-hiellego-trunks-v3-20261122T190500Z`. Odczytano bieżący stan 610 rekordów, runbook, umowy wyjść, referencje, dwa poprzednie zestawy kandydatów i ostatni RUNS. Poprzednie dzierżawy: brak. HEAD początkowy `006588c0836c521c7b9182bbaf395a877945c40e`.
- Generator obrazów aktywny, osobne generacje `71f63cb1-49d5-4bab-9b52-c3354452efb7` (tylne) i `d4ad7a32-912c-49ed-9fb0-c5a378e56647` (przednie). Z oryginalnych pikseli przygotowano dwa transparentne PNG 1672x941 w docelowych kotwicach, zapisane jako V3 do katalogu candidates.
- Back `assets/wallpapers/candidates/hiellego_trunks_v3/trunks_back_color_v3.png`: 3425 B, SHA-256 `a7a6c1dfe9778f54f1df5d65812bba0e1c10ad394e19276b83acc74e2ccc724d`, Git SHA `a27478138c26bbe0caa34da3428ab6b276ac97d7`, bbox [388,699,466,834]. Front `assets/wallpapers/candidates/hiellego_trunks_v3/trunks_front_color_v3.png`: 5369 B, SHA-256 `67bda2117197f7ec03ae674b48880823c6ce760006b6e08371d5ea813035fa6a`, Git SHA `8042c8d4a93774149a18517b331d1ef09916096d`, bbox [243,680,355,864]. Oba są 16-kolorowe z prawdziwym tRNS (RGBA po dekodowaniu), nie pełnym RGB8/RGBA8.
- QA: rzeczywisty format/wymiary/alfa i oględziny na jasnym tle PASS; prawidłowe kontakty z planterami oraz bezpośredni composite BASE v7 nieprzeprowadzone; kompresja paletowa ogranicza fakturę. Nie zaliczono wymaganych produkcyjnych 3 plików i nie nadano DONE, status pozostaje REWORK. Nowe maski nie nadpisują innych prac.
- Stan: 24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO, bez wyłączenia harmonogramu.

## 2026-11-22T20:26:12Z — Hiellego TRUNKS RGBA8 v4 (wymaga dalszej poprawy)

- Przebieg hourly-hiellego-v4-native-rgba-20261122T202612Z, HEAD c78eaa61dc412691735dc17706acb04ff969cc05; ponownie odczytano 9 plikow stanu, 610 rekordow backlogu, brak aktywnej dzierzawy.
- Przeliczono na natywne PNG RGBA8 dwa poprzednie obrazy pochodzace z image_gen v3, bez zmiany ich rzeczywistych pikseli. Back: 46110 B, SHA-256 009db619f8d41428f7ae109da6a740e4057886ab21f20512ee7a24dec32c8a6a, blob b896f233c228275f872ad16848f00a6bd1d0cd04; front: 50441 B, SHA-256 6ebf6525e3170121165b347b0ea50e25623e763d876611d6d2afcf2397703b77, blob f1bb3ba5c063fba79da9631a23f9deda1e8fa97e. W obu przypadkach weryfikacja odkodowania nowego pliku i porownania RGBA z oryginalem: 0 roznic.
- Niezalezne wywolania image_gen w tym przebiegu sprawdzily dostepnosc generatora, ale wynikowe pelnej jakosci zrodla nie byly uzyte jako zatwierdzone materialy: brak bezpiecznego transferu binarnego/obowiazkowej rejestracji do zamrozonego BASE. Nie nalezy mylic konwersji 16-kolorowych kandydatow z odzyskaniem pelnej tekstury.
- Produkcyjne trunks_back/front.png i vegetation_anchors.json nadal nie istnieja. Brak potwierdzenia kompozycji, REWORK zachowany. 24 DONE, 0 REVIEW, 2 REWORK, 0 BLOCKED, 584 TODO. Harmonogram pozostaje wlaczony.

### 2026-11-22T20:29:00Z — v4 after-commit verification

Pobrano z `main` obydwa pliki v4 i niezaleznie przeliczono SHA-256 bezposrednio z bajtow GitHub: back `009db619f8d41428f7ae109da6a740e4057886ab21f20512ee7a24dec32c8a6a`, front `6ebf6525e3170121165b347b0ea50e25623e763d876611d6d2afcf2397703b77`. IHDR: 1672x941, depth 8, RGBA type 6. Oba zostaly otwarte w przegladarce obrazow. Nie wykonano wizualnej kompozycji z BASE v7; etap w REWORK.

## 2026-11-22T21:06:58.475Z — Hiellego TRUNKS v5

- Przebieg hourly-hiellego-trunks-v5-20261122T210658475Z, wyjściowy HEAD 984c183f39e30dce25dae1124885d3b6e7527fb6; kanoniczne 610 rekordów, aktywna dzierżawa nie występowała.
- Dwa niezależne image_gen: back 65398a7a-bf2a-417e-ad96-fd18a7acfca6, front 3c347e45-7dd4-440c-80da-75bde9b3d518. Materiały faktyczne 1672x941 RGBA8, transparentne, osobno drewno bez sezonowych koron.
- Back: 30005 B, SHA-256 ba073103680d58b1e61a3f3ca9b1660ca41af89fca62d1422ef49fef33a0953b, blob 2e78bd7e94b494af37cfed35102e3867a4f2d758; front: 55867 B, SHA-256 dcf0611d233cae78127032b7fe1df954b7aa9ff77bff238f882f3b09b7f1000d, blob 4120032399859fbbce9eb5c7176501cad22bc1af.
- Oględziny alfa na 3 tłach i lokalne sprawdzenie PNG PASS. Kotwice są HYPOTHESIS; pixel-perfect composite BASE v7 PENDING, status REWORK.
- 24 DONE / 0 REVIEW / 2 REWORK / 0 BLOCKED / 584 TODO; harmonogram aktywny.

## 2026-11-22T22:05:23.260Z — przygotowanie produkcyjnych ścieżek TRUNKS (bez zatwierdzenia)

- Przeczytano aktualny backlog i wszystkie dokumenty procesu, brak dzierżawy. HEAD początkowy f6274dfd1cc605d55c8d96d99298499740551c96.
- Wykorzystano już obecne w GitHub image_gen źródła v5 (dwa istniejące bloby, nie nowe piksele), tworząc oczekiwane ścieżki `trunks_back.png`, `trunks_front.png` oraz nowy plik `vegetation_anchors.json` z jawnym znacznikiem PROVISIONAL. Pochodzenie, SHA-256 i rozmiary: `assets/wallpapers/candidates/hiellego_trunks_v6/qa_staging.json`.
- Wykonano dwa nowe wywołania image_gen, oba obrazy lokalne: nie włączono ich do repo z powodu braku potwierdzonego złożenia z BASE. To nie są nowe grafiki zapisane na GitHubie.
- Znane braki: master BASE > limit odczytu binarnego aktualnego złącza, brak rzeczywistego kompozytu i kontroli zasłonięć. **REWORK, bez DONE**. Cały zakres i harmonogram bez zmian: 24/0/2/0/584.

## 2026-11-22T22:32:02.481918+00:00 — audit of roadmap, assets and production workflow

- Snapshot reviewed: de85134105dca462fd1c101f1c2c0da50976008f. Downloaded all 56 files in Hiellego/shared with Git SHA-1 and size verification; decoded all 30 current PNG outside candidates. Independent technical validator examined 52 required files for 24 DONE tasks and found exactly four SHA-256 mismatches (three DEPTH PNG and depth.json).
- Actual BASE/trunk composites show roots on pavement at exterior planter corners. 895/1216 core pixels of the back trunk are covered by opaque architecture in the documented order. Material-class masks reproduce base_roles exactly but do not resolve local planter/tree occlusion.
- Both photographic directions reviewed. Onet gallery image 1 confirms the principal BASE orientation and skybridge openings; equipment/planting inventory remains unverified. No claim that the whole location is fictitious. Reference photographs were not redistributed.
- BASE DONE→REVIEW, technical split retained PASS. DEPTH DONE→REWORK, SHA-256 records corrected from actual bytes, semantic occlusion still requires repair. TRUNKS stays REWORK; roots moved to rejected_roots, active roots empty, missing metadata artifact recorded. Candidate statuses and active current claims reconciled.
- Canonical counts: 22 DONE / 1 REVIEW / 3 REWORK / 0 BLOCKED / 584 TODO, total 610; full-scene QA 0/49. No production PNG was deleted or repainted. Reports and diagnostic composites are in docs/wallpapers/audit/2026-11-22.
- Revised ROADMAP, graphic roadmap, RUNBOOK, layer specification and dynamic-wallpaper plan: CI/APK and a minimal PNG/manifest reader can proceed in parallel with pilot repair, using explicitly labeled fixtures. After validating the pilot/contract, produce REF+BASE coverage for 49 scenes, then remaining states in batches. No claim that runtime or integration was implemented by this audit.
- Added audit_assets.py and optimize_png_idat.py. IDAT-only compression experiment: 20 shared PNG 27010582→3594494 bytes (-86.69%), exact decoded RGBA and non-IDAT chunks preserved. Production PNG have not been migrated; each future publication must update final hashes atomically.
- Existing hourly automation prompt updated and verified at 2026-11-22T22:32:02.481918+00:00; cadence, title, enablement and completion stop condition preserved. New rules require immediate composite checks, real source hashes, no unused imagegen demonstrations for technical masks, bounded retries and independent ready work.
- Audit did not call imagegen, run APK or test the car. Next graphic work: resolve BASE inventory and shared PREVIEW/QA; next code milestone: diagnose CI and render a minimal four-layer fixture. Full details: docs/wallpapers/AUDIT-2026-11-22.md and PRODUCTION-PLAN.md.

## 2026-11-22T22:41:32Z — 38 warstw scen P0 i demonstratora Hiellego

- Wyeksportowano 30 warstw bazowych z 10 kadrów: architektura, dalszy teren i bliższy teren. Dla motywów portowych bliższa warstwa jest wodą. Kontrola RGBA8 w 1672×941 oraz dokładne złożenie z plików PNG dały zero luk i zero nakładania pikseli. W Warszawie użyto strony Parku Świętokrzyskiego, a w Łodzi rynku Manufaktury. Pliki i podglądy pozostają w REVIEW ze względu na odbiór fotograficzny.
- Dla Hiellego odtworzono BASE v7 z istniejącego archiwum i potwierdzono zgodność SHA-256 z plikiem w repo. Dwa pnie przeniesiono z bruku do wnętrza donic demonstracyjnego kadru. Dodano sześć koron oraz kompozyty z tych warstw. Statusy produkcyjne z audytu zachowano. Lokalizacja rzeczywistych nasadzeń i przesłanianie rantów nadal wymagają odbioru.
- [Kandydaci i manifesty](../../assets/wallpapers/candidates/field-batch-v1). Bieżąca liczba etapów 22 DONE / 11 REVIEW / 2 REWORK / 0 BLOCKED / 575 TODO.

## 2026-11-22T23:10:06.789Z — shared:PREVIEW, rzeczywiste podglądy overcast (częściowe)

- Stan wejściowy: commit 2599dbff2dfca6954691f0430b348196d6c16627. Wykonano dzierżawę i odzyskano brak wcześniejszego IN_PROGRESS; bez kolejnej generacji artystycznej.
- Z istniejącego [cloud_overcast.png](../../assets/wallpapers/shared/cloud_overcast.png) (1280×720, PNG palette+tRNS, SHA-256 b7dbd168fbf2c0ebaad51c4a2ef09c74f723d18fc179d04d41cdc991e42497ce) wyprowadzono dwa **rzeczywiste**, obejrzane diagnostyczne obrazy (512×288 RGBA): [ciemne/jasne tło](../../assets/wallpapers/shared/previews/qa_overcast_dark_light.png) oraz [powtórzenie 2×2](../../assets/wallpapers/shared/previews/qa_overcast_repeat_2x2.png). Generacja nowych source pixels: 0; pochodzenie: istniejący plik; źródło oznaczone tileable=false.
- Oba podglądy zapisane trwale commit 92912b3896b3ab30125a253aa5c68b71e50abc8d i odczytane ponownie; SHA-256 odpowiednio db631d404aa4b00de015ee4999f3564afbe8bf36536018b0b463129c01c426b7 i cc24312d06789a782857c3c99620c19131caf5e106eca717cc8fba2d30123b70, 590225 bajtów każdy. Źródłowy hash odpowiada wcześniejszemu manifestowi.
- Widoczna granica przy powielaniu jest przewidywalna: warstwa nie jest przeznaczona do bezszwowego kafelkowania. Przed wykorzystaniem w przyszłej animacji konieczne maskowanie/płynne przesunięcie, nie uznajemy jej za tileable.
- Pełny zestaw PREVIEW dla 20 materiałów **nie jest gotowy**: dziewięć dużych źródeł nie zwraca bajtów z obecnego złącza, próba zbiorczego przetworzenia pozostałych zwróciła błąd środowiska. Nie podstawiano fikcyjnych kafli. [Raport częściowy](../../assets/wallpapers/shared/previews/preview_report.json) zawiera brakujące wejścia i kryterium wznowienia. Status shared:PREVIEW -> REVIEW, shared:QA nadal TODO.
- Po uwolnieniu dzierżawy: 22 DONE / 12 REVIEW / 2 REWORK / 0 BLOCKED / 574 TODO, QA pełnych scen 0/49. Następny krok: odczyt całych 20 PNG w lokalnym środowisku, eksport pełnych contact_sheet i tile_edges, kontrola na realnym niebie; równolegle przegląd wyposażenia Hiellego. Harmonogram aktywny.

## 2026-11-23T00:01:07.583Z — wallpaper-20261122T235636-shared-weather-qa-v2: cztery materiały shared — QA

- Dzierżawa shared:PREVIEW założona przed przetwarzaniem i zwolniona po publikacji; żaden inny etap nie został oznaczony DONE.
- Źródła: `cloud_overcast`, `fog_far`, `rain_fine`, `snow_particles`; zdekodowano rzeczywisty indeksowany PNG z PLTE+tRNS, źródłowy raster 1280×720, 15 nieskompresowanych bloków DEFLATE w każdym. Źródła pochodzą z proceduralnego renderera zapisanego w repo — nie z obecnej generacji image_gen.
- Dwa obejrzane podglądy QA: [dark/light](../../assets/wallpapers/shared/previews/qa_weather_dark_light_4.png), [2x2 repeat](../../assets/wallpapers/shared/previews/qa_weather_repeat_4.png), odpowiednio SHA-256 `ed41a115db6bc880cb9f48ae80884e680449d2fe10e186e0659bf10fda784c60` i `25e90a02a119033c0f5dcb001370bc5bc70c9222de294dc76df1774974060dfa`. Próbki miniatur zachowują oryginalne alfy po rzeczywistym złożeniu source-over; nowe piksele artystyczne: **0**.
- Wnioski: cloud_overcast wyraźnie niebezszwowy; daleka mgła niemal niewidoczna na jasnym tle, deszcz i śnieg delikatne po zmniejszeniu. Nie potwierdzono jakości przy natywnej skali ani pracy silnika animacji. `shared:PREVIEW` w REVIEW, `shared:QA` w TODO.
- Odczyt brakujących dziewięciu dużych PNG pozostaje przeszkodą pełnego arkusza 20 materiałów; wykonano niezależną pracę. Raport: `assets/wallpapers/shared/previews/qa_weather_4_report.json`. Liczniki: 22/12/2/0/574 (DONE/REVIEW/REWORK/BLOCKED/TODO). Następny krok: pełny contact sheet i test w scenie lub ocena nasadzeń Hiellego.

## 2026-11-23T01:02:04.122Z — wallpaper-20261123T005924Z-shared-b: shared:PREVIEW — druga grupa 4 materialow

- Z aktualnego repo i w ramach dzierzawy pobrano prawdziwe PNG: cloud_cirrus, fog_near, rain_heavy, hail_particles. Ich calkowite bajty i SHA-256 zweryfikowano wobec BACKLOG, a piksele zdekodowano programowo (indeksowane PNG PLTE+tRNS, niezalezne IDAT), bez nowej generacji obrazow (0).
- [qa_weather_dark_light_b.png](../../assets/wallpapers/shared/previews/qa_weather_dark_light_b.png) 768x216 — cztery rzeczywiste zlozenia ciemne/jasne; [qa_weather_repeat_b.png](../../assets/wallpapers/shared/previews/qa_weather_repeat_b.png) 768x108 — twarde powtorzenia 2x2. Obydwa obrazy obejrzano. SHA-256 zdalnego pelnego odczytu (commit d005b4e2243e9f9c28938e481faca3fa3afcb80d) zgodne: dc11134ea02574205f5653c17ccc38644265b87899e79f45c53bfc8f2f98b90e / 474478b7c4bb517746b4f67ecdca51f61ab9a341a7e0dd774260d1cddecec90e.
- [Raport batch B](../../assets/wallpapers/shared/previews/qa_weather_b_report.json) obejmuje zrodla, alfe, QA i braki. Widziano mocne chmury cirrus, delikatna mgłę, deszcz i drobny grad; krawedzie powtorzen widoczne. Bez deklaracji tileable, bez testu animacji i bez kodu aplikacji. Oficjalny skrypt audit_assets.py nie byl uruchomiony w tej sesji (brak lokalnego pelnego checkoutu).
- Dotychczas oceniono redukowane podglady dla 8 roznych shared. shared:PREVIEW -> REVIEW (nie DONE), shared:QA nadal TODO. Dzierzawa zwolniona. Liczniki: DONE 22, REVIEW 12, REWORK 2, BLOCKED 0, TODO 574; zaakceptowane BASE 0/49, QA scen 0/49.
- Nastepny krok: lokalny pelny contact_sheet i tile_edges z 20 plikow, natywna ocena i zlozenia w scenie; niezaleznie skorygowac nasadzenia Hiellego.

## 2026-11-23T02:08:03.669Z — shared:PREVIEW: jeden arkusz 10 źródeł i podgląd szwów

- Wykorzystano aktualne pliki z `main`, przejęto wyłącznie wolną dzierżawę `shared:PREVIEW` oraz utrwalono `IN_PROGRESS` przed odczytem (commit `cfcb797`).
- Zdekodowano oryginalne piksele dziesięciu PNG: `cloud_cirrus`, `cloud_overcast`, `fog_far`, `fog_near`, `rain_fine`, `rain_heavy`, `snow_particles`, `hail_particles`, `leaf_particles`, `splash_particles`. Wszystkie 10 źródłowych SHA-256 są zgodne z BACKLOG. Nowe w stosunku do wcześniejszych 8: liście i rozbryzgi.
- Zapisano [arkusz QA](../../assets/wallpapers/shared/previews/qa_shared_available_10_contact.png), [powtórzenie 2x2](../../assets/wallpapers/shared/previews/qa_shared_available_10_repeat.png), [raport](../../assets/wallpapers/shared/previews/qa_shared_available_10_report.json). Oba PNG 960×216 RGB, po 622409 bajtów, zdalny SHA-256 odpowiednio `ae485f51614ed56619c941fb0857496009585cccd4f530b8401f730e7ea25e03` / `48ec63539f8ef3ac1c88788a8183d9deeba4f618dd9f23105065380077c13cc9`. Commit PNG `643e8df2918b739a7121b8cfd8b6c1ee8efcf252`.
- Obejrzano złożenia na trzech tłach, maski alfa i powtarzanie. Zauważalne granice łączenia w powtórzeniach, zwłaszcza `rain_heavy`; mgła słaba na jasnym tle (max alfa 39/37). Generator obrazów: 0 nowych; odrzucone: 0; źródła wykorzystane: 10. Nie twierdzi się, że tekstury są bezszwowe.
- Pełny arkusz 20 źródeł i natywne kompozyty nadal brak (9 dużych plików jest niedostępnych binarnie przez złącze, cloud_cumulus wymaga pełnej implementacji DEFLATE). `audit_assets.py` nieuruchomiony z powodu braku kompletnego lokalnego checkoutu. `shared:PREVIEW` wraca do REVIEW, shared:QA TODO; dzierżawa zwolniona. Bilans 22 DONE/12 REVIEW/2 REWORK/0 BLOCKED/574 TODO; BASE 0/49, QA scen 0/49. Następny krok: pełny checkout lub runner, natywne dwa obrazy kontraktowe i złożenie w scenie.

## 2026-11-23T03:09:12.690Z — shared:PREVIEW: przygotowany pełny proces, runner nie wykonał zadań

- Pobrano aktualną kanoniczną kolejkę, potwierdzono wolną dzierżawę, przejęto `shared:PREVIEW` (commit `96d12d8`), a następnie dodano faktyczny skrypt walidacji i kompozycji **20 oryginalnych shared PNG** oraz workflow push/manual (`f441e53c`). Bez użycia image_gen (zadanie techniczne).
- W preflight 20/20 źródłowych PNG występuje w katalogu o zgodnych rozmiarach; 5/5 tych, dla których BACKLOG ma zarejestrowany Git blob SHA, zgadza się. Nie jest to pełne potwierdzenie SHA-256 wszystkich pikseli.
- [GitHub Actions #45104101736](https://github.com/husk007/AA-launcher-/actions/runs/45104101736) zakończył się `failure` przed pierwszym krokiem (0 steps, runner_name pusty). Nie uruchomiono `audit_assets.py`, nie powstały nowe `contact_sheet.png`, `tile_edges.png` ani `hiellego_weather_fixture_native.png`. Nie przypisano DONE ani QA.
- Repo: GitHub read/write **działa**, natomiast kontener nie może pobrać repo po DNS, a connector nie pozwala pobrać dużych PNG jako bajty. Nie podejmowano obejścia autoryzacji ani płatnych API.
- `shared:PREVIEW` -> BLOCKED, failure_key `shared-native-github-actions-presteps-failure`; wcześniejsze partial REVIEW zachowano. Raport `docs/wallpapers/audit/2026-11-23/shared-native-runner-block.json`. Dzierżawa zwolniona. Stan: **22 DONE, 11 REVIEW, 2 REWORK, 1 BLOCKED, 574 TODO**, zaakceptowane BASE 0/49, sceny QA 0/49. W następnym przebiegu sprawdzić dostęp runnera albo pełny checkout, nie powtarzać częściowych arkuszy 10 źródeł. Harmonogram bez zmian.

## 2026-11-23T04:03:54.393Z — wallpaper-20261123-mazury-reference: dwie realnie zweryfikowane referencje lokalizacji

- Po odczycie aktualnej kanonicznej kolejki przyjęto dzierżawę dla `region-mazury:REF` i `warszawa-pkin:REF` (commity `af55bad7`, `2a1943b`). Kontrola `active_run` nie wykazała konkurencyjnego przebiegu. Priorytet P0; niezależna praca przy utrzymującej się blokadzie `shared:PREVIEW`.
- Obejrzano dwa autentyczne zdjęcia referencyjne: Śniardwy od strony Folwarku Łuknajno (nie mylić z jeziorem Łuknajno; źródło zdjęcia do wglądu, prawa nieustalone) i frontalny PKiN od Parku Świętokrzyskiego (oficjalna fotografia miejska). Każda lokalizacja ma opis stałej i zmiennej treści, cech rozpoznawczych, zakazanych połączeń, źródeł oraz punktów orientacyjnych. Nie przeniesiono pikseli fotografii do repo.
- Nowe pliki: `assets/wallpapers/scenes/region-mazury/reference.json` (4067 B; SHA-256 `c8e4c0cc7763947af66425c75c99b244ebdf254f2f7fe4954a83a6067232dd8a`) i `camera.json` (2448 B; `a9b9625e6facd4b4f75f09194f5e2edde0bd669247bd219d36e12335b6fb4681`); `assets/wallpapers/scenes/warszawa-pkin/reference.json` (3045 B; `09a05d12fa4c11689214dc0a84efe7869ae505abaaae8b310665ce8657272e12`) i `camera.json` (1694 B; `59b9530144f7e2b937c784983ce6e04fc0c721387eaef55dfd4b0775db23713e`).
- Wszystkie cztery zdalnie odczytano z commitu `a54c5cb76a05c088df3cc210cda919215b5e0633`, parsowano JSON i porównano długości UTF-8 oraz SHA-256. Wynik obejmuje tylko etap REF; obrazy BASE, docelowa perspektywa 16:9, maski, kompozyty oraz wszystkie scenowe QA pozostają otwarte.
- Dla `shared:PREVIEW` sprawdzono aktualny wynik GitHub Actions `45104101736`: failed przed krokami, nie odzyskano runnera. Skrypt `audit_assets.py` nieuruchomiony, ponieważ kontener nie ma repo przez DNS. Nie ponawiano redukowanych plansz i nie obchodzono autoryzacji.
- Liczby: **24 DONE, 11 REVIEW, 2 REWORK, 1 BLOCKED, 572 TODO; BASE 0/49, sceny QA 0/49**. Nowe realne PNG: **0**; wywołania image_gen: **0**; źródła zdjęciowe obejrzane: **2**, pliki metadanych zapisane i zweryfikowane: **4**. Następne możliwe prace: projekt BASE Mazur lub pełny przegląd nasadzeń Hiellego po dostępie do mastera; runner shared ponowić dopiero po odzyskaniu startu jobów. Dzierżawa zwolniona.

## 2026-11-23T05:03:36.713Z — wallpaper-20261123-0500-ref-krakow-gdansk: dwie nowe referencje architektoniczne

- Przed pracą sprawdzono aktualne BACKLOG i aktywną dzierżawę: brak aktywnego właściciela; w commicie `82fed65` utrwalono lease i IN_PROGRESS dwóch etapów. Zachowano resztę rekordów (610) oraz zakres 49 scen.
- Obejrzano rzeczywiste fotografie Wikimedia Commons: Kraków, zachodnia elewacja Sukiennic (Volodymyr Vlasenko, 2022-03-03, CC BY-SA 3.0, 4831x2028) i Gdańsk, Żuraw od Motławy (DerHexer, 2010-07-15, CC BY-SA 3.0, 4288x2848). Rozpoznawalne kadry, zgodność z REFERENCJAMI; tekstowe linki, bez kopiowania zdjęć.
- Zapisano po dwa pliki `reference.json` i `camera.json` w `assets/wallpapers/scenes/krakow-sukiennice/` i `assets/wallpapers/scenes/gdansk-zuraw/`, commit źródłowy [17732592](https://github.com/husk007/AA-launcher-/commit/1773259237c3fe010091e8357d2ef8cda6245292). Każdy JSON ponownie pobrano z przypiętego commitu; parsowanie, rozmiary bajtowe i SHA-256 przeszły kontrolę. 4 nowe pliki JSON, **0 nowych PNG**, 0 generacji image_gen, 0 nowych obiektów BASE.
- Zatwierdzono wyłącznie `krakow-sukiennice:REF` i `gdansk-zuraw:REF`. Nie zamrażano kamery ani wymiarów przyszłego mastera, nie oznaczono DONE żadnych zależnych etapów BASE/QA, bez rysunków koncepcyjnych udających podgląd produkcyjny.
- Runner GitHub Actions dla `shared:PREVIEW` nadal wykazuje `failure` i brak kroków w ostatnim znanym runie 45104101736. Kontener nie ma łączności DNS z github.com; brak pełnego checkoutu uniemożliwia uruchomienie `scripts/wallpapers/audit_assets.py` na całej bibliotece. Nie ponawiano redukowanej kontaktówki. To błąd techniczny, nie koniec całego harmonogramu.
- Kontrola: 26 DONE, 11 REVIEW, 2 REWORK, 1 BLOCKED, 570 TODO; zaakceptowane BASE 0/49, pełne QA scen 0/49. Dzierżawę zwolniono. Następny krok: `wroclaw-ratusz:REF` lub poprawa Hiellego po odzyskaniu dostępu do pełnego mastera; runner sprawdzić po pojawieniu się nowych kroków, bez sztucznego mnożenia wariantów.

## 2026-11-23T06:23:00Z — wallpaper-20261123-0604-mazury-pilot-and-refs: dwie referencje i nowy graficzny kandydat Mazur, bez udawania BASE

- Przed generacją potwierdzono aktualny HEAD i pusty active_run. Dzierżawę trzech etapów zapisano commitem `3468e744`; 610 rekordów zachowano. Aktualny plan P0: pilota Hiellego nie poprawiano bez lokalnego mastera, shared PREVIEW nie powtarzano po tym samym nieudanym runnerze.
- Zdjęcia Wrocławia i Poznania obejrzane w wyszukiwaniu obrazów, linki i autorów/licencje z Wikimedia Commons zweryfikowane. Utrwalono po dwa pliki reference.json/camera.json (bez zamrażania niezweryfikowanego kadru mastera). Commit źródeł [14c5cd3](https://github.com/husk007/AA-launcher-/commit/14c5cd3b1ca6d2f10e20ab2c3ba8469bb2ee272d). Zdalny odczyt wszystkich czterech plików, parsowanie JSON i SHA-256 z rzeczywistej treści: PASS; **REF DONE 2**.
- Jedno rzeczywiste wywołanie image_gen dało neutralny horyzontalny obraz jeziora region-mazury 1672×941 RGBA, gen_id `f1b5df47-86cb-44e8-a10b-07257a1ab5fa`, source SHA-256 `5e330de471da2b5d5c7ea9092618ca528dd8cc3c781a45fac2de4783276323de`, 2 284 377 B. Obejrzano oryginał i dwa złożenia na jasnym/ciemnym tle. Rzeczywista alfa: 605 968 px pełna przezroczystość, 967 358 częściowa, tylko 26 pełna nieprzezroczystość. **FAIL**: woda, roślinność sezonowa i odległy brzeg nie są oddzielnymi warstwami, a geometria tego jeziora nie jest fotograficznie potwierdzona. Źródło pozostaje lokalnym załącznikiem, nie jest w repo. [Raport QA](../wallpapers/audit/2026-11-23/region-mazury-base-v1.json).
- Dostęp do Github po stronie tekstowych commitów działa; przesłanie pełnego binarnego PNG przez izolowane środowiska nie zostało osiągnięte (kontener git ma błąd DNS). Nie utworzono niskobitowego zamiennika. `region-mazury:BASE` = BLOCKED z `failure_key=github-binary-transit-unavailable-in-code-mode`. Warunek wznowienia: uwierzytelniony transfer binarny i korekta warstw oraz alfy; nie ponawiać identycznej generacji bez rozwiązania tej przyczyny.
- Łącznie **28 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 567 TODO**. 49 scen, 610 rekordów niezmienione; zaakceptowane BASE **0/49**, końcowe QA scen **0/49**. Nowe PNG w repo: **0**, obrazy AI źródłowe w bieżącym przebiegu: **1**, pliki referencyjne JSON w repo: **4**, dodatkowy raport QA: **1**. Dzierżawę zwolniono; shared PREVIEW nadal BLOCKED. Nie wyłączano harmonogramu.

## 2026-11-23T08:07:51.492Z — wallpaper-20261123-0900-refs-lodz-katowice: referencje Łodzi i Katowic oraz alfa Mazur

- Przed pracą odczytano aktualne plany, BACKLOG 610, RUNBOOK, kontrakty, audyt, kandydatów i historię. Odzyskano wygasłą dzierżawę `region-mazury:BASE` (poprzedni run: `wallpaper-20261123-native-mazury-mask-provenance-10`) do BLOCKED; następnie zarezerwowano dwa gotowe REF.
- Zweryfikowano źródłowe fotografie Commons (Michał Węzowski 2022 dla Manufaktury oraz Marek Mróz 2015 dla Spodka), geometrię kadrów i prawa CC BY-SA 4.0. Dodano 4 JSON w `assets/wallpapers/scenes/lodz-manufaktura/` i `katowice-spodek/`, commit [6118948f](https://github.com/husk007/AA-launcher-/commit/6118948f49cfd49e6c69938825ef78628ded5287); wszystkie 4 pobrane po commicie, pełny tekst zdekodowany, SHA-256/rozmiar i struktura JSON PASS. Etapy REF 2× DONE; nie przypisano ich do BASE.
- Dla lokalnego oryginalnego kandydata Mazur (`f1b5df47-86cb-44e8-a10b-07257a1ab5fa`) wykonano bez żadnej nowej generacji deterministyczną normalizację alfy>=248: całkowicie kryjące piksele 26→925165, częściowo przezroczyste 967358→42219, przezroczyste niebo nadal 605968, RGB identyczne. Obejrzano porównanie jasne/ciemne, zapisano poprawiony PNG, maskę alfy i podgląd JPG lokalnie; [raport](audit/2026-11-23/region-mazury-alpha-recovery.json). Nadal woda/trzciny nieoddzielone, geografia niezweryfikowana, plik binarny nie został przeniesiony do GitHub. Mazury BASE pozostaje BLOCKED.
- GitHub Actions shared-native-preview [45104101736](https://github.com/husk007/AA-launcher-/actions/runs/45104101736) nadal failure przed pierwszym krokiem (0 steps, runner_id 0); nie ponawiano bez zmiany warunku. shared:PREVIEW nadal BLOCKED.
- **Wynik: 30 DONE / 11 REVIEW / 2 REWORK / 2 BLOCKED / 565 TODO**; BASE 0/49, QA scen 0/49. Repo: 4 nowe JSON, 0 PNG; lokalnie 1 poprawiony PNG + maska diagnostyczna + JPG; 0 nowych generacji AI. Dzierżawa zwolniona.


## 2026-11-23T09:03:41.687Z — wallpaper-20261123-0956-refs-gdynia-szczecin-bydgoszcz-11: 3 fotograficzne REF Gdynia, Szczecin, Bydgoszcz

- Przed pracą pobrano aktualne wymagania, 610 rekordów BACKLOG, kontrakty, audit, CANDIDATES i ostatnie RUNS; `active_run` było puste. Zapisano `IN_PROGRESS` i lease (commit [f35b8a](https://github.com/husk007/AA-launcher-/commit/f35b8acc40bf69318cd290e9d281f6964f3395c9)). P0: po powtarzających się przeszkodach Hiellego i `shared:PREVIEW` skierowano pracę do niezależnych REF w `queue_order` 131/143/155.
- Obejrzano zdjęcia: Gdynia *Dar Pomorza* (Wames, 2008, Commons CC BY-SA 4.0), Szczecin Wały Chrobrego muzeum od Odry (Visit Szczecin, prawa reprodukcji niezweryfikowane; tylko odniesienie, dodatkowe zdjęcie Commons z innej osi niełączone), Bydgoszcz spichrze z Brdy (Mariusz Guć, 2020, Commons CC BY-SA 4.0). W każdej scenie zapisano budynki, wodę, zieleń, lampy i ograniczenia perspektywy; źródłowych fotografii nie kopiowano.
- Commit materiałów [75002bfa](https://github.com/husk007/AA-launcher-/commit/75002bfaca85e740ebed0bd3b347bbfb94ec0c8b) zawiera 6 oryginalnych JSON (`reference.json` oraz `camera.json` na scenę); 6/6 odczytanych z przypiętego commitu, struktura/rozmiary/SHA-256 potwierdzone. Kamera docelowego mastera pozostaje niezamrożona, nie ma nowych PNG ani kompozytów, nowe generacje 0 (wykorzystane 0, odrzucone 0). DONE tylko `gdynia-dar-pomorza:REF`, `szczecin-waly-chrobrego:REF`, `bydgoszcz-spichrze:REF`.
- Powracające przeszkody bez zmiany: `zyrardow-hiellego:BASE` REVIEW wyposażenia/nasadzeń, DEPTH/TRUNKS REWORK; `shared:PREVIEW` BLOCKED (GitHub Actions run 45104101736 failed before steps, brak pełnego QA 20 PNG); `region-mazury:BASE` BLOCKED (pełny transfer binarny, nieoddzielona woda/trzciny). Brak uruchomionego `audit_assets.py` — ta partia dotyczy tylko JSON, natywne binaria nie są dostępne w lokalnym checkout.
- Po zapisie statusów: **33 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 562 TODO**; zaakceptowane BASE **0/49**, pełne QA scen **0/49**. `active_run` zwolniono, harmonogram pozostaje aktywny.

## 2026-11-23T10:09:00Z — wallpaper-20261123-1104-refs-torun-lublin-rzeszow-11: 3 źródłowe REF, bez nowych PNG

- Weryfikacja gałęzi main (HEAD 5dc88a9232068f06e1e64eb59d747bbe756f1b57); dzierżawa zapisana wcześniejszym commitem 757bb49e. Prace P0 przekierowane do niezależnych REF z queue_order 167/179/191. Nie tworzono nowych koron ani wariantów Hiellego.
- Przegląd rzeczywistych fotografii Torunia, Lublina i Rzeszowa; zapisano widok architektury, wodę, rośliny, lampy, okna i przedmioty tymczasowe oraz zakres praw do zdjęć. Ujęcia Onet/ArrivalGuides: wyłącznie wizualne, bez licencji do kopiowania. Materiały Wikimedia Commons przypięte osobno bez przypisywania im nieobejrzanego, identycznego kadru.
- Commit materiałów [5dc88a9232068f06e1e64eb59d747bbe756f1b57](https://github.com/husk007/AA-launcher-/commit/5dc88a9232068f06e1e64eb59d747bbe756f1b57): po 2 JSON dla `torun-ratusz:REF`, `lublin-brama-krakowska:REF`, `rzeszow-ratusz:REF`. 6/6 ponownie odczytano po zapisaniu, zdekodowano i policzono SHA-256 oraz rzeczywiste długości UTF-8. Digest obliczono algorytmem SHA-256 w JS sprawdzonym wektorami hashlib; Python nie odczytał niezależnie tych zdalnych plików w tym środowisku. [Raport](audit/2026-11-23/ref-batch-torun-lublin-rzeszow.json).
- Wynik: 3 REF DONE, 0 nowych PNG, 0 imagegen, 0 zaakceptowanych BASE, 0 ukończonych scen QA. Kompozyty nie powstały, skrypt audit_assets.py nie był uruchamiany (wyłącznie JSON). Trwałe blokady: Hiellego BASE REVIEW, DEPTH/TRUNKS REWORK, shared PREVIEW GitHub Actions 45104101736 BLOCKED i Mazury BASE BLOCKED. Niczego nie awansowano bez kompozytu.
- Bilans: 36 DONE / 11 REVIEW / 2 REWORK / 2 BLOCKED / 559 TODO; łącznie 610. Lease zwolniony, harmonogram aktywny.

## 2026-11-23T11:08:18.638Z — wallpaper-20261123-1202-m0-fixture-contract-11: kontrakt i kompozytor fixture P0/M0

- Sprawdzono stan 610 zadań i pustą dzierżawę; utrwalono lease w commicie 356ebf24. Faza nadal P0: Hiellego BASE REVIEW, DEPTH/TRUNKS REWORK; shared PREVIEW BLOCKED; Mazury BASE BLOCKED. Bez nowych danych geometrycznych nie wykonano kolejnych koron ani nie wznawiano identycznej próby runnera.
- Opracowano **nieprodukcyjny render_manifest** dla realnych, już zapisanych 3 warstw BASE Hiellego + shared sky_day; rozdzielczość 1672×941, source hashes według BACKLOG, wspólny transform warstw i jawny cover-center nieba. Materiały BASE oznaczone fixture, bez zmyślonej gotowości aplikacji.
- `scripts/wallpapers/render_fixture_manifest.py`: weryfikacja hashlib SHA-256 rzeczywistych PNG, wymiarów i alfy, kompozycja source-over w jednym kadrze; raport i obraz testowy powstaną dopiero po uruchomieniu w pełnym checkout. `tests/wallpapers/test_render_fixture_manifest.py`: **5/5 testów syntetycznych PASS lokalnie**, w tym kolejność, modyfikacja hashy, bezpieczeństwo ścieżek, ograniczenia transform i zakaz podnoszenia fixture do produkcji.
- Dodano metadane fixture w CANDIDATES oraz `audit/2026-11-23/m0-fixture-contract.json`. Pełny `audit_assets.py` i rzeczywisty kompozyt nie mogły być uruchomione bez pełnych PNG w środowisku lokalnym; runner 45104101736 wcześniej nie zaczął żadnego kroku. Brak nowych PNG/AI, nie ma dowodu działającego APK, nie ukończono PREVIEW.
- **Liczniki bez zmian**: 36 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 559 TODO; BASE 0/49, QA scen 0/49. Dzierżawa zostaje zwolniona w tym commicie; harmonogram aktywny.

## 2026-11-23T12:07:57.545Z — wallpaper-20261123-1300-refs-bialystok-olsztyn-opole

- Dzierżawa sprawdzona po commicie 54ec4a08560c4b00e3b9098c9f4ef0b5381bbc9e, trzy zadania REF z gotowymi zależnościami i kolejnością P0.
- Zweryfikowano wizualnie zdjęcia trzech miejsc: Białystok Pałac Branickich od ogrodów (portal miasta), zamek Olsztyn znad Łyny (Visit Olsztyn), Ratusz Opole od Rynku (portal miasta); niezależne zdjęcia Wikimedia Commons potwierdziły obiekty i metadane autor/licencja, ale nie zakładano identycznej osi aparatu.
- [Materiały](https://github.com/husk007/AA-launcher-/commit/54ec4a08560c4b00e3b9098c9f4ef0b5381bbc9e): sześć JSON w trzech scenach, 6/6 ponownie odczytano z przypiętego commitu, sprawdzono strukturę, UTF-8 i SHA-256. Wektor SHA-256 sprawdzono z hashlib, ale Python nie odczytał zdalnych bajtów (brak DNS w kontenerze). [Raport](audit/2026-11-23/ref-batch-bialystok-olsztyn-opole.json).
- Bilans **39 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 556 TODO**, razem 610. 0 nowych PNG, 0 wykorzystanych i 0 odrzuconych generacji, zaakceptowane BASE 0/49, kompletne QA scen 0/49. Hiellego/shared/Mazury nadal nierozwiązane, brak powtórzeń identycznych eksperymentów. Dzierżawa zwolniona; harmonogram aktywny.

## 2026-11-23T13:11:53.983Z — wallpaper-20261123-1401-refs-kielce-radom-czestochowa-11: trzy niezależne REF, blokady P0 zapisane z warunkami wznowienia

- Odczytano kanoniczne 610 rekordów, PRODUCTION-PLAN, ROADMAP, RUNBOOK, OUTPUT-CONTRACTS, AUTOMATION, CANDIDATES, REFERENCES i audyt z 22.11. Dzierżawa była pusta; przed pracą zapisano 3 × IN_PROGRESS i lease (commit [9b6dade](https://github.com/husk007/AA-launcher-/commit/9b6dade3df3be0974831b00369fb8eb835f3023d)), następnie zwolniono ją po trwałym odbiorze.
- W fazie P0 nie wracano bez nowych danych do tych samych przeszkód Hiellego i shared. Nie generowano koron ani dodatkowych wariantów. Sprawdzono zadania REF w kolejności **239 / 251 / 263** i ich niezależne, gotowe zależności.
- Obejrzano źródła zdjęciowe Kielce (front pałacu od dziedzińca), Radom (ratusz na rynku) i Częstochowa (brama i wieża Jasnej Góry). Dodatkowo sprawdzono źródła Commons, autorów i licencje; obrazy z odmiennych osi nie są mieszane. W każdym z 3 dokumentów REF opisano obecność architektury, zieleni, wody, opraw, okien, podłoża i elementów nietrwałych. Zdjęć nie kopiowano.
- Utworzono **6 plików JSON** (reference.json oraz camera.json) w 3 scenach. Po zapisie odczytano 6/6 przez GitHub connector z main, sprawdzono strukturę, UTF-8, wielkość i SHA-256; implementacja SHA-256 w JS została porównana z wektorami Python hashlib, jednak **Python nie hash-ował niezależnie pobranych zdalnych bajtów**. Raport maszynowy: [docs/wallpapers/audit/2026-11-23/ref-batch-kielce-radom-czestochowa.json](docs/wallpapers/audit/2026-11-23/ref-batch-kielce-radom-czestochowa.json). Żaden master BASE nie ma zatwierdzonego kadru ani alfy; audyt assetów PNG nie był uruchamiany.
- Prawdopodobieństwo ponownego powielenia przeszkód ograniczono przez zapis failure_key/warunku wznowienia w BACKLOG: wyposażenie Hiellego, lokalna przesłona DEPTH i korzenie, runner shared PREVIEW (job 137461318742: steps=[], log 404) oraz pełny master/rozdział wody Mazur. To nie oznacza usunięcia blokad; REVIEW/REWORK/BLOCKED pozostają bez zmiany.
- **Wynik:** REF DONE dla `kielce-palac-biskupow:REF`, `radom-ratusz:REF`, `czestochowa-jasna-gora:REF`; **42 DONE / 11 REVIEW / 2 REWORK / 2 BLOCKED / 553 TODO = 610**, 0 IN_PROGRESS, `active_run=null`. Zaakceptowane BASE **0/49**, sceny QA **0/49**, shared QA TODO. Nowe PNG **0**, generacje wykorzystane/odrzucone **0/0**, złożone podglądy **0**, APK nieweryfikowane. Harmonogram pozostawiono aktywny.

## 2026-11-23T14:05:28Z — wallpaper-20261123-1456-ref-bielsko-gliwice-zabrze: 3 niezależne REF

- Faza P0, zadania z gotowymi zależnościami: `bielsko-biala-ratusz:REF` (queue_order 275), `gliwice-radiostacja:REF` (287), `zabrze-wieza-cisnien:REF` (299). Hiellego BASE/DEPTH/TRUNKS, shared PREVIEW i BASE Mazur zachowują blokady z wcześniej zapisanymi failure_key i warunkami wznowienia.
- Odczytano aktualne roadmapy, plan, BACKLOG (610 rekordów parsowanych programowo), RUNBOOK, OUTPUT-CONTRACTS, AUTOMATION, LAYERED, audyt 22.11, CANDIDATES i RUNS; przed produkcją `active_run=null`, brak cudzego IN_PROGRESS. Utrwalono 3 × IN_PROGRESS z lease w [commicie 921e5da](https://github.com/husk007/AA-launcher-/commit/921e5da41fc5e007f73c39880d004b665ac0ab73), po trwałym wyniku dzierżawę zwolniono.
- Zweryfikowano zdjęcia Wikimedia Commons: Bielsko-Biała ratusz (Jacek Proszyk, CC0), Gliwice radiostacja (Tomasz Górny, CC BY-SA 3.0), Zabrze wieża ciśnień Zamoyskiego po rewitalizacji (Gabriel Wilk, CC BY-SA 4.0). Źródła obejrzano i opisano; zdjęć do repo nie kopiowano.
- Nowe materiały: 3 × `reference.json` + 3 × `camera.json`. Dla każdej sceny opisano architekturę, roślinność, wodę, lampy, okna, grunt, szczegóły charakterystyczne i zakazy dodawania obiektów bez dowodu. Natywne kadry BASE nie są zamrożone, nie stworzono PNG ani kompozytów.
- **Kontrola 6/6 JSON**: odczyt rzeczywistej treści z GitHub `main`, parsowanie i odtworzenie identycznych bajtów UTF-8; Python `hashlib.sha256` dla każdego pliku oraz niezależne porównanie Git blob SHA-1 (6/6 zgodnych) potwierdzają zgodność rekonstrukcji z zapisem. Nie pobierano tych plików bezpośrednio w kontenerze Python z GitHub — autoryzowany odczyt nastąpił w złączu, co jest jawnym ograniczeniem. [Raport z sześcioma SHA-256](audit/2026-11-23/ref-batch-bielsko-gliwice-zabrze.json).
- **Stany końcowe:** 45 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 550 TODO, 0 IN_PROGRESS = 610; zaakceptowane BASE 0/49, końcowe QA 0/49. Trzy nowe REF DONE, zero nowych PNG, 0 wykorzystanych i 0 odrzuconych generacji. `audit_assets.py` i `optimize_png_idat.py` bez zastosowania dla sześciu JSON. Bez testu APK, animacji i nowego renderera.
- Następny etap: rzeczywista ocena wyposażenia i nasadzeń Hiellego / shared native QA po odzyskaniu pełnego checkoutu, a gdy warunki nadal nie uległy zmianie — kolejne niezależne REF w kolejności P0. Zakres 49 scen i harmonogram pozostają bez zmian.

## 2026-11-23T15:16:41.220Z — wallpapers-20261123T1504Z-ref-sopot-elblag-kalisz: REF Sopot, Elbląg, Kalisz

- Faza P0, 610 niezmienionych etapów; po sprawdzeniu pustego `active_run` i HEAD `eb6abf4a` zajęto 3 × IN_PROGRESS i zapisano lease w commicie [45805c82](https://github.com/husk007/AA-launcher-/commit/45805c82d4c09faa4831b1efdc3d2d68bf655edd). Wybrano niezależne REF o queue_order 311, 323, 335, gdy wcześniejsze klucze blokad pozostawały bez nowych danych.
- Obejrzano obrazy fotograficzne Sopot molo od pomostu ku lądowi, Elbląg Brama Targowa od rynku i Kalisz ratusz. Zweryfikowano źródła Commons oraz licencje CC0/CC BY-SA; odrębnych perspektyw nie scalono. Zapisano inwentaryzację zabudowy, wody, zieleni, świateł, okien, podłoża i plan separacji bez wymuszonych obiektów ani wyłączeń. Oryginalnych fotografii nie kopiowano.
- Commit [514eead](https://github.com/husk007/AA-launcher-/commit/514eead43e321825b3f474a6816d967f7602acf7) trwale zapisał 3 × `reference.json` i 3 × `camera.json`. 6/6 przeczytanych przez GitHub connector z tego commitu, odtworzonych bajtowo w Pythonie i przeliczonych `hashlib.sha256`, z niezależnym testem ich Git blob SHA-1. Container nie miał bezpośredniego DNS do GitHub; limit odczytu opisano w raporcie. [Pełny raport](audit/2026-11-23/ref-batch-sopot-elblag-kalisz.json).
- NOWE DONE: `sopot-molo:REF`, `elblag-brama-targowa:REF`, `kalisz-ratusz:REF`. Żaden BASE, DEPTH, preview ani scena nie zostały zaakceptowane. Obrazy PNG 0, generacje wykorzystane 0, odrzucone 0, kompozyty 0, test APK niewykonany; `audit_assets.py` i `optimize_png_idat.py` nie wykonywane dla pakietu samych JSON.
- Bilans po zwolnieniu lease: **48 DONE / 11 REVIEW / 2 REWORK / 2 BLOCKED / 547 TODO / 0 IN_PROGRESS = 610**, zaakceptowane BASE **0/49**, pełne QA scen **0/49**. Hiellego korzenie/przesłony, shared runner i Mazury nadal wymagają nowego wejścia. Harmonogram pozostawiony aktywny.

## 2026-11-23T16:15:00Z — wallpapers-20261123T1602Z-hiellego-semantic-review: rzeczywisty przegląd BASE Hiellego

- P0, lease zapisano przed przeglądem w commicie `d5fcae7c88058de45094a41e28079d7ec99154a1`; na początku 610 rekordów, `active_run=null`, poprzednie 48 DONE.
- Porównano źródłową fotografię Onet nr 1 z rzeczywistym obrazem BASE v7 z `docs/wallpapers/audit/2026-11-22/trunks-evidence.jpg` (nie z promptem ani samymi maskami). Wybrany kadr Onet pokazuje **drzewa po prawej w nawierzchni i barierkę po lewej**; BASE v7 przedstawia **duży rząd pustych betonowych donic po lewej i brak zgodnego rzędu drzew po prawej**. Historyczny kadr MWFC jest z przeciwnego kierunku i nie może usprawiedliwiać mieszania geometrii. Brak dowodu aktualności stanu ulicy w 2026.
- W istniejącym audycie punkty (427,834), (300,864) to zewnętrzne naroża donic i odrzucone korzenie; DEPTH nadal nie ma poprawnych lokalnych przesłon. Nie generowano koron ani nowych wariantów.
- **Wynik:** `zyrardow-hiellego:BASE` REVIEW → REWORK (dowód w `docs/wallpapers/audit/2026-11-23/hiellego-planting-reference-v1.json` i `assets/wallpapers/scenes/zyrardow-hiellego/planting_review.json`). Pozostałe zablokowane etapy bez zmiany; BASE pixels i hashe historyczne nietknięte. Statusy **48 DONE / 10 REVIEW / 3 REWORK / 2 BLOCKED / 547 TODO / 0 IN_PROGRESS**; 0/49 BASE i 0/49 pełnych QA. 0 nowych PNG, 0 generacji wykorzystanych/odrzuconych, 0 nowych złożeń, 0 testów APK.
- Warunek wznowienia: nowa, potwierdzona geometria jednego wybranego kadru i poprawione BASE z miejscami nasadzeń, potem nowe przesłony, korzenie i realny kompozyt. Zamknięto lease; harmonogram nadal aktywny.

## 2026-11-23T17:05:14Z — wallpapers-20261123T165822Z-ref-lubuskie-plock: 3 niezależne REF

- Etapy DONE: `gorzow-katedra:REF`, `zielona-gora-ratusz:REF`, `plock-wzgorze-tumskie:REF`. Każdy ma fotograficzną źródłową referencję Commons, sprawdzone autorstwo/licencję i inventaryzację 6 klas materiałów, bez mieszania punktów widzenia.
- Trwałe wyniki: 6 JSON `reference.json` i `camera.json`; commit źródłowy [4225ab9d92b2301951d5ff6dd62c08e8731f1e6e](https://github.com/husk007/AA-launcher-/commit/4225ab9d92b2301951d5ff6dd62c08e8731f1e6e); dokładne bajty odtworzone lokalnie i porównane `hashlib.sha256` oraz Git blob SHA-1 z GitHub na pinowanym commitcie. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-gorzow-zielona-plock.json).
- Wykonano kontrolę schematu 3/3. Żaden master nie został wygenerowany; natywna geometria, maski głębi, przesłony i QA scen pozostają do wykonania. Nie dodano N_A ani waivers.
- Stan: DONE 51, REVIEW 10, REWORK 3, BLOCKED 2, TODO 544, IN_PROGRESS 0; zaakceptowane BASE 0/49, pełne QA 0/49. Nowe PNG, kompozyty, generacje wykorzystane/odrzucone: 0/0/0/0.
- Blokady pilota nie zmienione: Hiellego REWORK (wyposażenie/nasadzenia, DEPTH, TRUNKS), shared PREVIEW (runner zero-step / binaria) oraz Mazury BASE (woda, trzciny, zapis binarny). Nie ponawiano identycznych prób. Lease zamknięta.

## 2026-11-23T18:02:10.038Z — wallpapers-20261123T175614Z-ref-legnica-tarnow-koszalin

- Faza P0; lease zapisany przed badaniem źródeł, zwolniony po odczycie wyników. Zmieniono tylko trzy niezależne REF według queue_order (383, 395, 407); główne blokady pilota miały niezmienione failure_key i warunki wznowienia.
- DONE: `legnica-kramy-sledziowe:REF`, `tarnow-ratusz:REF`, `koszalin-katedra:REF`. Dla każdej sceny dodano `reference.json` i `camera.json`: jedno ujęcie fotograficzne, rzeczywiste elementy, prawa/ograniczenia, inwentaryzację zabudowy/roślinności/wody/okien/świateł i brak zamrożenia mastera.
- 6/6 nowych plików JSON odczytano z commitu `82b74c1815ce069421775df715a2bc6008a18018`; Git blob SHA-1 identyczne z lokalnymi oryginalnymi bajtami, ich SHA-256 wcześniej policzył Python `hashlib`. To dowód tożsamości pliku, a nie zaakceptowanego obrazu.
- Zasoby produkcyjne: PNG 0; BASE 0/49; kompletne QA scen 0/49; imagegen użyte 0, odrzucone 0; nowe kompozyty 0. Nie przeprowadzano audytu/kompresji PNG, bo nie zmieniono obrazów. Brak testu APK lub shared PREVIEW.
- Status końcowy: 54 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 541 TODO (=610). Raport: `docs/wallpapers/audit/2026-11-23/ref-batch-legnica-tarnow-koszalin.json`. Poprzednie wpisy pozostawiono.
## 2026-11-23T19:09:47.763Z — wallpapers-20261123T1903Z-ref-slupsk-ksiaz-tatry

- W P0 odzyskano stan i zapisano dzierżawę w BACKLOG przed przeglądem; w run zamknięto etapy wg queue_order (419, 431, 443): `slupsk-ratusz:REF`, `walbrzych-ksiaz:REF`, `region-tatry:REF`.
- Każda scena: `reference.json` i `camera.json` z jednym obejrzanym kadrem, źródłem i oddzielnie licencjonowaną fotografią Commons, inwentaryzacją terenu, zabudowy, roślinności, wody, świateł i okien. Bez utrwalania natywnej geometrii BASE i bez kopiowania fotografii.
- Sześć nowych obiektów Git Blob ponownie odczytano i sprawdzono JSON, długość UTF-8 i SHA-256 (samodzielna implementacja JS sprawdzona na pustym tekście i `abc`); niezależnego `hashlib` Python ani pełnego `audit_assets.py` nie uruchomiono z powodu braku repo checkoutu w kontenerze.
- Wynik: 57 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 538 TODO. Nowe PNG 0, zaakceptowane BASE 0/49, pełny QA scen 0/49, użyte/odrzucone generacje 0/0, nowe kompozyty 0. Powtarzające się bramki Hiellego / shared / Mazury niezmienione; bez ponawiania odrzuconych korzeni.
- Raport: `docs/wallpapers/audit/2026-11-23/ref-batch-slupsk-ksiaz-tatry.json`. Lease zwolniona przed publikacją. Żaden renderer ani APK nie zostały uznane za przetestowane.

## 2026-11-23T20:16:49.747Z — wallpapers-20261123T2002Z-regional-ref-and-shared-check

- P0: po inspekcji audytu Hiellego, stanu shared i bieżącego BACKLOG wybrano trzy gotowe niezależne REF (queue_order 455, 467, 479). Lease utrwalono w commicie c94a8604, utrzymano jeden zapis do main i nie używano force.
- **DONE**: `region-beskidy:REF` (Babia Góra, zdj. Andrzej Otrębski); `region-bieszczady:REF` (Połonina Caryńska, Pudelek); `region-karkonosze:REF` (Śnieżne Kotły, Semper_lupus). Bieszczady i Karkonosze skorygowano po sprawdzeniu `REFERENCES.md`, aby nie mylić ich z Połoniną Wetlińską ani Śnieżką. Karkonosze: wybrany dolny kadr pokazuje jeden kocioł, drugi pozostaje poza kadrem, nie został dopisany wizualnie.
- 6 `reference.json`/`camera.json` z jednym źródłem na scenę, inwentaryzacją architecture/vegetation/water/windows/lights i jawnym brakiem zamrożonej geometrii. Oryginałów fotografii nie skopiowano. Sześć opublikowanych blobów ponownie odczytano; długość, Git SHA-1 i SHA-256 zgodne z niezależnym Python `hashlib` na finalnych bajtach.
- Shared: sprawdzono GitHub Actions #45104101736, job native-qa zawiódł przed jakimkolwiek krokiem (steps=0). Nie udawano, że uruchomiono skrypt i nie podniesiono `shared:PREVIEW`. Również APK #45162432571 kończy się zerowym przebiegiem kroków. Generator 0 wykorzystanych / 0 odrzuconych, PNG 0, kompozyty 0.
- Przy braku lokalnego pełnego checkoutu i nowych PNG nie uruchomiono `audit_assets.py`/kompresji; REF zweryfikowano parserem JSON, inwentaryzacją i hashlib. Narzędziowe PASS nie oznacza zaakceptowanego BASE.
- Wynik: DONE 60, REVIEW 10, REWORK 3, BLOCKED 2, TODO 535; zaakceptowane BASE **0/49**, pełne QA scen **0/49**. Powtarzające się blokady: wyposażenie/nasadzenia, przesłony i korzenie Hiellego, runner shared PREVIEW i wodno-roślinny master Mazur. Raport `docs/wallpapers/audit/2026-11-23/ref-batch-beskidy-bieszczady-karkonosze.json`. Lease zwolniona.


## 2026-11-23T21:06:46.232Z — P0: niezależne regiony Bałtyk, Kaszuby, Jura

- Odczytano bieżący PRODUCTION-PLAN, audyt Hiellego, BACKLOG i poprzednie RUNS. Poprzedni przebieg zwolnił dzierżawę; aktywne zadania IN_PROGRESS: 0. Utworzono nowy lease i najpierw utrwalono trzy REF jako IN_PROGRESS na main.
- Wykonano `region-baltyk:REF` (nadmorska plaża i wydmy widziane ukośnie z góry), `region-kaszuby:REF` (Jezioro Ostrzyckie z Jastrzębiej Góry w Ostrzycach) i `region-jura:REF` (Ogrodzieniec). Każdy ma `reference.json` oraz `camera.json`; uwzględniono teren, wodę, roślinność, zabudowę, okna i lampy. Nie kopiowano źródłowych fotografii.
- Zdalny odczyt sześciu plików i porównanie SHA-256 dla bajtów UTF-8 wykonano w JS; niezależne Python `hashlib` zweryfikowało testowe wektory (puste, abc, polski tekst). Nie było bezpośredniego Python-hashlib plików GitHub ze względu na brak lokalnego checkoutu/DNS. Szczegóły i sześć hashy: `docs/wallpapers/audit/2026-11-23/ref-batch-baltyk-kaszuby-jura.json`.
- Źródła fotograficzne są tylko podstawą referencji, bez prawa do skopiowania pikseli do paczki. Bałtycki kadr lotniczy wymaga ostatecznego potwierdzenia przed BASE, bo plan ogólny zakłada niski horyzont. Nie zamrażano geometrii, nie przypisywano N_A ani output_waivers.
- Hiellego REWORK (wyposażenie/nasadzenia, przesłony i korzenie), shared PREVIEW BLOCKED (runner 0 kroków) i Mazury bez nowych danych. Nie ponawiano bezcelowych generacji.
- Wynik: **63 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 532 TODO = 610**. BASE **0/49**, pełne QA scen **0/49**; grafiki PNG 0, kompozyty 0, Imagegen wykorzystane/odrzucone 0/0. Audyt PNG i bezstratna kompresja nie były uruchamiane, bo nie było nowych PNG. Harmonogram aktywny.


## 2026-11-23T22:07:59.466Z — wallpapers-20261123T2201Z-regional-ref-final-six

- W P0 sprawdzono niezajętą dzierżawę, zapisano IN_PROGRESS przed przeglądem fotografii, zakończono 3 REF w kolejności 539/551/563. HEAD sprawdzono przed publikacją, bez force i bez przejmowania cudzej pracy.
- **DONE**: `region-bialowieza:REF`, `region-roztocze:REF`, `region-pojezierze-pomorskie:REF`. Dla każdego są rzeczywiste `reference.json` i `camera.json` z jednym obejrzanym kadrem, sześcioma klasami inwentaryzacji i jawnymi ograniczeniami. Odnośniki do zdjęć są zewnętrzne; fotografii nie dystrybuowano.
- 6/6 rzeczywistych blobów GitHub odczytano z przypiętego commitu ef0ae3a0c5a0e172aedeeaa6d33da49fb696b936, przeparsowano, sprawdzono rozmiar UTF-8, Git SHA-1 i SHA-256 w JS. **Nie** wykonano niezależnego `hashlib` na pobranych bajtach w kontenerze (brak dostępu do repo binarnego); to jawna luka kontrolna, a nie zaliczony test Pythona.
- **Stan:** 66 DONE / 10 REVIEW / 3 REWORK / 2 BLOCKED / 529 TODO, łącznie 610. BASE 0/49, pełne QA 0/49, nowe PNG 0, kompozyty 0, Imagegen 0/0. Brak uruchomienia `audit_assets.py` i kompresji, bo nie zmieniano PNG.
- Blokady P0 bez zmiany: Hiellego wyposażenie/nasadzenia, DEPTH, TRUNKS; shared PREVIEW runner 0 kroków; Mazury woda/trzciny. Nie generowano koron na odrzuconych kotwicach; zwolniono lease.
- Raport: `docs/wallpapers/audit/2026-11-23/ref-batch-bialowieza-roztocze-drawsko.json`.

## 2026-11-23T22:08:20Z — uzupełnienie P0 i Śniardwy v2

- Potwierdzono zgodność 38 PNG P0 z archiwum na podstawie sum Git. Dodano 10 nocnych podglądów, trzy sezonowe Hiellego i zbiorcze zestawienie. Starszy podział Hiellego v4 opiera się o materiał zastąpiony przez v7.
- Z jednego nowego kadru Śniardw (1672 × 941) wydzielono dwa plany terenu, wodę, trzciny nad wodą i maskę tafli. Zapisano źródło i podglądy złożenia. Przy wyłączonych trzcinach są miejscami widoczne ślady łodyg, a nasady na brzegu nadal są częścią podłoża. Do sprawdzenia pozostaje wysokość kamery i zgodność linii brzegu z referencją.
- Mazury BASE REVIEW. 66 DONE, 11 REVIEW, 3 REWORK, 1 BLOCKED, 529 TODO. Zaakceptowane BASE 0/49, pełne QA scen 0/49.


## 2026-11-23T23:03:00Z — końcowe trzy REF regionalne

- DONE: `region-zulawy:REF`, `region-dolina-wisly:REF`, `region-mazowsze:REF`. Wybrano i wizualnie oceniono fotografię Palczewa (bez kompletnych skrzydeł), lotniczy kadr łach Wisły oraz mazowiecką drogę wierzbową w Dręszewie. Dręszew nie jest Kampinosem; punkt ten jawnie różni się od wcześniejszego przykładu w REFERENCES, zachowując regionalny motyw.
- Wymagane dwa JSON na scenę. Wszystkie 49 etapów REF oznaczone jako DONE; nie oznacza to ukończenia BASE ani właściwego QA scen.
- Po utworzeniu blobów Git sprawdzić 6 odczytów z przypiętego HEAD, bajty i SHA-256. Przy braku lokalnego checkoutu nie deklarować Python `hashlib` na finalnych bajtach ani pełnego `audit_assets.py`.
- Nie powstał PNG, nowa generacja, kompozyt ani zmiana statusów P0 Hiellego, shared lub Mazur. Blokady zostają z dotychczasowymi warunkami wznowienia.
- [Raport](audit/2026-11-23/ref-batch-zulawy-wisla-mazowsze.json).

## 2026-11-24T00:00:11Z — P0, niezależna bramka techniczna shared PREVIEW

- Dziedziczony stan pobrany z main (610 rekordów), brak aktywnej dzierżawy; IN_PROGRESS i lease zapisane przed pracą, po wykonaniu zwolnione.
- Dodano `scripts/wallpapers/verify_base_layers.py`: niezależne otwarcie rzeczywistych warstw PNG z BACKLOG, kontrola SHA-256 przez Python hashlib, wymiarów, natywnego RGBA oraz dokładne porównanie z `base_reference.png`. Zakaz nadania produkcyjnego DONE samym testem.
- Sześć testów lokalnych na syntetycznych PNG przechodzi (6/6). Świadomie nie są dowodem działania dla rzeczywistych 20 shared. Zmieniono `build_shared_native_qa.py`, aby używał fizycznego złożenia trzech warstw BASE, nie tylko spłaszczonego mastera. Workflow udostępnia diagnostykę jako artifact, nie publikuje samodzielnie do main.
- Wcześniejszy job 137461318742: failure, zero kroków; przyczyna nadal niewiadoma. Nie odtwarzano bez nowych wejść. Hiellego BASE/DEPTH/TRUNKS nadal REWORK; bez nowych koron. `shared:PREVIEW` pozostaje REVIEW, `shared:QA` TODO.
- W tej sesji bez pełnego lokalnego checkoutu nie wykonano narzędziowego audytu wszystkich realnych PNG, nie utworzono kompozytu produkcyjnego i nie zbudowano APK. PNG 0; imagegen 0/0; BASE 0/49; pełne QA scen 0/49. Raport: `docs/wallpapers/audit/2026-11-24/p0-native-base-gate.json`.


## 2026-11-24T01:00:05Z — P0, ocena alternatywnych BASE

- `zyrardow-kosciol:BASE`, `region-mazury:BASE`: REVIEW → REWORK po obejrzeniu istniejących repozytoryjnych kompozytów oraz udokumentowanych fotoreferencji. Oceniono też trzy izolowane PNG Mazur; woda zawiera ślady trzcin, a piasek nasady. Dla kościoła przybliżona relacja rozstawu wież do wysokości fasady 0,46 w kandydacie wobec 0,22–0,23 na zdjęciach (ocena wizualna, nie kalibracja kamery).
- Zapisano dwa nowe failure_key i warunki wznowienia. Hiellego i shared PREVIEW bez zmian. Brak lokalnego checkoutu (DNS GitHub), brak pełnego audit_assets.py i hashlib dla obrazów; nie zmieniano PNG. 0 nowych kompozytów/generacji, 0 zaakceptowanych BASE, 0 pełnych QA. 69 DONE / 10 REVIEW / 5 REWORK / 526 TODO; 610 rekordów. Dzierżawa zwolniona, bez P2.
- Raport: [p0-alternate-base-review.json](audit/2026-11-24/p0-alternate-base-review.json). SHA-256 lokalnego raportu (Python hashlib): ce493e15b2e9283e4e3b79318a9a248904924497f5a02f1a70c31ee1e5699569; zdalny readback do weryfikacji po publikacji.


## 2026-11-24T03:00:32Z — odzyskanie P0 shared metadata/repeat gate

- P0 shared PREVIEW: odtworzono wygasłą dzierżawę, przejrzano 20 rzeczywistych metadanych. Naprawiono błąd tekstowego compositing cirrus, błędny krok powielania miniatur i pomiar krawędzi w skali miniatury. 10/10 lokalnych testów pomocniczych PASS (wycinki metadanych i syntetyczne fixtures). Brak pełnych PNG/checkoutu, audytu PNG i kompozytów, więc shared PREVIEW REVIEW, QA TODO. 69 DONE, 10 REVIEW, 5 REWORK, 526 TODO; 610 rekordów, BASE 0/49, pełne QA 0/49, PNG/generacje 0.
- Raport: [p0-shared-metadata-repeat-gate.json](audit/2026-11-24/p0-shared-metadata-repeat-gate.json). Brak force; dzierżawa zwolniona w końcowym commicie.

## 2026-11-24T04:08Z — P0, odzyskane warstwy i kompozyty testowe

**Kontrola 2026-11-24T04:08Z:** P0: odzyskano archiwum P0, sprawdzono 9 rzeczywistych warstw RGBA (audit_assets.check_file 9/9) i zlozono 6 lokalnych natywnych kompozytow na tlach testowych. Warszawa BASE REWORK (brak basenu fontanny), Krakow i Gdansk REVIEW, Hiellego REWORK po dodatkowej kontroli referencji. 69 DONE, 9 REVIEW, 6 REWORK, 526 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. PNG produkcyjne/generacje 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-recovered-fixtures.json).

- Archiwalne bajty: hashlib, 9/9 zgodnych z manifestami i aktualnymi identyfikatorami Git; 2 duze zdalne PNG niedostepne. Bez pelnego audytu produkcyjnego i oryginalnych masterow. 6 PNG lokalnie, 1 miniatura JPG w dokumentacji. Dzierzawa zwolniona; shared PREVIEW bez zmiany.

## 2026-11-24T04:53:48Z — Bałtyk, Kaszuby i Jura: 10 nowych grafik warstwowych

- Bałtyk: 4 PNG. [Manifest](../../assets/wallpapers/candidates/region-baltyk-v1/base_manifest.json) i [podgląd](../../assets/wallpapers/candidates/region-baltyk-v1/preview_layers.jpg). Wysokość i orientacja ujęcia względem zdjęcia referencyjnego. Trawy wydmowe są częścią bliższego terenu; wymagają rozdzielenia do wariantów sezonowych. Nieruchome drobne fale są częścią wody; do oceny przed animacją przyboju.
- Kaszuby: 3 PNG. [Manifest](../../assets/wallpapers/candidates/region-kaszuby-v1/base_manifest.json) i [podgląd](../../assets/wallpapers/candidates/region-kaszuby-v1/preview_layers.jpg). Sprawdzić z fotografią kształt półwyspu i szerokość jeziora. Sprawdzić styki tafli przy obu cyplach i zieleń zbocza przed wariantami sezonowymi.
- Jura Krakowsko-Częstochowska: 3 PNG. [Manifest](../../assets/wallpapers/candidates/region-jura-v1/base_manifest.json) i [podgląd](../../assets/wallpapers/candidates/region-jura-v1/preview_layers.jpg). Porównać obrys i proporcje ruin z fotografią Ogrodzieńca. Ręcznie prowadzone granice skał i murów wymagają oceny z bliska; możliwe lokalne pozostawienie fragmentów skał na warstwie murów.
- Zapisano także trzy wygenerowane kadry źródłowe, trzy podglądy i manifesty. Wszystkie 10 wyników ma format PNG RGBA 1672 × 941. Sprawdzono zgodność pikseli z bazą po wykluczowaniu nieba, osobno granice ról i wyodrębnioną wodę lub architekturę.
- 69 DONE, 12 REVIEW, 6 REWORK, 523 TODO. Zaakceptowane BASE 0/49, pełne QA scen 0/49.


## 2026-11-24T05:04:31.197Z — P0 independent regional native review

**Kontrola 2026-11-24T05:04:31.197Z:** P0 — niezalezny odbior nowych kandydatow Baltyku, Kaszub i Jury: 10 rzeczywistych PNG RGBA8 zdekodowanych, 3 podglady i 3 dokladne fotoreferencje obejrzane. BASE wszystkich trzech REVIEW -> REWORK (kadr i semantyka granic). 69 DONE, 9 REVIEW, 9 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49; nowe PNG/kompozyty/generacje 0. Brak masterow i pelnego audytu Python.

- region-baltyk:BASE BALTIC_CAMERA_AND_SURF_OWNERSHIP: Niezgodna wysoka perspektywa referencji; prostokatne fragmenty przyboju pozostaja w terenie, 16 skokow granicy wody >=8 px, max 25 px; trawa w terenie.
- region-kaszuby:BASE KASZUBY_VIEW_AND_BANK_OWNERSHIP: Niska kamera i uproszczona zatoka zamiast wysokiego punktu widokowego; zielony fragment brzegu w wodzie, cztery skoki >=8 px, max 20 px.
- region-jura:BASE JURA_CASTLE_FRAME_AND_ROCK_OWNERSHIP: Zblizenie ruin zamiast szerokiej panoramy; fragmenty ostancow w architekturze i wielokatne granice muru/skaly.
- Report: [p0-regional-native-review.md](audit/2026-11-24/p0-regional-native-review.md), local Python hashlib SHA-256: 76e2a4b1a1379ba87ee1c1ac06b6aba7ddaf9bd9a9530ba976817f652893d215 (4964 bytes). Existing PNG untouched; no runtime promotion. Lease released.


## 2026-11-24T06:12:00Z — wallpapers-20261124T0601Z-urban-fixture-qa

**Kontrola 2026-11-24T06:12:00Z:** P0 — Wroclaw, Poznan, Lodz: 3 BASE REVIEW -> REWORK po porownaniu rzeczywistych kompozytow i 3 wybranych fotografii. 9 zrodlowych PNG: 9/9 lokalnych kontroli check_file PASS, 6/9 pelnych zdalnych SHA-256; 6 kompozytow i 3 mapy rol lokalnie (nie runtime). 69 DONE, 6 REVIEW, 12 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. 0 nowych produkcyjnych PNG/generacji/DONE.

- wroclaw-ratusz:BASE / WROCLAW_EAST_GABLE_AND_CAMERA; poznan-ratusz:BASE / POZNAN_LOGGIA_TURRET_STAIRS_CAMERA; lodz-manufaktura:BASE / LODZ_FINISHING_BUILDING_WATER_INVENTORY. Przyczyny i warunki wznowienia w BACKLOG.
- Archiwalne warstwy: Python hashlib i Git blob zgodne z BACKLOG. 6 warstw terenu odczytanych zdalnie i zweryfikowanych SHA-256 JS; 3 architektury nie zwracaja bajtow. Brak oryginalnych masterow. Nie uznano pelnego audytu ani produkcyjnego PREVIEW.
- [Raport](audit/2026-11-24/p0-urban-native-review.md), lokalny hashlib SHA-256 c01ddc1a6c1cce406806579ab7da075bcfb495c5ea470d8095001fe90f1f6e01 (4594 bytes). Lokalna paczka QA zawiera 9 diagnostyk, bez publikowania ich jako runtime. Dzierzawa zwolniona, bez force. Harmonogram pozostaje aktywny.


## 2026-11-24T07:10:00Z — wallpapers-20261124T070032Z-remaining-urban-review

P0: Katowice, Gdynia, Szczecin BASE REVIEW -> REWORK. 9 source PNG archive SHA-256 and recorded Git blob match, 9/9 file checks PASS; 6 native contrast composites + 3 ownership maps locally, not runtime. 69 DONE, 3 REVIEW, 15 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. No new production PNG/generations/DONE. No full remote binary readback.

- katowice-spodek:BASE / SPODEK_ROOF_SUPPORTS_CAMERA; gdynia-dar-pomorza:BASE / GDYNIA_BOW_ORIENTATION_RIGGING_WATER; szczecin-waly-chrobrego:BASE / SZCZECIN_RIVER_VIEW_AND_WATER_MISSING.
- [Raport](audit/2026-11-24/p0-remaining-urban-review.md). Local fixtures only; no new master or full audit. Lease released.


## 2026-11-24T08:12:00Z — wallpapers-20261124T080103Z-two-base-lossless

P0: Krakow and Gdansk BASE REVIEW -> REWORK against exact selected photographs; six native PNGs tested losslessly (4147123 -> 4135234 bytes), three local composites, one exposed-water candidate PNG published. No new production BASE or DONE; 69 DONE / 1 REVIEW / 17 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations.

- [Raport](audit/2026-11-24/p0-krakow-gdansk-lossless.md). [Maska testowa](../../assets/wallpapers/candidates/field-batch-v1/gdansk-zuraw/qa/water-exposed-mask-fixture.png). Full master bytes and native shared QA unavailable. Lease released; no force.

## 2026-11-24T09:08:00Z — wallpapers-20261124T0903Z-shared-native-transport

P0 shared PREVIEW: 32/32 actual splash atlas cells nonempty with clear borders; 3 exact cells exported as one candidate PNG; 2 native scene fixture composites + 2 overlay and 2 BASE diagnostics locally. 6 contact checks PASS; light pavement visibility weak; no production approval. 69 DONE / 1 REVIEW / 17 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations/new DONE.

- [Raport](audit/2026-11-24/p0-shared-splash-atlas.md), local Python hashlib SHA-256 6f9a90f94d55b68d8663a18f0e7e419408d2794d171b1b0b736c4cd1457f80ca (4831 bytes). [Fixture](../../assets/wallpapers/candidates/shared-preview-splash-v1/splash-three-cells-fixture.png). Full native shared transport and complete audit still missing. No runtime promotion; lease released, no force.

## 2026-11-24T10:05:00Z — wallpapers-20261124T1000Z-exact-native-transport

P0 shared PREVIEW: recovered real moon disc/cumulus and six BASE layers (8 local SHA-256 matches, 6 full remote); 8 native scene composites, 4 crop/strip diagnostics, 4015 opaque foreground test pixels with zero leakage, 22/22 local file checks, lossless local trial saves 285425 B. One exact candidate PNG; no production promotion. 69 DONE / 1 REVIEW / 17 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations/new DONE.

- [Raport](audit/2026-11-24/p0-shared-celestial-occlusion.md), local Python hashlib SHA-256 950fca9e6c1e30bedb40ba612b1dda79fdec8a56f989ea13593ce039358c2de9 (3889 bytes). [Fixture](../../assets/wallpapers/candidates/shared-preview-celestial-v1/opaque-foreground-two-crops-fixture.png). No full native shared audit, new BASE approval, or runtime change. Lease released; no force.

## 2026-11-24T11:06:00Z — wallpapers-20261124T1101Z-fog-repeat-native

P0 shared fog: full connector-byte SHA-256 and native alpha scan of two sources; repeat gaps >=152/275 px, explicit tileable=false conflicts with horizontal-repeat contract. FOG_FAR/FOG_NEAR DONE -> REWORK. Two exact reduced samples, 4 sampled-fog scene composites, 2 baselines, 15/15 local file checks, one candidate PNG. 67 DONE / 1 REVIEW / 19 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations/new DONE.

- [Raport](audit/2026-11-24/p0-shared-fog-repeat.md), local Python hashlib SHA-256 143e5ec319d65335ff7bc34a4236a2782e2dc53f86531ac6eac931dc8e2603ca (5068 bytes). [Fixture](../../assets/wallpapers/candidates/shared-preview-fog-v1/fog-repeat-sampled-fixture.png). New fog failure key and resumption condition in BACKLOG. Samples only; full native audit still outstanding. Lease released; no force.


## 2026-11-24T12:05:09Z — wallpapers-20261124T1201Z-periodic-fog-repair

P0 fog: two new native 1280x720 periodic candidate PNGs; boundary alpha delta 0 and median repeat gap 0 for both, 4 real BASE fixture composites at two offsets, 18/18 file checks. Visual weakness (regular ribbons, low intensity), keep both tasks REWORK; no production promotion. 67 DONE / 1 REVIEW / 19 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0.

- [Raport](audit/2026-11-24/p0-native-periodic-fog-repair.md). [Far candidate](../../assets/wallpapers/candidates/shared-fog-periodic-v1/fog_far-periodic-v1.png), [near candidate](../../assets/wallpapers/candidates/shared-fog-periodic-v1/fog_near-periodic-v1.png). Source and candidate hashes, explicit procedural origin, local composition checks, failure key and next condition recorded. Lease released, no force.


## 2026-11-24T13:05:00Z — wallpapers-20261124T1301Z-precipitation-atlas

P0: SNOW_FALL/HAIL original overlays fail atlas contract (missing cell metadata); both DONE -> REWORK. 928/666 native connected components, 8+6 exact isolated sprites exported as two candidate PNGs with cell metadata, 4 actual BASE composites, 19,284 covered back-particle pixels, 0 leaks, 24/24 local file checks. Distinction remains weak at screen scale. 65 DONE / 1 REVIEW / 21 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0.

- [Raport](audit/2026-11-24/p0-precipitation-atlas-extraction.md). Two candidate PNGs and cell metadata in assets/wallpapers/candidates/shared-precipitation-atlas-v1. No production promotion. Lease released, no force.


## 2026-11-24T14:08:00Z — wallpapers-20261124T1400Z-fog-style-refinement

P0 fog v2: 2 native procedural candidates, 4 new v2 BASE fixture composites plus 2 v1 comparisons; mean alpha 2.50→7.12 and 4.05→16.74, zero horizontal edge alpha delta, zero far-fog leakage on opaque material-order test. 20/20 local file checks; visible improvement but cloud-like bands remain, both REWORK. 65 DONE / 1 REVIEW / 21 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0.

- [Raport](audit/2026-11-24/p0-fog-style-refinement.md). Do not regenerate this procedural profile again without new evidence. Resume with an artistic natural-fog source/texture (or approved distinct style reference) and full-byte access, compose both depths against actual BASE with local occluders, compare at dashboard scale. Horizontal seam and intensity weakness are no longer the only blockers. No production promotion. Lease released in final commit; no force.

## 2026-11-24T14:19:35Z — 10 warstw regionalnych

- Tatry — 3 warstwy. [Manifest](../../assets/wallpapers/candidates/region-tatry-v1/base_manifest.json) i [podgląd](../../assets/wallpapers/candidates/region-tatry-v1/preview_layers.jpg). Porównać układ Mięguszowieckich Szczytów i Mnicha z fotografią. Sprawdzić granice kamieni i drobnej roślinności na brzegu przy powiększeniu.
- Bieszczady — 3 warstwy. [Manifest](../../assets/wallpapers/candidates/region-bieszczady-v1/base_manifest.json) i [podgląd](../../assets/wallpapers/candidates/region-bieszczady-v1/preview_layers.jpg). Sprawdzić profil połoniny z fotografią. Warstwa roślinności pierwszego planu obejmuje większe skupiska. Cienkie łodygi i część runa nadal leżą w bazie; wymiana sezonowa wymaga także uzupełnienia podłoża pod wycięciami.
- Roztocze — 4 warstwy. [Manifest](../../assets/wallpapers/candidates/region-roztocze-v1/base_manifest.json) i [podgląd](../../assets/wallpapers/candidates/region-roztocze-v1/preview_layers.jpg). Porównać wysokość kamery i zakończenie kładki z referencją. Sprawdzić w powiększeniu wąskie słupki i prześwity balustrady. Oddzielna warstwa przechowuje widoczne piksele kładki; pod piaskiem i wodą nie rekonstruowano miejsc, które zasłania. Na części koron drzew przy linii nieba pozostaje słaby fioletowy zafarb.
- Trzy oryginalne kadry, 10 warstw RGBA 1672 × 941 oraz podglądy jasnego i ciemnego nieba, granic ról i jednej odizolowanej warstwy w każdej scenie.
- BASE trzech scen REVIEW. 65 DONE, 4 REVIEW, 21 REWORK, 520 TODO. Zaakceptowane BASE 0/49, pełne QA 0/49.


## 2026-11-24T15:12:00Z — wallpapers-20261124T1502Z-regional-review

P0: Tatry, Bieszczady, Roztocze independent BASE review -> REWORK. 3 actual candidate sheets and 3 exact photos viewed; 8/10 layer streams available, 4 native Roztocze layers decoded, zero overlap/bottom gaps, 2190 magenta-heuristic pixels. Crop transfer rejected; no new PNG or DONE. 65 DONE / 1 REVIEW / 24 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49.

- [Report](audit/2026-11-24/p0-regional-independent-review.md). Prior sources preserved. Local binary transfer and full audit unavailable; no image publication or production promotion. Lease released, no force.


## 2026-11-24T16:14:00Z — wallpapers-20261124T1601Z-rain-repeat

P0: RAIN_FINE/RAIN_HEAVY repeat contract mismatch, full source streams decoded and SHA-256 matched; heavy vertical seam MAE 33.945 -> 1.834/2.231 in two native alpha-only trials, visual gap/soft doubled streaks remain. 5 exact native crops transferred, 10 localized actual BASE compositions, 25/25 local check_file checks. 2 crop-only diagnostic PNGs, candidate exporter, no production promotion. 63 DONE / 1 REVIEW / 26 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0.

- [Raport](audit/2026-11-24/p0-shared-rain-repeat.md)
- Failure: `RAIN_REPEAT_CONTRACT_AND_STREAK_CONTINUITY`; Obtain complete native source locally; full visual repeat QA in both axes and better edge-continuous streak source preserving direction/density; do not repeat donor shifts 360/496 unchanged.
- Source commit 2b61a0ad8babf70d71414ebb66ef9943fbdfeae7. Lease released in final publication; full native PNG export and full audit not executed.

- Post-publication readback of ea73792c1479fbd0630774d737d7d2ec18c6a63e: both fixture PNGs (3571/2169 B), report (5292 B), exporter (2748 B) full-byte SHA-256 matches local Python hashlib. No production promotion.


## 2026-11-24T17:12:00Z — wallpapers-20261124T1701Z-leaf-atlas-scene-check

P0 leaf atlas: 32/32 native cells nonempty and clear gutters; 22 contain disconnected alpha components (481 pixels); cell 7 original/one largest-component fixture and 4 actual BASE compositions, 13 local file checks PASS, zero opaque-foreground leakage. Broken protruding lines and stylized leaf remain; LEAF_PARTICLES DONE -> REWORK. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0.

- [Raport](audit/2026-11-24/p0-leaf-atlas-topology.md). [Candidate](../../assets/wallpapers/candidates/shared-leaf-topology-v1/leaf-cell7-largest-component-fixture.png). Native original full source SHA-256 in connector, transferred cell RGBA SHA-256 matches Python. Original preserved; no runtime promotion, no full repo audit. Lease released; no force. Post-publish verification pending.

- Post-publication readback aaa2900927b46e0049d68d2ff164f8f51fb68464: final PNG full-byte SHA-256 matches Python hashlib (2178 B); BACKLOG 610 records, no active lease. No production promotion.

## 2026-11-24T18:06:00Z — wallpapers-20261124T1801Z-solar-halo

P0 lunar alpha: 905933 core pixels alpha 248–254 -> 255, 71 detached pixels removed, zero RGB change; 4 actual BASE fixture composites, 21789 foreground test pixels, zero leakage, 15 local check_file PASS. One binary candidate mask and tested exporter published; full readback of PNG via Python hashlib. Visual difference <=4/255, no production promotion. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0.

- [Report](audit/2026-11-24/p0-lunar-alpha-core.md), [candidate](../../assets/wallpapers/candidates/shared-moon-alpha-v1/moon-detached-alpha-mask-fixture.png), [exporter](../../scripts/wallpapers/export_moon_alpha_fixture.py). Assets commit 8ccc1dd1a66fee7ef85509b97ccba89d78513d87; 506-byte PNG read back in full, Python hashlib SHA-256 e39b4159dc23cf02ebd243ce0dbfb39e845ccc1becd7d01d4afa6337939b4da6; exact text readback for report and exporter. Solar full-byte access unavailable, switched to recovered moon source. Existing moon DONE and shared PREVIEW REVIEW / QA TODO unchanged. Failure key SHARED_NATIVE_FULL_BYTES_UNAVAILABLE; do not repeat without new input. No runtime promotion, no complete audit or app test. Lease released, no force.


## 2026-11-24T20:17:12Z — wallpapers-20261124T2001Z-native-source-recovery

- Recovered expired 19:01Z lease, confirmed previous run completed; new lease committed before work at 52179f8f0beebae58257ed78d44476ee51bcef93.
- P0, shared:PREVIEW / shared:QA input recovery. 8/31 exact originals, 6,001,198 bytes; 8 archives, 222 entries, 51 size-filtered SHA-256 calculations with Python hashlib. 8/8 local PNG checks and 5 regression assertions PASS. New script, no new PNG/composite/generation/DONE. Local snapshot only, no runtime package, no full remote PNG readback.
- [Report](audit/2026-11-24/p0-native-source-recovery.md), [utility](../../scripts/wallpapers/recover_native_inputs.py). Script published 6fa6e284c223b98337c2b3ccc7c9d8a08d0186da; report f543f219f176ac7f758a2b3173746ad3a534a85e; complete text readback matched.
- SHARED_NATIVE_FULL_BYTES_UNAVAILABLE: Do not rescan the same eight archives or retry unchanged binary transfer. Resume on new original archives, working binary checkout/transfer or changed source manifest, and repaired shared prerequisites. Keep actual artistic BASE corrections prioritized; no new crowns on rejected roots. Missing locally 18 shared originals and 5 Hiellego inputs; Hiellego artistic planting discrepancy still REWORK. No ROOT/CROWN generation.
- 610 records: DONE 62, REVIEW 1, REWORK 27, TODO 520; accepted BASE 0/49 and full scene QA 0/49; shared PREVIEW REVIEW, QA TODO. IN_PROGRESS; scheduler remains enabled. Release lease in final BACKLOG update.


## 2026-11-24T21:05:23Z — wallpapers-20261124T2101Z-shared-contract-index

- P0 shared:PREVIEW / shared:QA: new input preflight; 2026-11-24 21:05Z — P0 shared preflight: 20/20 metadata SHA-256 declarations match BACKLOG, 18/20 lengths declared, 64 atlas cell rectangles valid; 13/20 shared sources DONE, 7 REWORK. New read-only preflight checked 2 exact local PNG+JSON pairs, 8 regression assertions PASS; strict native export gate correctly fails. No new PNG, generation or DONE; REF 49/49, BASE 0/49, full scene QA 0/49; 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO.
- [Report](audit/2026-11-24/p0-shared-contract-preflight.md), [script](../../scripts/wallpapers/preflight_shared_inputs.py). Script 6075 B, report 4274 B, exact complete text readbacks; local Python hashlib hashes recorded in CANDIDATES. No new PNG or full audit, no app test.
- SHARED_NATIVE_FULL_BYTES_UNAVAILABLE and SHARED_STRICT_EXPORT_REQUIRES_20_DONE; do not repeat unchanged transfer; resume on working binary access and repair seven source defects. No root/crown generation. Lease released, scheduler stays enabled; no force.


## 2026-11-25T00:03:00Z — wallpapers-20261125T0000Z-cumulus-sprite-check

- Recovered expired previous reference lease; no new photographic evidence. Acquired lease at 569632f9bbc4851a0818c0d52883b34363bd7110 before QA. P0 shared:PREVIEW partial fixture, shared:QA TODO.
- 7 exact local PNG inputs, 12 native cloud states and 4 baselines, 24/24 file checks, zero leakage in 395014 opaque foreground/cloud test occurrences. All four completely offscreen cases equal baseline. Incorrect modulo wrapping would create up to 490204 phantom alpha>8 pixels. Visual check: correct clipping and foreground order; dark contrast cloud too bright for final night style. 33745 B lossless IDAT savings. No renderer/animation test.
- [Report](audit/2026-11-25/p0-cumulus-sprite-clipping.md), [candidate fixture](../../assets/wallpapers/candidates/shared-cumulus-clipping-v1/wrong-wrap-visible-crops-fixture.png). Artifact commit a740823d3d937852a2bfff33a106bc71d390cd43; 895-byte full remote PNG readback independently decoded and matched local bytes with Python hashlib SHA-256 c96bf3ffca4fb8266f085ab47f85cd091e2617f3436adb8d57425754c97922ac. Full composites remain local QA archive, not runtime.
- 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; no new DONE, production PNG or generation. SHARED_NATIVE_FULL_BYTES_UNAVAILABLE remains; do not repeat clipping or transport without changed input; correct Hiellego planting/master and repair seven shared defects. Lease released; automation remains active.


## 2026-11-25T01:05:00Z — wallpapers-20261125T0100Z-church-master

- P0, zyrardow-kosciol:BASE, REF DONE. Lease persisted at cc390dbbd766951b691c904441ab486beb478dbf before ImageGen. Revisited exact 2024-09-29 reference; recorded plant beds, trees/shrubs, fountain, architecture, lamps. Hiellego and shared blockers unchanged.
- P0 church BASE: two ImageGen originals assessed, both rejected for production. v1 closer proportions/forecourt but spires touch top and 456347/456431 near-opaque interior pixels change on dark vs white; v2 embeds sky/clouds/seasonal foliage, alpha 1..253. 6 new native composites + 3 baselines, 4 exact source SHA-256 matches, 19/19 local file checks, 87764 B lossless savings; one exact 270x3 diagnostic PNG published and fully verified; full native masters local only. 0 new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49.
- [Report](audit/2026-11-25/p0-church-corrective-master.md), [diagnostic](../../assets/wallpapers/candidates/zyrardow-kosciol-master-review-v1/top-row-alpha-crop-fixture.png). Artifact commit 859070b84fe16524d5c065cde098cfcbb6398e85, complete 256-byte PNG remote readback exactly matches Python hashlib SHA-256 28299a34b2b0d95be014aec88ca56326fc1205f837630eca271a840fa8f9a1b5; report full text readback equal. Master originals/optimized copies and all nine composites remain local QA archive, not runtime. No full repo audit, full master remote write, app test or animation claim.
- KOSCIOL_FACADE_PROPORTIONS_AND_FORECOURT + KOSCIOL_MASTER_SKY_ALPHA_AND_TOP_MARGIN: Obtain a reference-consistent new master with transparent alpha-zero sky, opaque solid masonry, safe spire margin, and separately assigned documented forecourt/planting/water geometry. Change artistic method or use new verified input; do not repeat the same generation prompt. Verify native full binary transfer before production, then composite and review. No DEPTH/TRUNKS on rejected master. New DONE 0; no crowns, P2 or scope expansion; scheduler remains active. Lease released in final update.


## 2026-11-25T02:05:00Z — wallpapers-20261125T0200Z-church-opacity-repair

- P0 church BASE: deterministic solid-interior alpha correction on exact previous native master v1. 456431 alpha values repaired; 456347 background-dependent core pixels -> 0; RGB/zero-alpha footprint unchanged; 9 actual comparison composites, 19 local check_file PASS, 858 B lossless IDAT savings. Full native 1672x941 indexed white binary mask published and read back via Python hashlib, 4543 B. Corrected full master and QA remain local; 40 top-row nonzero pixels and unverified foreground geometry remain; REWORK. 0 new generations/DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared PREVIEW REVIEW, QA TODO.
- [Report](audit/2026-11-25/p0-church-opacity-repair.md), [native candidate mask](../../assets/wallpapers/candidates/zyrardow-kosciol-opacity-v1/solid-interior-correction-mask-indexed-fixture.png), [replay tool](../../scripts/wallpapers/apply_church_opacity_fixture.py). Asset commit 1bf2bbc51c4d5e489b662e1271563dcff17ce37c; 4543-byte PNG full readback equals local bytes, Python hashlib SHA-256 6e0d20a988dfcc8dbbb0aaf270703cd08b96d3de0c88a37cc5ec49b58cd4c97f. Corrected full master local only; 3 corrected composites and 6 comparisons, no full audit or app test.
- KOSCIOL_MASTER_TOP_MARGIN_AND_FORECOURT_GEOMETRY: Do not repeat interior alpha repair on this master; the known top margin is still unacceptable. Resume church BASE only with a new reference-consistent master with safe margin and documented fixed forecourt/planting/water separation, plus viable complete binary transfer. Switch to another independent P0 task rather than repeat unchanged Hiellego/shared or church blockers. No new generation, no P2, no crowns; lease released. Automation remains enabled.


## 2026-11-25T03:01:00Z — wallpapers-20261125T0300Z-artistic-fog

- P0 artistic fog: 1 new ImageGen source, 2 native alpha layers x 2 trials, 24 effect composites + 8 baselines on actual church/PKiN BASE fixtures, 54/54 local check_file PASS; 2,348,476 opaque foreground test occurrences, zero leakage. V2 horizontal edge MAE 4.544/0.308 -> 0/0; 186244 B lossless savings across both trials. One exact 48x48 native crop remote readback SHA-256 verified; complete layers/master local only. Visual improvement; far weak by day, near still overlaps portals; no accepted DEPTH/BASE. 0 new DONE, 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49. shared PREVIEW REVIEW, shared QA TODO.
- [Report](audit/2026-11-25/p0-artistic-fog.md); [fixture](../../assets/wallpapers/candidates/shared-artistic-fog-v2/near-seam-crop-fixture.png), artifact commit 32159e952879368e870e55f77c8d1e478cd91563; 1265 B complete readback, Python hashlib SHA-256 1a049aee7648daa02cfb3a6a1f98396948b64fa909325b9a1da3855a6c2ac38a. Full variants and master in local QA ZIP only. No full audit or app test.
- ARTISTIC_FOG_NEEDS_APPROVED_LOCAL_DEPTH_AND_FULL_BINARY: New artistic source now exists; do not repeat procedural fog or this identical export. Recover full native master/candidates from DriveDeck-P0-artistic-fog-QA.zip or working binary transfer, verify full remote SHA-256, and test on accepted BASE with documented local occluders and scene-relative placement/night tint. Far layer weak by day, near still crosses church portals; no production approval. Lease released; automation remains enabled.


## 2026-11-25T04:06:30Z — wallpapers-20261125T0401Z-rain-art-source

- P0 artistic rain: 1 new ImageGen master, 66 extracted native streaks, 2 periodic RGBA textures (fine v1/v2, heavy unchanged), independent 3x3 repeat comparisons exact in both axes; 40 output compositions (32 effect, 8 baseline, duplicates across trials), 62/62 local check_file passes, 1203332 opaque foreground/back-rain test occurrences, zero leaks; 69215 B lossless IDAT savings. Fine v2 mean alpha 0.222→0.482, heavy 1.624. Fine still subtle by day, heavy somewhat long; approved depth and full binary transfer missing. One exact 9x28 native diagnostic PNG remote SHA-256 verified; full master/tiles local only. 0 new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared PREVIEW REVIEW, QA TODO.
- [Report](audit/2026-11-25/p0-artistic-rain.md), [candidate](../../assets/wallpapers/candidates/shared-artistic-rain-v2/source-streak-native-fixture.png), [replay exporter](../../scripts/wallpapers/export_artistic_rain_fixture.py). Artifact commit ae5fd218a877b697880b33ce1acfedfaf7179f09; 266-byte complete remote readback matched Python hashlib SHA-256 1d23f2c9f857e075ed3d9284dc2f4098c53bf8a4f035783cbe183320ad07056d. Full master, both candidate textures and QA locally in archive only; no full audit or app test.
- ARTISTIC_RAIN_NEEDS_FULL_BINARY_AND_APPROVED_DEPTH: New ImageGen source and exact periodic sprite composition exist. Do not repeat donor-strip correction or identical export. Recover full native source and both final textures from DriveDeck-P0-artistic-rain-QA.zip or working binary transfer, verify full remote SHA-256; assess fine daytime visibility, heavy streak length, peak opacity and actual local occluders on approved BASE/DEPTH at screen scale. No root/crown generation or P2. Lease released; automation remains enabled.


## 2026-11-25T06:09:00Z — wallpapers-20261125T0604Z-recover-combined-weather

- P0 recovered interrupted combined weather run: 12/12 source hashes, 43/43 archived PNG checks, 32 previously created actual BASE fixture composites (4 baseline, 12 single effect, 16 combined); 811 B diagnostic published and independently read back using Python hashlib. No new generation/composite/DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO, REF 49/49, accepted BASE 0/49, full QA 0/49. shared PREVIEW REVIEW, QA TODO. Lease released.
- Recovered expired run wallpapers-20261125T0503Z-combined-weather-native; checked actual archive and crop pixels. [Report](audit/2026-11-25/p0-combined-weather-recovery.md), [candidate](../../assets/wallpapers/candidates/shared-combined-weather-v1/weather-order-native-crop-fixture.png); artifact commit fcbb515fe32cbe6437fd41673f67cd9aef6b43cc. Full 811-byte PNG exact remote readback, SHA-256 404de09c276f5c33ac2315e33f43419b9e2746fe07a190d9f0de46086df13daa. Full archive stays local, no renderer or full repo audit.
- COMBINED_WEATHER_NEEDS_APPROVED_DEPTH_AND_FULL_BINARY: Do not repeat combined blend-order QA or identical transfer attempts. Resume on accepted BASE and documented local DEPTH/occluders, improved daytime fine-rain visibility, and full native binary transfer. Independently continue another ready P0 task. No schedule change.


## 2026-11-25T07:04:00Z — wallpapers-20261125T0657Z-precipitation-art-atlas

- P0 snow/hail: one ImageGen master, 40 distinct sprites (20+20), six local atlases (native 800x640, display 120x96, distant 50x40 for each effect), 120/120 occupied cells across scales, zero gutter pixels, 8 actual effect composites + 4 baselines, 18/18 local check_file PASS, 12832 opaque material-order test occurrences and zero leakage; 5731 B lossless IDAT savings. Two complete distant atlas fixtures with source rectangles persisted and independently read back by hashlib (3719 B total). Native source/full atlases local only; native shapes distinct, at small display scale subtle/similar. Both REWORK, 0 new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO, REF 49/49, BASE 0/49, full QA 0/49; shared 13/22 DONE, PREVIEW REVIEW, QA TODO. Lease released.
- [Report](audit/2026-11-25/p0-artistic-precipitation-atlas.md), [source rectangles and complete distant atlas metadata](../../assets/wallpapers/candidates/shared-precipitation-art-v1/atlas-fixture.json). Artifact commit f14816a2ffc8a89b935926565ad0bfe718b40266; two complete 50×40 RGBA candidate PNGs remotely read back byte-for-byte and hashed with Python hashlib. Source/full native atlases and full scene composites in local QA archive only, not runtime. No full audit or app test.
- ARTISTIC_PRECIPITATION_NATIVE_TRANSFER_AND_SCALE_DEPTH: Do not repeat identical generation or the old overlay-to-atlas extraction. Native art is now available; resume with full 800x640 native binary transfer and source, actual approved BASE/DEPTH, improved distinction at target display scale/lighting and documented motion parameters. Both full 50x40 distant candidate atlases are already durable; they are not production replacements. Continue other independent P0 work. Schedule remains enabled.


## 2026-11-25T08:06:00Z — wallpapers-20261125T0803Z-native-transport-gate

- P0 native transport gate: 11/11 exact complete PNGs recovered from three known QA archives, 2,974,903 B; 3 RGB masters (intentional no alpha), 4 native RGBA weather layers, 2 native 800x640 atlases, 2 display atlases. 8/8 RGBA check_file PASS; all 11 decode/hash match; 11/11 exact local Git push/fresh clone readback, 4 negative tests PASS. New staging utility and manifest on main; actual full PNGs remain local due to direct Git DNS failure and no connector path upload. No new composites, generations, or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. PREVIEW REVIEW, QA TODO.
- [Raport](audit/2026-11-25/p0-native-transport-gate.md), [manifest](audit/2026-11-25/native-transport-manifest.json), [staging script](../../scripts/wallpapers/stage_native_candidates.py). Documentation commit b31b6868d84d43e693cb988fdf29450401474c3b. Exact 2,621,609 B local ZIP, SHA-256 476f5c80148b47ab5326fbed70ac96950ff47a500c2b05698eb4892f9527b2ea. No remote native PNG verification. No app integration.
- NATIVE_BINARY_TRANSPORT_NO_AUTHORIZED_PATH: Full verified 11-file candidate transport payload is now available. Do not rebuild this bundle or repeat local Git readback or connector crop attempts without changed inputs. Resume binary publication only with working authorized native Git transport; verify complete remote bytes and SHA-256 from fetched revision. Existing visual/DEPTH conditions remain. Keep existing task-specific failure keys. No schedule change.

## 2026-11-25T09:06:00Z — wallpapers-20261125T0903Z-fixture-render-contract

- P0 offline fixture contract replay: 6/6 exact native archived source PNGs match current BACKLOG, 2/2 actual manifest executions equal direct source-over decoded RGBA, 8 local outputs (2 transparent, 6 solid-background diagnostics, including 2 previously matching light baselines), 14/14 check_file PASS, 12/12 rejection tests PASS, 500173 B lossless IDAT savings. Three published script/manifest files fully fetched as base64 and independently decoded with hashlib, exact 7165 B. Report UTF-8 text readback equal. No shared sky, approved DEPTH, app/animation test or new remote PNG; no new art or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared 13/22 DONE, PREVIEW REVIEW, QA TODO.
- [Report](audit/2026-11-25/p0-fixture-render-contract-replay.md); [replay adapter](../../scripts/wallpapers/replay_candidate_fixture.py). Artifact commit b73493fada1782633ac0f85747e5c16330b4a259. Three complete text artifacts independently decoded and hashed with Python hashlib; full new QA PNGs are local only. Archive SHA-256 7df70699a1569a3738b47a1983f88f2093bff200e614dc2bfb649986e1204ccc.
- HIELLEGO_ACTUAL_FOUR_LAYER_REPLAY_INPUTS_UNAVAILABLE: Do not repeat these two manifest replays without a changed compositor or input. Hiellego four-layer replay requires exact native BASE/sky bytes; semantic BASE acceptance requires new verified planting/equipment evidence or corrected master, and native transport remains separately blocked. Continue other independent P0 work. Existing task-specific failure keys preserved. Lease released; schedule unchanged.


## 2026-11-25T10:00:00Z — wallpapers-20261125T0957Z-hiellego-reference-inventory

- P0 Hiellego: 3 new reference photographs inspected, 1 existing actual BASE/TRUNKS QA sheet reopened. Reverse-view small containers are not evidence of the continuous left planter row; right-side tree wells and local wall lamps remain required. No new master, PNG, composite or DONE; BASE/DEPTH/TRUNKS REWORK. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. New corrective brief grounded in additional evidence; do not repeat reference-only review. Lease released.
- [Report](audit/2026-11-25/p0-hiellego-independent-inventory.json). New supplementary visual evidence now supports corrective art brief; next work requires corrected native master with source, full authorized binary persistence and actual composition. Do not repeat reference-only comparison or generate roots/crowns on v7. No schedule change.


## 2026-11-25T11:07:00Z — wallpapers-20261125T1103Z-runtime-eligibility

- P0 runtime export preflight: 610 records/2496 expected paths; no DONE dependency violation. 26 metadata-eligible files (13 PNG + 13 JSON, 20,566,014 B) from 13 shared DONE stages; 25 known non-DONE required canonical paths excluded (15 PNG + 10 JSON); zero complete production paths pending scope QA. 12 local Python tests PASS, including 11/11 existing candidate PNG bytes/hash and all 11 denied. New script exact UTF-8 readback; no full remote PNG readback, new PNG, composition, APK or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE; PREVIEW REVIEW, QA TODO. Lease released.
- [Report](audit/2026-11-25/p0-runtime-eligibility.json), [preflight script](../../scripts/wallpapers/runtime_preflight.py). Script commit 76e1fb775d356d146ccbbf822de1cb4bddfa5be5. NATIVE_BINARY_TRANSPORT_NO_AUTHORIZED_PATH persists; no repeat of this preflight without changed inputs. No schedule change.


## 2026-11-25T12:00:00Z — wallpapers-20261125T1157Z-viewport-fixture

- P0 native fixture viewport QA: 6/6 archived source SHA-256 matches against fixture manifests, 10 cases (5 ratios x 2 scenes), 20 static diagnostic PNGs, center cover loses protected rectangle area in 8/10 cases; protected cover possible 3/10, contain fallback 7/10, adaptive ROI loss 0/10. Both contact sheets visually inspected: center crop cuts church crosses/towers and PKiN spire; contain margins conspicuous. 26/26 archived check_file checks PASS, 5249 B lossless IDAT savings. No new art, remote native PNG, full audit, app test or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO.
- [Report](audit/2026-11-25/p0-native-viewport-fixture.md). Report commit 211e84c795a77603527ee7060507fd685cddd687; text readback exact. Local full QA archive SHA-256 d5b41452bfba5cbda08b4577f9b1d043965d3979bbd60738351fe90e174f970d. Do not repeat viewport fixture QA without changed master, viewport measurement or transform contract. Resume actual Hiellego repair with verified source/master and authorized full binary transport. Existing rejected BASE/DEPTH remains rejected; use protected framing evidence only as diagnostic. No schedule change.


## 2026-11-25T12:08:00Z — wallpapers-20261125T1204Z-leaf-art

- P0 artistic leaf atlas: 1 ImageGen master, 24 actual leaves, v1 pale fringe -> v2 24/24 strong-alpha single components (7/24 before), 72/72 occupied atlas cells in 3 scales with zero gutter pixels; 12 v2 native composites on 2 real rejected BASE fixtures, 6/6 input SHA-256, 21/21 archived check_file PASS per trial, 8914 opaque material-order test occurrences and zero leaks; 823179 B lossless IDAT savings v2. Full 72x48 1715 B far atlas persisted, post-publication Python hashlib exact byte readback. Native source/full atlases remain local, no semantic DEPTH, runtime, app or animation QA. LEAF_PARTICLES REWORK, new DONE 0; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE; PREVIEW REVIEW, QA TODO. Lease released.
- [Report](audit/2026-11-25/p0-artistic-leaf-atlas.md), [candidate metadata](../../assets/wallpapers/candidates/shared-leaf-art-v1/atlas-fixture.json). Artifact commit 9f0db200599c898a539f5ed8bb1c67769b831063; SHA-256 d5aaa6323a1cc7e4997cdb64f6ca2bb7fabb74b8b7766733fda8ebfa52715418. Local archive DriveDeck-P0-leaf-art-QA.zip, SHA-256 93572bfa5194813b124279342b929f4033a64e4a83d13670786a03a1ba450c6f.
- LEAF_ART_NATIVE_TRANSFER_AND_APPROVED_DEPTH: Do not repeat identical leaf generation or alpha repair. Resume with native transfer, approved BASE/DEPTH, scene-specific scale, leaf-source and motion evidence. Original production candidate remains REWORK; no runtime inclusion. NATIVE_BINARY_TRANSPORT_NO_AUTHORIZED_PATH remains. No schedule change.


## 2026-11-25T13:01:21Z — wallpapers-20261125T1258Z-water-contract

- P0 water contract: three candidate BASE manifests, six preflight findings; 8 Python regression tests PASS, 65,536 synthetic alpha pairs, 6/6 actual archived BASE PNGs SHA-256 match and archived check_file PASS. Church water unverified in selected frame; PKiN basin absent in candidate; Mazury visible-water mask cannot prove complete footprint. No native water pixel test, new PNG, composite, generation or DONE; no production approval. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. Native binary transport remains blocked; resume with new correct master and local occlusion evidence.
- [Report](audit/2026-11-25/p0-water-footprint-contract.json), [checker](../../scripts/wallpapers/check_water_contract.py), [tests](../../scripts/wallpapers/test_water_contract.py). Artifact commit 6a1923432d15b16fd5fc7a9144bfe06f2c6d43d4; 3/3 exact UTF-8 readback. Full current audit and remote native binary readback not executed. Prior visual inspection cited, not repeated. No stage or output expansion, no N_A, no new art, no renderer or animation claim. Preserve previous failure keys; do not repeat preflight without new geometry, complete water footprint and water-local occluders. Lease released. No schedule change.

## 2026-11-25T14:00:14Z — wallpapers-20261125T1356Z-atlas-transform-fixture

- P0 static atlas transform QA: 11/11 archived source SHA-256 matches; 64 art sprites, 1344 scale/angle cases, tight crop loses nonzero alpha in 864 (291 >1% mass); worst leaf 9.15%, snow 6.36%, hail 2.83%; padded border clear 1344/1344. 14 native diagnostic composites (12 effect, 2 baseline) on two rejected BASE fixtures; 136357 opaque-back test occurrences, zero leaks, 25 local check_file passes, 8458 B lossless IDAT savings. New art/DONE 0; native QA archive local only, no approved DEPTH, app or animation. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO.
- [Report](audit/2026-11-25/p0-atlas-transform-fixture.json). Local QA archive SHA-256 11b13bda13583ed8e172472d1c5bab32ed74327553dddee539709f49030b436a; replay and exact input bytes included. Static diagnostic only. Do not repeat this static transform QA without changed source, sampling or renderer. Use isolated sprites and padded pivot/bounds. Native transport and approved BASE/DEPTH still required; preserve existing task-specific failure keys. Lease released; schedule unchanged.


## 2026-11-25T15:07:01Z — wallpapers-20261125T1505Z-resampling-contract

- P0 rain resampling: 32 cases on two real rejected BASE fixtures; 68 local diagnostic PNGs (4 native, 64 scaled); 8/8 archived input PNG hash/check matches plus master hash; 76/76 local check_file PASS; 67,013 B lossless IDAT savings. Separate layer filtering versus native-first BOX: 27/32 cases with incremental rain difference >=3, 1,473 affected pixel occurrences, max 15/255, 151 newly visible occurrences in behind-BASE fixture. Fine daytime visibility at 418x235: 725/196,460 pixel occurrences >=3 (two scenes). Native transfer remains unavailable; no approved depth, runtime, animation or new DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO.
- [Report](audit/2026-11-25/p0-rain-resampling-contract.md). Archive SHA-256 d14f1fda9667a32dbd9967ffb8f3ae903327c2327425d1fcf5b09ff998be01d4. Existing native transfer and visual failure keys unchanged. No repeated crop, generation or same-condition local Git test. No schedule change. Lease released.

## 2026-11-25T17:04:08.808Z — wallpapers-20261125-fine-visibility-repair

- 2026-11-25T17:04:08.808Z: P0 fine rain visibility repair: 8/8 archived PNG hashes plus master verified; two targeted alpha-only gains, 32 cases, 36 saved actual BASE fixture composites (4 native, 32 scaled), 46 local archived check_file PASS, 24,567 B lossless IDAT savings; 10,846,976 opaque material-order test occurrences, zero leaks. Day behind 418x235 ge3 pixels 725 -> 1263 (gain150) / 1937 (gain200), heavy 3732; gain200 ge8 240 exceeds heavy 159 and clips 1 alpha pixel. Gain150 preferred for further test, not production; native transfer and approved DEPTH absent. New generations/DONE 0; retain REWORK, no repeated gains. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE. docs/wallpapers/audit/2026-11-25/p0-fine-rain-visibility-repair.json
- [Report](audit/2026-11-25/p0-fine-rain-visibility-repair.json). Local archive SHA-256 b605a83e502d683a24cc8d955c5a484f394e1821f8c34a84d55046a3d45fe2ad. Native binary publication still unavailable; no new generation, production asset, renderer test, animation or DONE. Lease released; automation unchanged.


## 2026-11-25T18:03:04.228Z — wallpapers-20261125-color-space-fixture

- P0 color-space fixture QA: 10/10 archived source SHA-256 matches (9 layer PNG + fog master), 12 native cases x 2 blend modes, 32 composites (24 effect, 8 baseline), 41/41 local check_file PASS; 8,117 B lossless IDAT savings. Incremental effect (matching baseline subtracted) differs >=3 channel levels in 4,057,843 pixel occurrences, >=8 in 2,940,404, max 66/255; 4,898,032 opaque foreground test occurrences, zero far-fog leaks. Linear-light brighter on dark diagnostic skies, near fog still crosses portal. Not semantic DEPTH, production, APK or animation. New art/DONE 0; native binaries local only. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. No repeat without changed inputs.
- [Report](audit/2026-11-25/p0-color-space-fixture.json). Local replay, per-file hashes and full-resolution actual fixture compositions included in archive SHA-256 501ec714c3051e8543e2762d0d6c9e56321828bc17379efb0ddbe8292d071645. Lease released; schedule unchanged. Preserve existing visual failure keys.


## 2026-11-25T19:04:00Z — wallpapers-20261125T1900Z-alpha-contract

- P0 alpha representation QA: 8/8 archived native PNG SHA-256 matches, 8 cases, 28 local native composites (24 effect + 4 baseline), 36/36 local check_file PASS, 28,745 B lossless IDAT savings. Correct premultiplication differs by <=1 channel level; incorrect second alpha multiplication differs >=3 in 1,176,771 pixel occurrences, >=8 in 882,951, max 60/255; 311,812 previously visible occurrences fall below threshold 3, zero differences in 1,402,420 opaque foreground fog test occurrences. Visual: dark day streaks, weak night fog/rain under double multiplication. No semantic DEPTH, approved scene, APK, animation or native remote transfer. New art/DONE 0; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE. No repeat without changed input or renderer.
- [Report](audit/2026-11-25/p0-alpha-representation-fixture.json). Local full native archive SHA-256 dadd45d3b918e23a81075f63a46b8b8e478a56e11fe64c1a917bdcbc86a00d3a; lease released; previous failure keys preserved; schedule unchanged.


## 2026-11-25T20:01:00Z — wallpapers-20261125T2000Z-candidate-export-bundle

- P0 native candidate handoff: 13 existing full 1672x941 PNGs (2 masters, 5 layers, 6 real prior fixture composites), 13/13 SHA-256 matches, 11/11 local audit core passes + 2 intentional RGB master checks; 11,927,936 B ZIP; local Git importer staged/read back 14 exact files, idempotence and active lease rejection passed. Full binaries not remotely published. No new art/composites/DONE; existing REWORK and semantic gates retained. REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. docs/wallpapers/audit/2026-11-25/p0-native-candidate-handoff.json
- [Report](audit/2026-11-25/p0-native-candidate-handoff.json). Local archive only; lease released, schedule unchanged.


## 2026-11-25T21:00:39.689Z — wallpapers-20261125-backlog-read-recovery

- P0 maintenance only: Contents fetch for BACKLOG returned empty content with a valid blob SHA at main and pinned HEAD; line-range fetch was also empty. Full Git blob read and JSON parse succeeded. UTF-8 bytes 1062913 -> 845772 by whitespace-only formatting, 610 task records preserved; parsed documents exactly equal. No active lease or IN_PROGRESS; no asset task started, no new art/composite/DONE, no candidate change. Documented blob fallback in RUNBOOK. Atomic fast-forward expected HEAD only; full native asset transport, approved BASE/DEPTH and shared preview gates unchanged. Counts 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; schedule unchanged.


## 2026-11-25T22:04:30.831Z — wallpapers-20261125-hiellego-status-reconciliation

- P0 metadata-only: reconciled four Hiellego current JSONs and task/candidate metadata to existing production rejection. Native master, masks, geometry, anchors and source hashes unchanged; no new reference review, PNG, composite, generation, device test or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO. REF 49/49; BASE 0/49; QA 0/49; shared 13/22 DONE.
- [Report](audit/2026-11-25/p0-hiellego-status-reconciliation.json). Existing semantic failure key preserved; native transfer and corrected art remain required. Lease released; schedule unchanged.


## 2026-11-25T23:09:00Z — wallpapers-20261125T2305Z-mazury-native-water-evidence

- P0 Mazury native water evidence: 5 complete source PNGs SHA-256 checked in JS, 1,573,352 native pixels; water footprint 662,225, visible mask 536,936, 125,289 opaque reed-over-water pixels, zero visible-alpha formula mismatches. Actual reeds on/off confirms baked ghosts and foreground residue; 1 full-native binary diagnostic footprint mask, 655 B, Python hashlib exact remote byte readback; no new durable full-color composite or art. REWORK, no new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. No repeat without corrected camera/master.
- [Report](audit/2026-11-25/p0-mazury-native-water-evidence.json), native candidate mask commit fec5d9808683734e43ddafeb90ff7cb28e9572c2. No full audit, no APK/animation, schedule unchanged; lease released.


## 2026-11-26T00:06:00Z — wallpapers-20261126T0003Z-fixture-contract-enforcement

- P0 M0 offline fixture contract enforcement: existing compositor silently accepted 20/20 invalid declarations across church/PKiN real BASE fixtures; fixed code rejects 20/20, correct native decoded RGBA exactly unchanged in both cases and equal to direct source-over; 6/6 source SHA-256 checks, 8/8 archived check_file passes, 3 synthetic sky opacity cases. 3 scripts exact remote readback, local PNGs not remote, no actual shared sky, device or animation QA. New art/DONE 0; original BASE REWORK and failure keys retained. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, scene QA 0/49, shared 13/22 DONE. docs/wallpapers/audit/2026-11-26/p0-fixture-contract-enforcement.md
- [Report](audit/2026-11-26/p0-fixture-contract-enforcement.md). Script commit c0261148911a61ea548d6585c7859eaf983d5a3d; lease released; schedule unchanged.


## 2026-11-26T01:02:00Z — regional disposition reconciliation

P0 metadata-only regional disposition: Tatry artificial light inventory corrected (absent in selected reference; no waiver); Tatry, Bieszczady and Roztocze candidate manifests REVIEW -> REWORK, explicit no runtime, three scene-specific failure keys and resume conditions. Four metadata files hashed locally with Python hashlib and exact Git blob readback; existing master/layer bytes and evidence unchanged. No new visual review, PNG, composition, generation, full audit or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE. [Report](audit/2026-11-26/p0-regional-disposition-reconciliation.json). Lease released; schedule unchanged.


## 2026-11-26T01:59:00Z — wallpapers-20261126T0155Z-png-contract-gate

P0 native PNG encoding gate: 6/6 exact archived native source SHA-256 matches and explicit RGBA8/sRGB; previous Pillow compositor accepted 6/6 incompatible encoded inputs (RGBA16, conflicting gamma/chromaticity), new rejects 6/6 and labels 2 untagged inputs unverified. Two native fixture composites with explicit sRGB and exactly unchanged RGBA, 8/8 archived check_file passes, lossless IDAT unchanged; 3 unit methods PASS and 20/20 earlier guard cases still rejected. 3 scripts exact UTF-8 remote readback. No full native PNG publication, art, approved BASE, device or animation, new DONE 0. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE. Preserve failure keys; no repeat without changed inputs. Lease released; schedule unchanged. [Report](audit/2026-11-26/p0-native-png-encoding-gate.json).


## 2026-11-26T03:10:00Z — wallpapers-20261126T0257Z-splash-contact-fixture

P0 splash contact fixture: 32 atlas cells scanned (no cell-edge support); one exact existing procedural cell exported (160x180, 475 nonzero alpha), 6/6 archived BASE source hashes, 6 actual native composites + 4 overlays, 17 local check_file passes, 225 B IDAT savings. On two rejected BASE fixtures, naive cell-centre misaligns ripple by (4,34) px and clips 319/475 alpha-support pixels at one bottom point; manually chosen impact pivot and contact gate keep 4 valid positions without loss, reject 4 invalid facade/sky positions. Candidate cell remote readback exact via Python hashlib after one corrected transfer; no full native preview, wet mask, approved DEPTH, APK, animation, new art or DONE. REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE; PREVIEW REVIEW, QA TODO. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO. No repeat without changed inputs. [Report](audit/2026-11-26/p0-splash-contact-fixture.json). Lease released; schedule unchanged.


## 2026-11-26T04:06:00Z — wallpapers-20261126T0403Z-source-preflight

P0 source preflight only: recovered 2 full-size historical Library PNGs (1672x941, 6,461,710 B, Python hashlib SHA-256); neither is the corrected Hiellego master. Neutral image alpha 10..253, all 1,573,352 pixels partial, empty left planters and absent right-side trees; approved night style reference has baked light/moon/wet paving. Not the registered v7 source hash. Shared sky native read still unavailable: empty Contents payload and binary blob UTF-8 decode error; direct Git DNS unavailable. No new generation, composite, production PNG or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full QA 0/49, shared 13/22 DONE. No active lease, no production task started; no repeat without changed inputs; schedule unchanged. [Report](audit/2026-11-26/p0-source-recovery-preflight.json).

## 2026-11-26T23:59:00Z — wallpapers-20261126T2356Z-recovered-native-reacceptance

P0 recovery reacceptance: registered 8 previously imported native candidate PNGs (6,806,150 B), 8/8 local archive SHA-256 and Git blob identities match, 6/6 complete remote byte SHA-256 matches (JS digest against local Python hashlib); 2 large church master payloads unavailable in connector. 3/3 Release archive size/digest matches (159,261,969 B, not redownloaded). 6/6 RGBA audit core PASS, 2 RGB source masters intentionally lack alpha; no explicit sRGB chunks. Reopened existing rain/fog/church actual contact sheets. Exact church opacity replay 1,284,201 B, prior SHA-256 match, 456,431 alpha corrections, 0 RGB changes, 40 nonzero top-row pixels remain. All five stages REWORK; source transfer blocker resolved for imported rain/fog only. No new art, scene composite, remote PNG, production DONE, APK or animation. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE. [Report](audit/2026-11-27/p0-recovered-native-reacceptance.json). Lease released in this publication; no repeat without changed input.

## 2026-11-27T01:04:00Z — wallpapers-20261127T0102Z-recovered-weather-qa-runner

P0: added a read-only native-checkout QA exporter and workflow for the 8 recovered candidates, real registered Hiellego BASE and canonical day/night skies. Local compile and 10/10 synthetic assertions PASS; workflow run 45920293970 completed failure, 0 recorded steps, 0 artifacts, logs 404 BlobNotFound. Thus no actual PNG/composite/hash readback or DONE; shared PREVIEW stays REVIEW; no new generation, APK/animation or production approval. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. No unchanged runner retry; resume on working authorized checkout or runner evidence. Lease released; schedule unchanged. [Report](audit/2026-11-27/p0-recovered-weather-qa-runner.json).

## 2026-11-27T02:08:00Z — wallpapers-20261127T0205Z-native-termux-handoff

P0 native Termux handoff: published separate authorized checkout wrapper, 10/10 local synthetic/ mocked tests PASS, script full text readback exact and local hashlib SHA-256. Native execution still pending; no new PNG/composites/DONE, no full material audit or animation/APK. Wrapper uses existing exporter, candidate-only branch and exact remote byte/SHA-256 checks before opening PR; no main writes from phone. No unchanged Actions retry. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. [Report](audit/2026-11-27/p0-native-termux-handoff.json). Lease released; schedule unchanged.

## 2026-11-27T03:00:00Z — wallpapers-20261127T0256Z-fine-rain-contrast

P0 fine rain RGB contrast: 9/9 archived source/master SHA-256, 2 RGB-only native variants, alpha unchanged (57,835 nonzero pixels), 36 native fixture composites, 32 cases, 47 check_file passes, 10,846,976 opaque material-order occurrences, zero leaks, 2/2 exact replay. At 418x235 day behind, original/mid/dark/heavy >=3 differences 72/1649/2904/772; both tints violate fine/heavy ordering, night visibility drops. Actual contact sheet reviewed; neither approved. Native outputs and composites local; 32x32 diagnostic crop and replay script published, not runtime. No generation, accepted BASE, full audit, APK/animation or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. [Report](audit/2026-11-27/p0-fine-rain-contrast.json). Lease released; schedule unchanged.

## 2026-11-27T05:08:00Z — wallpapers-20261127T0501Z-native-handoff-integrity

P0 independent native handoff integrity: 36/36 real archived church/PKiN native composites (58,560,832 B) verified against recorded SHA-256, size, opaque RGBA and archived audit_assets core; 36/36 independent Pillow/NumPy native delta metrics match. New exporter receipt gate verifies 13 sources plus master, actual native canvas, labels, pixel metrics and exact panel pixels. 7/7 archive negative cases plus 7/7 synthetic-registry integration negative cases rejected, including hash-consistent miniature/nonopaque/wrong panel. Integration fixture reused actual archived PKiN composites under test labels, not a Hiellego render. No new production PNG/composites, no full native Hiellego execution, no art, APK/animation or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full QA 0/49, shared 13/22 DONE. Preserve existing failure keys; no repeat without changed inputs. Lease released; schedule unchanged. [Report](audit/2026-11-27/p0-native-handoff-integrity.json).

## 2026-11-27T06:12:23Z — wallpapers-20261127T0607Z-cumulus-fractional-sampling

P0 fractional cumulus filtering: 7/7 actual archived source SHA-256 matches; 8 cases across two rejected native BASE fixtures, 20 new local full native composites (4 baselines + 16 variants), 29 local audit core checks PASS. Weighted source-over oracle max 1; naive straight-RGB filtering differs by >=3 in 474 pixel occurrences (>=8: 64, max 12/255), 487,298 opaque support occurrences, zero leaks. Contact sheet and enlarged actual edge reviewed; differences small, no approval. One full native two-color indexed diagnostic mask (79 pixels, 485 B) published and full remote bytes verified in Python hashlib; replay script published. Full color composites retained locally, not runtime. No new art, full audit, APK/animation or DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE. Preserve prior failure keys; no repeat without changed inputs. Lease released; schedule unchanged. [Report](audit/2026-11-27/p0-cumulus-fractional-sampling.json).


## 2026-11-27T06:57:07Z — wallpapers-20261127T0700Z-release-archive-recovery

P0 release archive recovery: 2/2 newly uploaded QA ZIPs (104,386,085 B) exist in GitHub Releases; local Python SHA-256 and sizes match server digest, 2/2 CRC PASS, 68/68 archived PNG check_file PASS, 56/56 existing opaque native composites (1672x941). No new PNG, generation, production approval, full remote ZIP download, APK or animation. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. Existing failure keys preserved; lease released; schedule unchanged. [Report](audit/2026-11-27/p0-release-archive-recovery.json).

## 2026-11-27T15:02:14Z — wallpapers-20261127T1501Z-hiellego-corrective-master

P0 Hiellego corrective master: inspected the selected Onet reference preview; retained right-side planting/left railing inventory and noted near root contact not fully visible in cropped preview. One imagegen invocation did not start; zero generations/PNG/composites/new DONE. Native Git DNS and full master download unavailable. Existing REWORK and dependent root/crown/DEPTH gates retained, no P2, no changed production assets. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. Preserve HIELLEGO_BASE_EQUIPMENT_PLANTING_INVENTORY; record HIELLEGO_CORRECTIVE_IMAGEGEN_NOT_STARTED; resume only on changed generator/output access. Lease released; schedule unchanged. [Report](audit/2026-11-27/p0-hiellego-corrective-master-preflight.json).


## 2026-11-28 — parallel production replan

**Aktualizacja 28.11.2026 — plan równoległy:** 610 ID, zależności, kontrakty i statusy bez zmian. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, pełne QA 0/49, shared 13/22 DONE. 56 formalnie gotowych: 31 BASE TODO, 18 BASE REWORK, 7 shared REWORK. Usunięto globalną bramkę produkcji BASE; odrębne tory art/export/QA i M0. Nowy read-only selektor przeszedł 12 lokalnych syntetycznych asercji; brak nowej grafiki, kompozytu, odbioru lub dowodu działania APK. Git DNS nadal nie działa. Zmieniono instrukcję repo; aktualizacja usługi harmonogramu wymaga potwierdzenia. [Raport](audit/2026-11-28/parallel-production-replan.json).

Zmieniono politykę wyboru, specyfikację produktu i instrukcję natywnego środowiska. CANDIDATES pozostaje bez zmian, ponieważ nie ma nowego materiału. Nie nadano IN_PROGRESS zadaniu graficznemu; publikacja dotyczy dokumentacji i narzędzia planowania. Brak aktywnej dzierżawy na wejściu. Bez force; zachowanie rekordów sprawdzone programowo.

## 2026-11-28 — parallel policy service sync and implementation contract

Parallel production policy is on main; service update returned success with exact new prompt, same automation ID, enabled and hourly cadence unchanged. Independent get returned 404; worker execution not established. Product implementation/integration contracts and full 49-scene catalog added. All 610 tasks, dependencies, scene records and output contract unchanged; no new art, PNG, composites, DONE, full asset audit or APK. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22. Native Git DNS still unavailable. No active lease. [Report](audit/2026-11-28/parallel-policy-service-sync.json).


**Uzupełnienie weryfikacji 28.11.2026:** niezależny odczyt usługi potwierdził pełną treść TASK-PROMPT.md (SHA-256 z pełnych bajtów przez Python hashlib), aktywność i niezmienioną częstotliwość. Zachowano poprzedni dowód błędu odczytu get; nie oznacza on już braku potwierdzenia konfiguracji. Nie potwierdzono jeszcze wykonania pracy graficznej z nową instrukcją. Bez zmiany liczników i zależności.


**2026-11-28 — runtime APK i pilot Gamma (sesja aplikacji, poza harmonogramem):** (1) 18 scen z kandydatów REVIEW/REWORK spakowano do APK decyzją właściciela (`scripts/build_runtime_wallpapers.py`; spłaszczenie BASE, usunięcie klucza chroma, w tym w koronach Roztocza; WebP + SHA-256 w `overlay/app/src/main/assets/drivedeck/index.json`; tarcza i poświata Księżyca z `shared/`). (2) Pilot generacji brakującej sceny `torun-ratusz` narzędziem Gamma (nie ChatGPT ImageGen): 2 próby, 140 kredytów, wynik w `assets/wallpapers/candidates/gamma-pilot-torun-v1/` — rozpoznawalny ratusz i użyteczny klucz, ale twarde słońce mimo zakazu i odosobniona bryła bez pierzei; nie włączono do APK. Pozostałe 31 scen czeka na decyzję. **Liczniki 610 rekordów bez zmian**: 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; BASE 0/49, QA 0/49.

**2026-11-28 — Hiellego w runtime: nasadzenia w każdej donicy (decyzja właściciela po teście w aucie):** zamiast dwóch drzew o zbliżonej wielkości (przednie przy rogu donicy) skrypt `scripts/build_runtime_wallpapers.py` sadzi drzewo w środku otworu każdej z 9 zmierzonych donic na bazie v7, wysokość 0,8 × szerokość donicy, dwa wzory na przemian z odbiciem lustrzanym, rysowane od najdalszej; zima — same pnie. Dotyczy tylko pakietu APK (`zyrardow_*.webp`); rekordy TRUNKS/sezonów w BACKLOG bez zmian (62 DONE / 1 REVIEW / 27 REWORK / 520 TODO).


**2026-11-28 — Toruń: odbiór istniejącego zewnętrznego pilota (REWORK).** Obejrzano wybraną fotografię Commons i pełnowymiarowy podgląd attempt2 z istniejącego Gamma mastera. Wieża przeniesiona na lewą stronę, brak pierzei i kontekstu placu, twarde wmalowane światło; wcześniejszy attempt1 pozostaje odrzucony według raportu autora (odczyt base64 pusty). Nie wykonywano nowych generacji, kompozytów ani wydatków; brak pełnego natywnego readback/hashlib. Zarejestrowano istniejących kandydatów i zmieniono torun-ratusz:BASE z TODO na REWORK, bez zmiany zależności lub odbioru. 62 DONE / 1 REVIEW / 28 REWORK / 519 TODO; REF 49/49, BASE 0/49, pełne QA 0/49, shared 13/22. [Raport](audit/2026-11-28/torun-gamma-intake-review.json).

## 2026-11-29 — autonomous QA and Termux production handoff

Reviewed current runtime, source code, index, docs, backlog and workflow metadata at 521a8ca7b751fa1826a9be6467d519f43f7654e4. Owner authorizes autonomous decisions: no waiting for approval of individual images, accept fully verified stages immediately, reject defective candidates while preserving evidence, distinct manual byte transfer. Added bounded HANDOFF registry and corrected importer; locally verified importer SHA-256 and Python compilation. 62 DONE/28 REWORK/1 REVIEW/519 TODO, 0/49 BASE, 0/49 full QA, shared 13/22. No new generation, composite, acceptance or app build. Native phone read/write not yet verified. Live automation update separate. No app, workflow, signing, Shizuku or BACKLOG changes.

## 2026-11-29 — Bydgoszcz autonomous BASE pilot and generated-file transport

Actual selected Wikimedia preview inspected. Three generation requests / two correction rounds returned four real PNGs, local Pillow verify and SHA-256 4/4. All four rejected immediately: incorrect frontal camera, missing persistent skyline landmarks/terrace/sculpture, invalid partial-alpha surfaces, and baked skies/reflections on v2–v4. No owner approval, no candidate sent to runtime, no new DONE or composition. Drive rejected archive created, but all four generated-file upload requests returned BLOCKED_FILE_REFERENCE; archive remains empty. Phone OAuth/Termux unverified, no intake PR. No bypass attempted. Bydgoszcz TODO → REWORK, 62 DONE / 29 REWORK / 1 REVIEW / 518 TODO; 49 REF, 0 accepted BASE, 0 full QA, shared 13/22. Lease released. Continue independent scenes only with changed applicable conditions. [Report](audit/2026-11-29/bydgoszcz-master-and-drive-egress.json).

## 2026-11-29 — local download agent policy

Input 15f7ce90aedba4946b133010bf74758e33cdf152. Owner approved manual download + local agent, after BLOCKED_FILE_REFERENCE. 19 local tests PASS, existing rejected PNG used only as transport fixture, simulated PR/readback; no new graph, actual phone upload, generation, composite, BASE or DONE. Updated local handoff contract, registry, roadmap and task prompt. Existing 610 statuses unchanged. No runtime, app, workflow or secrets changes. Live automation update separate.

## 29.11.2026 — Lublin, niezależny pilot BASE

Dwa faktycznie wygenerowane mastery Bramy Krakowskiej odrzucone po porównaniu z obejrzanym alternatywnym kadrem Szatera (Commons 2009, CC BY-SA 3.0). Pierwotna strona Onet dostępna, jej fotografia nie dała się ponownie pobrać. Wady: obcięty finiał, za ciasna perspektywa i zmieniona pierzeja; alfa niepoprawna. Drugi obraz także z wmalowanym niebem i sezonowymi liśćmi. Oba PNG 1672×941 zweryfikowane lokalnie (pełne SHA-256 i Pillow); żadnego nie przekazano użytkownikowi, nie publikowano binariów ani runtime. Brak nowych PR intake/ przed próbą, zwolniona dzierżawa, Lublin TODO → REWORK. Stan: 62 DONE / 30 REWORK / 1 REVIEW / 517 TODO, REF 49/49, BASE 0/49, QA 0/49. Nie ponawiać tej samej edycji; następne niezależne sceny pozostają wykonalne. Raport: docs/wallpapers/audit/2026-11-29/lublin-master-pilot.json.

## 29.11.2026 — Rzeszów, niezależny pilot BASE

Dwa rzeczywiste mastery Rzeszowa (1672×941, RGB) oceniono względem obejrzanego szerokiego kadru Agawa288 (Commons, CC BY-SA 4.0). Pierwszy z płaskim kluczem magenta eliminuje wcześniejszy problem wadliwej alfy źródła, ale skala ratusza jest za duża, plac za płytki, zwieńczenie i boczne okna zmienione, przesunięte wyposażenie. Drugi zachowuje błędny kadr i ma wmalowaną szachownicę, nie przezroczystość. Oba odrzucono, pełne lokalne SHA-256 i Pillow PASS, bez eksportu, paczki, uploadu Drive lub zmian runtime. Rzeszów BASE TODO → REWORK, 62 DONE / 31 REWORK / 1 REVIEW / 516 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22. Dzierżawa zwolniona. Nie ponawiać edycji tych obrazów. Raport: docs/wallpapers/audit/2026-11-29/rzeszow-master-pilot.json.

## 29.11.2026 — Białystok, niezależny pilot BASE

29.11.2026 — Białystok / Pałac Branickich: 2 rzeczywiste mastery odrzucone. Pierwszy poprawnie używa prawie jednolitego klucza magenta, lecz rozbudowuje boczne arkady, powiększa pałac i basen oraz zmienia układ ogrodu względem obejrzanego zdjęcia szlaku miejskiego. Drugi zachowuje błędy i ma wmalowaną szachownicę RGB, nie alfę. Pełne lokalne SHA-256 i Pillow PASS, bez eksportu, paczki, uploadu Drive lub zmian runtime. Białystok BASE TODO → REWORK. 62 DONE / 32 REWORK / 1 REVIEW / 515 TODO; BASE 0/49, QA 0/49, shared 13/22. Dzierżawa zwolniona. Raport: docs/wallpapers/audit/2026-11-29/bialystok-master-pilot.json.

## 29.11.2026 — iterative QA replan and recovery queue

Owner-approved policy change; input 27be5ff4fbf1d7999c8280eeeee05850d3c43e88. Stan po migracji: 62 DONE, 28 REWORK, 1 REVIEW, 519 TODO; 49 scen / 610 rekordow. 4 niedostarczone BASE ponownie TODO, 19 istniejacych BASE REWORK do naprawy, 10 etapow warstw/shared QA do wznowienia zgodnie z zaleznosciami. 26 pozostalych BASE TODO bez dotychczasowego mastera. Zadnego nowego DONE. All 610 tasks, dependencies, expected outputs, artifact records, previous DONE and candidate dispositions retained. Four previous rejected handoffs stay historical; new versions must get fresh IDs. 33 tasks with explicit iteration route and prior defect evidence. No new generation, full binary QA, import, approval, runtime or APK change. Live prompt sync separate.

Independent automation readback: iterative TASK-PROMPT.md exactly matches live prompt (SHA-256 eac50d8583d71334c4d1beb719d535bbfe99da19a8a2afa93e036b051923f391); enabled, existing hourly schedule unchanged. This confirms configuration only, not a new successful art run or phone import.

## 29.11.2026 — iteracyjny odzysk dwóch masterów

29.11.2026 — odzyskano dwa wcześniejsze oryginały (Bydgoszcz i Rzeszów) i przyjęto je do dalszej naprawy w trybie ACCEPT_FOR_REPAIR. Sprawdzono rzeczywiste SHA-256, referencje oraz lokalne kompozyty przed/po; przywrócono 978995 pikseli nieprzezroczystych w Bydgoszczy, usunięto 716194 piksele klucza w Rzeszowie. Oryginały w sprawdzonym ZIP DriveDeck-20261129T1400Z-recovery.zip, dwa nowe WAITING_UPLOAD, bez ponownej generacji i bez nowego DONE. Pozostałe wady architektury/warstw i pełny readback pozostają do naprawy. 62 DONE / 30 REWORK / 1 REVIEW / 517 TODO; 0/49 BASE DONE, 0/49 QA DONE. Handoff nie jest odbiorem produkcyjnym. Dzierżawa zwolniona. Raport: docs/wallpapers/audit/2026-11-29/iterative-master-recovery.json.

## 29.11.2026 — drugi pakiet iteracyjnego odzysku masterów

29.11.2026 — odzyskano Lublin (Brama Krakowska) i Białystok (Pałac Branickich) z wcześniejszych oryginałów. Oba ACCEPT_FOR_REPAIR: Lublin +795208 nieprzezroczystych pikseli i korekta 2075 pikseli obwódki; Białystok 598840 pikseli przezroczystych po usunięciu magenty oraz druga korekta krawędzi 25553 pikseli. Wciąż konieczne lokalne poprawki finialu Lublina, arkad/basenu Białegostoku i gałęzi. Zweryfikowany ZIP DriveDeck-20261129T1500Z-recovery.zip zawiera dwa niezmienione oryginały. Cztery aktywne WAITING_UPLOAD (w tym poprzednie Bydgoszcz/Rzeszów); żadnego nowego DONE, PR intake ani receipt. 62 DONE / 32 REWORK / 1 REVIEW / 515 TODO; BASE 0/49, QA 0/49. Bez zmian runtime. Dzierżawa zwolniona. Raport: docs/wallpapers/audit/2026-11-29/iterative-master-recovery-1500.json.

## 29.11.2026 — pilot maski gałęzi Pałacu Branickich

Na istniejącym oryginale, bez nowej generacji, wykonano dwie lokalne próby mattingu. W drugiej silna magenta w badanym obszarze spadła z 30 668 do 0 pikseli względem binarnego klucza, ale pozostały rozmyte gałęzie i zabarwienie w kompozycie; nie promowano wyniku ani nie porównywano liczbowo z wcześniejszą naprawą (brak jej pełnych bajtów). Zachowano oryginał ACCEPT_FOR_REPAIR, zadanie REWORK/HOLD dla tej metody. Skrypt i wyniki: docs/wallpapers/audit/2026-11-29/branicki-branch-matte.json. Kolejka 4/4 WAITING_UPLOAD, bez otwartych PR intake. Oba dotychczasowe ZIP przechodzą CRC oraz weryfikację wszystkich czterech hashy z manifestów. 62 DONE / 32 REWORK / 1 REVIEW / 515 TODO; 0/49 BASE DONE, 0/49 QA DONE. Brak nowej paczki i zmian runtime.

## 29.11.2026 — Bydgoszcz: wydzielenie widocznej wody (pilot)

Na rzeczywistym masterze oczekujacym na import wyznaczono maske Brdy (242340 pikseli). Pelna rekompozycja widocznych pikseli bez roznic po korekcie alfy wody; zero zmian poza maska w tescie niezaleznej barwy. Maska i skrypt utrwalone jako fixture, nie gotowa neutralna woda ani zaakceptowany BASE. Odbicia i roslinnosc pozostaja do naprawy, kamera niezamrozona. 4/4 handoffy bez zmian; 62/610 DONE. Raport: docs/wallpapers/audit/2026-11-29/brda-water-footprint.json.

## 29.11.2026 — Lublin: widoczna głębia przejazdu Bramy Krakowskiej (pilot)

Na rzeczywistym, zweryfikowanym SHA-256 oryginale wydzielono 2033 piksele tylnej elewacji widocznej przez przejazd i 1453 piksele posadzki. Bez nakładania masek; dokładne złożenie warstw i kompozycja RGBA; niezależne oświetlenie tylnej elewacji zmienia wyłącznie 2033 piksele, bez zmian w murze i posadzce. Dwie maski i skrypt utrwalone jako fixture, nie gotowy DEPTH ani BASE. Zwieńczenie wieży, pełna geometria i przesłony nadal do poprawy. 4/4 WAITING_UPLOAD bez nowych PR, oba ZIP zweryfikowane. 62 DONE / 32 REWORK / 1 REVIEW / 515 TODO; BASE 0/49, QA 0/49. Bez nowej generacji, paczki i zmian runtime. Raport: docs/wallpapers/audit/2026-11-29/lublin-portal-ownership.json.

## 29.11.2026 — Rzeszów: pilot szyb latarni

29.11.2026 — Rzeszów: na dokładnym oryginale oczekującym na import wyznaczono sześć szyb latarni (3059 pikseli), skorygowano 1459 pikseli z nadmiarem magenty; w teście lokalnym włączenie światła zmienia tylko maskę szyb. Pozostały obwódki magenty na metalu, zwieńczenie ratusza i finalne warstwy. Maska i skrypt jako fixture, nie gotowe LIGHT/BASE. 4/4 WAITING_UPLOAD, brak nowych PR, 62/610 DONE, żadnych nowych generacji/paczek i zmian runtime. Raport: docs/wallpapers/audit/2026-11-29/rzeszow-lamp-glazing.json.

## 29.11.2026 — Rzeszów: naprawa maty krawędziowej

Na przypiętym oryginale RGB wykonano nową metodę odwracania mieszania z rzeczywistym kluczem magenta. Względem odtworzonego porównania progowego odzyskano 5433 piksele częściowej alfy, liczba silnie magentowych pikseli krawędzi spadła 368 → 75, błąd ponownego złożenia z kluczem 14,832 → 2,334. Zachowano 837497 pikseli wnętrza i wcześniejszą maskę szyb. Obejrzano pełne kompozyty i detale; pozostają kolorowe obwódki, geometria wieży, kadr i roślinność. Lepszy kandydat techniczny lokalnie, odtwarzalny skrypt i raport na main; nie BASE DONE, brak pełnego zdalnego odczytu PNG. 4/4 WAITING_UPLOAD, brak nowych PR; 62/610 DONE, 32 REWORK, 1 REVIEW, 515 TODO. Bez nowych generacji/paczek i zmian runtime. Raport: docs/wallpapers/audit/2026-11-29/rzeszow-edge-matte.json.


## 29.11.2026 — Białystok: wnętrze basenu

Na oryginale RGB oczekującym na import wyznaczono konserwatywną maskę 17 638 pikseli wnętrza tafli. Test rozdzielnych warstw odtwarza źródło bez różnic RGB; test koloru zmienia tylko maskę (0 pikseli poza nią). Obejrzano podgląd: kamienny rant zachowany, cienki pas przy krawędzi wymaga dopracowania, a basen wciąż ma nieprawidłowy rozmiar i otoczenie. Maska i skrypt to fixture, nie gotowy SURFACE/BASE. Pełny odczyt binarny maski z przypiętego commitu identyczny z lokalnym plikiem. 4/4 WAITING_UPLOAD, brak PR intake, 62/610 DONE, 32 REWORK, 1 REVIEW, 515 TODO; brak nowych generacji/paczek i zmian runtime. Raport: docs/wallpapers/audit/2026-11-29/branicki-basin-ownership.json.


## Aktualizacja 29.11.2026 — rzeczywisty preflight paczek agenta

Dwa istniejace ZIP przeszly `prepare_items` aktualnego, lokalnie odczytanego agenta (zgodny Git blob i SHA-256): 4/4 `authorize` PASS, 4/4 hash oryginalu oraz paczki, 8/8 REF/camera bez zmian od przypietych rewizji, przypiety importer zgodny. Brak otwartych PR i galezi intake, brak lease, cztery WAITING_UPLOAD. Nie zweryfikowano telefonu ani zdalnego receipt. Zero nowej sztuki i DONE; bez powielania paczek. Raport: docs/wallpapers/audit/2026-11-29/agent-existing-package-preflight.json.

## 30.11.2026 — autonomiczny odbiór czterech intake

PR #3–#6: cztery rzeczywiste oryginały (Bydgoszcz, Rzeszów, Lublin, Białystok) odczytane lokalnie z istniejących ZIP i zweryfikowane hashlib SHA-256; zgodność z pełnym natywnym readback Termux, blobami w przypiętych commitach oraz REF/camera. Obejrzano oryginały i porównano cechy z referencjami. Cztery ACCEPT_FOR_REPAIR, HANDOFF REVIEWED, iteracje QUEUED; kandydaci zachowani bez zmiany bajtów. Brak niezależnego pełnego pobrania binarnego w chmurze; natywny receipt dotyczy intake, nie finalnego main. 0/4 aktywnych handoffów; 62/610 DONE, 0 BASE DONE, brak nowych generacji i runtime. Następne działania: celowane korekty bryły/zwieńczeń/otoczenia. Raport: docs/wallpapers/audit/2026-11-30/intake-reconciliation.json.

## 30.11.2026 — korekta Hiellego i pilot Olsztyna

Odzyskano i zweryfikowano oryginał v2 Hiellego (SHA-256 zgodny z rejestrem), obejrzano zdjęcie Onet oraz referencję Olsztyna. Dwie rzeczywiste generacje: Hiellego alternatywny master RGB z lewą balustradą i prawymi misami drzew — ACCEPT_FOR_REPAIR, bez zamrożenia kamery; nadal korekta jasnej lewej elewacji i skali łącznika. Drugi wynik zamiast zamku w Olsztynie pokazał Hiellego — REJECTED, Olsztyn TODO/HOLD do niezależnego kontekstu. Jeden rzeczywisty ZIP z oryginalnym PNG, pełny lokalny readback i zgodny SHA-256, 1/4 WAITING_UPLOAD, lease zwolniony. 62/610 DONE, 0 BASE DONE, brak zmian runtime. Raport: docs/wallpapers/audit/2026-11-30/hiellego-alternate-and-olsztyn-routing.json.


## wallpapers-20261130T0059Z-hiellego-matte-pilot
2026-11-30: alternate RGB source hash verified from actual ZIP; local soft matte v2 removes strong measured magenta spill in test day/night composites (1150 -> 0), 7232 fractional alpha pixels, 1430107 protected pixels unchanged; v1 rejected for increased spill. V2 slightly softens distant roofline; fixture only. No production BASE/camera freeze; same original handoff. docs/wallpapers/audit/2026-11-30/hiellego-alternate-soft-matte.json
- 0 new generations; 0 new DONE; active handoffs 1/4; no runtime/agent/workflow/automation changes. Source and existing history unchanged. Lease released.


## 30.11.2026 — Olsztyn: niezależna generacja mastera
Olsztyn-zamek:BASE: poprawne miejsce po wcześniejszym błędzie kontekstu. 1 realny RGB PNG 1672×941, ACCEPT_FOR_REPAIR, nowy ZIP DriveDeck-20261130T0202Z-olsztyn.zip ze zweryfikowanym manifestem i pełnym odczytem. Dalsze miejscowe korekty: górny margines szczytu, proporcje mostu/progu, miejsca nasadzeń wierzby, oddzielenie wody i alfy. Hiellego bez duplikatu, poprzedni handoff nadal oczekuje. 62/610 DONE, 0 BASE DONE, 2/4 aktywnych przekazań, lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/olsztyn-independent-master.json.

## 30.11.2026 — Olsztyn: podział wody (pilot)
Odzyskano wygasłą dzierżawę i zweryfikowano oryginał z istniejącego ZIP (dokładne bajty, SHA-256, CRC), przypięte REF/camera bez zmian. Trzy osobne maski wody: Łyna w pierwszym planie 178 379 px, woda nad progiem 7 290 px, kaskada z pianą 17 497 px. Razem 203 166 px, 0 nakładających się pikseli, 0 błędów rekonstrukcji RGB, 0 zmian poza maskami. Cztery maski i skrypt odczytano w pełni z main, zgodne SHA-256. Wizualnie zachowano most i brzegi; pozostały wąskie strefy przejściowe, wmalowane odbicia i piana. To fixture źródłowy, nie gotowa warstwa; po korekcie geometrii ponownie zarejestrować granice. Olsztyn REWORK/QUEUED, najlepszy master bez zmian; 62/610 DONE, 0/49 BASE, 2/4 WAITING_UPLOAD, 0 generacji, lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/olsztyn-water-ownership.json.


## 30.11.2026 — odbiór oryginałów Hiellego i Olsztyna
PR #7 i #8: dwa mastery RGB 1672×941, lokalne SHA-256 i Git blob identity zgodne z receipt Termux, przypięte REF/camera bez zmian. ACCEPT_FOR_REPAIR; REWORK / QUEUED, oba przekazania REVIEWED. Oryginały kandydatów zachowane bez konwersji, nie w runtime. Niezależny pełny odczyt binarny z main nadal wymagany przed DONE. Hiellego: jasna lewa elewacja i proporcje łącznika; Olsztyn: górny margines, nasadzenia, most i woda. 62/610 DONE, 0 BASE DONE, 0/4 aktywnych przekazań, 0 generacji. Raport: docs/wallpapers/audit/2026-11-30/intake-hiellego-olsztyn.json.


## 30.11.2026 — Olsztyn: piana u podstawy kaskady (pilot)
2026-11-30: source-pinned Olsztyn waterfall pilot isolated contact foam (3412 px) from falling curtain (14085 px), exact parent mask SHA-256, 0 overlaps/missing/outside changes/restore errors. Approximate foam-off luminance 202.39 -> 112.94; visual crop shows substantially reduced white contact band, residual fringe remains. Two masks and replay script full readback verified. Fixture only; do not freeze camera or mark BASE/SURFACE DONE. docs/wallpapers/audit/2026-11-30/olsztyn-foam-contact.json 62/610 DONE, 33 REWORK, 1 REVIEW, 514 TODO, 0/49 BASE, 0/4 aktywnych przekazań, 0 generacji. Nowy dowód: dwa PNG i skrypt, pełny odczyt 3/3. Następna praca: korekta geometrii i ponowna rejestracja, bez duplikacji oryginału.


## 30.11.2026 — Opole: pierwszy master, Hiellego: izolacja kontekstu
Opole: rzeczywisty PNG RGB 1672×941, ACCEPT_FOR_REPAIR, 2 267 184 B, SHA-256 3e193d704a07a88942dccc73f5a5e2ce6b3842f150156744533acec81d0d908b. Własny ZIP z oryginałem i zweryfikowanym manifestem, WAITING_UPLOAD 1/4. Wymaga miejscowej korekty zegara i cylindrycznej kondygnacji wieży, zwieńczenia, marginesu i pomnika, nie gotowego BASE. Hiellego: próba edycji zwróciła ponownie ratusz zamiast ulicy; odrzucono wynik, zachowano najlepszy master, HOLD do niezależnego kontekstu edycji. 2 generacje, 1 przyjęta do naprawy, 1 odrzucona; 62/610 DONE, 0/49 BASE, 0/49 QA, lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/opole-first-master-and-hiellego-context.json.


## 30.11.2026 — Opole: pilot maski nieba i krawędzi wieży
Opole: rzeczywisty master RGB z istniejącego ZIP zweryfikowany; miękka maska i korekta chroma z wyizolowaną 40-pikselową kieszenią. Silny spill w obszarze pomiaru 3852 → 0, 8497 pikseli częściowej alfy, 815421 chronionych pikseli RGB bez zmian. Pięć lokalnych wyników odtworzono bajt w bajt. Na main skrypt odtwarzający i raport; PNG pozostają lokalne. Geometria i zegar wymagają poprawy, BASE REWORK / QUEUED, pierwotny handoff WAITING_UPLOAD 1/4. Brak nowych PR intake i generacji. Pełny odczyt binarny dużych masterów z main nadal niedostępny przez złącze. 62/610 DONE, 0/49 BASE, 0/49 QA, lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/opole-silhouette-matte.json.


## 30.11.2026 — Kielce: pierwszy master dziedzińca
Kielce, Pałac Biskupów Krakowskich: pierwszy rzeczywisty master RGB 1672×941, ACCEPT_FOR_REPAIR, 2 250 919 B, SHA-256 04a0dad205b33eed9fd3032772d1230d1adfd971c53368e13e0ba9cfd7a41244. Rozpoznawalny korpus, trzy arkady loggii, trzy lukarny, zielone hełmy i skrzydła. Do korekty margines iglicy, proporcje latarni, balustrady i ornament loggii, rytm okien i ściany parawanowe. ZIP z oryginałem i zweryfikowanym manifestem; WAITING_UPLOAD 2/4 (Opole i Kielce). Brak nowego PR intake, Hiellego HOLD do izolowanej edycji, 1 generacja przyjęta do naprawy, 0 odrzuconych. 62 DONE / 35 REWORK / 1 REVIEW / 512 TODO, BASE 0/49, QA 0/49; lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/kielce-first-master.json.


## 30.11.2026 — Kielce: prześwity latarni, podwójny klucz
Kielce: lokalny pilot na zweryfikowanym oryginale RGB z ZIP. Zidentyfikowano 15 oddzielnych składowych magenta (660 px) i białe fragmenty nieba w trzech latarniach; w obrębie 379 pikseli białych seed liczba z alfą >20 zmalała z 379 do 5. 883275 chronionych pikseli bez zmian, 9941 częściowej alfy, 5/5 wyników odtworzono bajt w bajt. Wersja v2 lepsza wizualnie, pozostają drobne obwódki i konieczne korekty artystyczne. Skrypt i raport na main, PNG lokalne; oryginalny handoff bez zmian. REWORK / QUEUED, 62 DONE / 35 REWORK / 1 REVIEW / 512 TODO, BASE 0/49, QA 0/49, WAITING_UPLOAD 2/4, brak nowych PR i generacji. Raport: docs/wallpapers/audit/2026-11-30/kielce-lantern-matte.json.

### 2026-11-30 — Olsztyn: reversible frame pilot

2026-11-30: Olsztyn reversible frame pilot: upper clearance 13 -> 61 px, native 1672x941, 1493096 retained pixels unchanged, 80256 lower foreground pixels cropped and retained as reversible strip, exact original reconstruction (0 errors), six local files replay byte-identical. Actual day/dark comparison shows improved clearance at cost of reduced river foreground. Original remains best canonical master, optional reframe only; no camera freeze, new BASE DONE or handoff. docs/wallpapers/audit/2026-11-30/olsztyn-reversible-frame.json


## 30.11.2026 — Radom: pierwszy master
`radom-ratusz:BASE` — 1 oryginalny RGB PNG 1672×941, ACCEPT_FOR_REPAIR, DriveDeck-20261130T1300Z-radom.zip z manifestem, pełnym odczytem ZIP i SHA-256. Korekty: szerokość wieży i zegara, herb, rozmieszczenie nasadzeń, kadr placu. REWORK/QUEUED, 62/610 DONE, 36 REWORK, 1 REVIEW, 511 TODO, 0 BASE DONE, 3/4 aktywne przekazania. Lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/radom-first-master.json.


## 30.11.2026 — Radom: miękka maska nieba
`radom-ratusz:BASE` — zweryfikowany oryginał z istniejącego ZIP, 2 lokalne iteracje mattingu. Silne przebarwienia w mierzonym obszarze: 2209 (twarda maska) → 239 (v1) → 0 (v2); 4588 pikseli częściowej alfy, 942320 chronionych pikseli bez zmian. V2 preferowana wizualnie mimo większego błędu rekonstrukcji chroma na części krawędzi (MAE 1,925/255). 5/5 plików odtworzono bajt w bajt. Skrypt i raport, PNG robocze lokalnie. Oryginał nadal najlepszy master, wymaga korekty wieży/herbu/nasadzeń i kadru; ponowna rejestracja po korekcie. REWORK/QUEUED, 62 DONE / 36 REWORK / 1 REVIEW / 511 TODO, BASE i QA 0/49, WAITING_UPLOAD 3/4, bez nowych generacji, lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/radom-silhouette-matte.json.


### 2026-11-30 — odbiór oryginałów Opole i Kielce

PR intake #9/#10: oba oryginalne mastery RGB 1672×941 obejrzane z poprzednio zaakceptowanych ZIP; SHA-256, rozmiary, Git blob identity oraz pełne readback receipts Termux zgodne; 4/4 przypięte REF/camera bez zmian. Zakres każdego PR tylko cztery pliki kandydata, bez runtime. Oryginały zachowane na main jako kandydaci do naprawy. ACCEPT_FOR_REPAIR / REWORK / QUEUED; geometria nadal wymaga korekt. Niezależny pełny odczyt binarny z main pozostaje warunkiem produkcyjnego DONE. WAITING_UPLOAD 1/4 (Radom); 62 DONE / 36 REWORK / 1 REVIEW / 511 TODO, BASE i QA 0/49; bez nowych generacji. Raport: docs/wallpapers/audit/2026-11-30/intake-opole-kielce.json.


### 2026-11-30 — odbiór oryginału Radom

PR intake #11: dokładny oryginał RGB 1672×941, 2220016 B, SHA-256 z lokalnego ZIP zgodne z receipt Termux i identycznym Git blobem w rewizji receipt i PR. Obejrzano oryginał oraz miniaturę PR, ponownie porównano fotografię Voytek S i kadr z 2021 r. REF/camera bez zmian w trzech rewizjach; tylko cztery pliki kandydata, bez runtime. ACCEPT_FOR_REPAIR / REWORK / QUEUED; zachowano oryginał i wcześniejszy pilot maski. Korekta artystyczna wieży, herbu, prawej attyki i nasadzeń pozostaje. Niezależny pełny odczyt binarny z main wymagany przed DONE. WAITING_UPLOAD 0/4, 62 DONE / 36 REWORK / 1 REVIEW / 511 TODO, BASE i QA 0/49. Bez nowych generacji. Raport: docs/wallpapers/audit/2026-11-30/intake-radom.json.


## 30.11.2026 — Częstochowa: pierwszy master
Czestochowa-jasna-gora:BASE — jeden rzeczywisty RGB PNG 1672×941, ACCEPT_FOR_REPAIR / REWORK / QUEUED; rozpoznawalna Brama Lubomirskich, wieża i przedpole, brak wady krytycznej. Korekta położenia wieży, górnego marginesu, detalu bramy i nasadzeń; nie zamrożono kamery. ZIP DriveDeck-20261130T1700Z-czestochowa.zip i pełny odczyt oryginału PASS. 62 DONE / 37 REWORK / 1 REVIEW / 510 TODO, 0 BASE DONE, 1/4 aktywne przekazania, lease zwolniony. Raport: docs/wallpapers/audit/2026-11-30/czestochowa-first-master.json.


## 30.11.2026 — Częstochowa: odbiór intake #12
Czestochowa-jasna-gora:BASE — oryginał RGB 1672×941, 2 240 910 B, SHA-256 i Git blob z lokalnego ZIP zgodne z PR i natywnym receipt Termux. REF/camera bez zmian; tylko 4 pliki kandydata. Obejrzano oryginał i miniaturę oraz porównano rzeczywiste kadry bramy. ACCEPT_FOR_REPAIR / REWORK / QUEUED; poprawić miecz, mozaikę, położenie wieży, górny margines i prawy punkt nasadzenia. Pełny odczyt binarny z main i produkcyjny QA nadal wymagane. 62 DONE / 37 REWORK / 1 REVIEW / 510 TODO, BASE i QA 0/49, aktywne przekazania 0/4. Brak nowych generacji. Raport: docs/wallpapers/audit/2026-11-30/intake-czestochowa.json.


## 30.11.2026 — Częstochowa: pilot prześwitów i ogrodzenia
Czestochowa-jasna-gora:BASE pozostaje REWORK / QUEUED. Zweryfikowany oryginał RGB 1672×941 (SHA-256 bf5db20f…; lokalna tożsamość blob zgodna z intake). V2 maski ograniczył silną magentę w widocznych pikselach z 187 do 23 względem v1, zachował 687909 chronionych pikseli i 11928 częściowo przezroczystych; 5/5 plików powtarzalnych. Obejrzano krzyż, miecz, prześwity wieży, łuk i ogrodzenie oraz kompozyty z jasnym i ciemnym tłem. Pozostały lokalne różowe/zielone obwódki i poprawki artystyczne. Oryginał zachowany, wyłącznie fixture, bez BASE DONE i bez runtime. 62/610 DONE, 0/49 BASE, 0/49 QA, 0/4 aktywnych handoffów. Raport: docs/wallpapers/audit/2026-11-30/czestochowa-ironwork-matte.json.


## 30.11.2026 — decyzja właściciela: cztery lokalne sceny jako pierwsze
Dodano Wiskitki, Mszczonów, Grodzisk Mazowiecki i Skierniewice jako sceny rozszerzenia (BACKLOG-LOCAL.json, 48 rekordów, queue_order ujemne). REF 4/4 DONE: obejrzane zdjęcia z Wikimedia Commons, autor/licencja zapisane, pliki reference.json i camera.json w commicie 18c724a, SHA-256 i blob Git zapisane w artifacts. BACKLOG.json bez zmian (62/610 DONE). select_work.py: pierwsze wykonalne zadania to wiskitki-kosciol:BASE, mszczonow-kosciol:BASE, grodzisk-mazowiecki-kosciol:BASE, skierniewice-palac-prymasowski:BASE. Agent Termux/importer v4 przyjmują lokalne BASE (aktualizacja na telefonie oczekuje). Brak generacji, brak nowych PNG.

## 30.11.2026 — Bielsko-Biala: pierwszy master
bielsko-biala-ratusz:BASE — jeden rzeczywisty RGB PNG 1672×941, ACCEPT_FOR_REPAIR / REWORK / QUEUED; rozpoznawalny ratusz z wieza po prawej, arkadowa galeria, zielony helm, oculi i potrojne wejscie. Poprawic rzezby tympanonu, bryle skrzydla, nasadzenia i margines (25 px); kamera niezamrozona. ZIP DriveDeck-20261130T2000Z-bielsko.zip i pelny odczyt oryginalu PASS. 62 DONE / 38 REWORK / 1 REVIEW / 509 TODO, 0 BASE DONE, 1/4 aktywne przekazania, lease zwolniony. PR #13 otwarty, poza main; nie zmieniono zakresu 610/49 ani agenta. Raport: docs/wallpapers/audit/2026-11-30/bielsko-first-master.json.


## 30.11.2026 — Bielsko-Biała: pilot prześwitów wieży i balustrad dachu
bielsko-biala-ratusz:BASE pozostaje REWORK / QUEUED. Zweryfikowany oryginał RGB 1672×941 (SHA-256 zgodny z manifestem ZIP i HANDOFF); v2 ogranicza silną magentę widoczną w górnej latarni z 113 do 0 pikseli, 12787 częściowej alfy, 746869 pikseli chronionych bez zmian. 5/5 plików powtarzalnych; rzeczywiste kompozyty na jasnym i ciemnym tle obejrzane. Pozostały zielono-niebieskie obwódki cienkich balustrad, korekta tympanonu, skrzydła, nasadzeń i marginesu. Tylko fixture; oryginalny master pozostaje WAITING_UPLOAD (1/4), 62/610 DONE, 0/49 BASE, 0/49 QA, bez runtime i bez nowej generacji. PR #13 scalony: 4 lokalne sceny w osobnym BACKLOG-LOCAL.json mają pierwszeństwo, aktualizacja agenta v4 na telefonie i synchronizacja promptu oczekują. Raport: docs/wallpapers/audit/2026-11-30/bielsko-ironwork-matte.json.


## 2026-12-01 — odzyskanie wygaslej dzierzawy Wiskitek

- Expired lease; no accessible generated original in conversation/container/library and no intake PR; not an artistic rejection. Recovered before independent new attempt. Nowa rezerwacja wallpapers-20261130T2304Z-wiskitki-recovery.


## 2026-12-01 — Wiskitki: pierwszy użyteczny master

- Odzyskano wygasłą dzierżawę bez dostępnego wyniku, zachowano historię. Dwie niezależnie dostępne wersje RGB 1672×941; v2 ACCEPT_FOR_REPAIR, v1 alternatywa bez transferu. Oryginał v2 i manifest ZIP zweryfikowane hashlib i pełnym odczytem. Lokalny BASE REWORK/QUEUED, nie DONE. 62/610 podstawowych DONE, 4/48 lokalnych DONE, 2/4 aktywnych handoffów; dzierżawa zwolniona. Raport: docs/wallpapers/audit/2026-12-01/wiskitki-first-master.json.


## 2026-12-01 — Wiskitki: pilot prześwitów dzwonnicy, latarni i ogrodzenia

Wiskitki:BASE pozostaje REWORK / QUEUED. Zweryfikowany oryginał v2 (1924944 B, SHA-256 zgodny z ZIP i HANDOFF); dwie iteracje maskowania, 106 → 0 silnie magentowych pikseli widocznych według progu, 885002 przezroczyste, 8666 częściowej alfy, 679601 chronionych bez zmian, grunt poniżej y=790 w pełni kryjący. 6/6 plików powtarzalnych. Pozostały obwódki i poprawki artystyczne; brak zamrożenia kamery i produkcyjnego readback. 62/610 podstawowych DONE, 4/48 lokalnych DONE, 0/53 BASE/QA, 2/4 aktywne handoffy bez duplikatów, lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/wiskitki-fence-belfry-matte.json.


## 2026-12-01 — Mszczonów: pierwszy master

Mszczonow:BASE REWORK / QUEUED; 1 niezależny master RGB 1672×941, ACCEPT_FOR_REPAIR, oryginał 1641827 B, SHA-256 cafc3129344524ebbf7400c26e89fc557a991d9e6c8105eefcab17ed5fd49d2f. Oryginalny ZIP i manifest sprawdzone pełnym odczytem. Do naprawy: grupy okien, finiale, margines nad iglicą i brak gruntu za ogrodzeniem; kamera niezamrożona. 62/610 podstawowych DONE, 4/48 lokalnych DONE, 0/53 BASE/QA, 3/4 aktywne handoffy; lease zwolniony. Hiellego pełny odczyt binarny nadal niedostępny (fetch_file empty; fetch_blob UnicodeDecodeError). Raport: docs/wallpapers/audit/2026-12-01/mszczonow-first-master.json.


## 2026-12-01 — Mszczonów: pilot rozdzielenia brakującego gruntu od nieba

Mszczonow:BASE REWORK / QUEUED. Oryginał zgodny z ZIP i HANDOFF (1641827 B; SHA-256 cafc3129…). Obejrzano źródło i referencje; 41268 pikseli chroma za ogrodzeniem wyłączono z automatycznej klasyfikacji jako niebo, w tym 19004 w konserwatywnym obszarze wymagającym odtworzenia gruntu i 22264 w pasie niepewnego horyzontu. 506115 pikseli poza kluczem bez zmian; 6/6 PNG odtwarzalne bajtowo. Kompozyt diagnostyczny, nie odtworzony grunt ani gotowa alfa. Następna czynność: miejscowa rekonstrukcja rzeczywistego gruntu i punktów nasadzeń przed pełnym matte. Oryginał i 3/4 handoffów bez zmian; 66/658 DONE, 0/53 BASE/QA, bez nowych generacji, lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/mszczonow-ground-occlusion.json.


## 2026-12-01 — Grodzisk Mazowiecki: pierwszy master

Grodzisk:BASE REWORK / QUEUED; 1 niezależny RGB PNG 1672×941, ACCEPT_FOR_REPAIR, 1900511 B, SHA-256 7c87d1e895ec135b512b1aaef909c9323c1aef542babe90ce20064866ebd4263. Obejrzano faktyczny wynik i alternatywne fotografie. Do korekty: prostokątne żaluzje wieży, proporcje hełmu, malowidło kruchty, krzyż na szczycie, margines 10 px, wydzielenie żywopłotu i miejsca nasadzeń; kadr niezamrożony. ZIP DriveDeck-20261201T0357Z-grodzisk.zip (1764869 B) i manifest przeszły pełny lokalny odczyt, oryginał zachowany. 62/610 podstawowych DONE, 4/48 lokalnych DONE, 0/53 BASE/QA, 4/4 aktywne handoffy; lease zwolniony. Brak nowych produkcyjnych warstw; agent i harmonogram bez zmian. Raport: docs/wallpapers/audit/2026-12-01/grodzisk-first-master.json.


## 2026-12-01 — cztery przyjęcia lokalne (PR #14–17)

Weryfikacja czterech rzeczywistych intake PR: Bielsko-Biała, Wiskitki, Mszczonów, Grodzisk Mazowiecki. Lokalny odczyt 4/4 ZIP, pełne SHA-256 i Git blob SHA-1 zgodne z receipt oraz obydwoma rewizjami PR; REF/camera bez zmian. Łącznie 7720348 B. Termux zgłosił pełny readback; niezależny odczyt pełnego PNG z chmury nadal niedostępny. Ponownie obejrzano rzeczywiste lokalne oryginały, bez zmiany wcześniejszej decyzji ACCEPT_FOR_REPAIR. HANDOFF REVIEWED 4/4, kolejka 0/4, wszystkie BASE REWORK/QUEUED z dotychczasowymi planami; 62/610 + 4/48 DONE, brak nowego DONE, generacji lub pełnego QA. PR pozostają draft, nie scalono runtime, nie zmieniono agenta ani harmonogramu. Raport: docs/wallpapers/audit/2026-12-01/intake-bielsko-wiskitki-mszczonow-grodzisk.json.


## 2026-12-01 — Grodzisk Mazowiecki: soft matte pilotaż

Grodzisk:BASE pozostaje REWORK / QUEUED, ACCEPT_FOR_REPAIR. Oryginał ZIP 1 900 511 B zgodny z SHA-256 intake #17. Obejrzano źródło, zdjęcia oraz kompozyty. V2 zachowuje 685 974 chronione piksele; 879 691 pikseli przezroczystych, 7 619 częściowo; nadmiar zieleni w częściowo przezroczystych pikselach metalu 1846 → 0, bez zmiany alfy. 6/6 plików identycznych w ponownym wykonaniu. Pozostały korekty artystyczne, kadru, zieleni i finalny eksport. 66/658 DONE, 0 nowych DONE, 0 nowych generacji, 0 aktywnych handoffów, lease zwolniony. Skrypt i raport, bez promocji runtime: docs/wallpapers/audit/2026-12-01/grodzisk-metal-matte.json.


## 01.12.2026 — Skierniewice: pierwszy master RGB
Skierniewice-palac-prymasowski:BASE — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Obejrzano źródłowe i dodatkowe fotografie oraz wynik ImageGen. Oryginał 1672×941 RGB, 2 406 915 B, SHA-256 07c29ef1ccf4a730649094c9c14450d23858d5ba40ae0a7617ee40d2f7baa704. ZIP DriveDeck-20261201T0702Z-skierniewice.zip z manifestem, pełny lokalny odczyt zgodny. Dalsza korekta łącznika i pawilonu, detali dachu/balkonu, nasadzeń i marginesów; kamera niezablokowana. 1/4 aktywnych przekazań, lease zwolniony; 62/610 + 4/48 DONE, 0 BASE DONE, 0 QA scen. Nie zmieniono runtime/agenta. Raport: docs/wallpapers/audit/2026-12-01/skierniewice-first-master.json.


## 2026-12-01 — Skierniewice: pilotaż maski dachu

Skierniewice:BASE — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Zweryfikowany oryginał ZIP 2 406 915 B. Obejrzano źródło, fotografie, kompozyty i detale. Miękka alfa zachowuje iglicę; 636 751 pikseli przezroczystych, 4 020 częściowo, 932 549 chronionych bez zmian, grunt zachowany. Dwie iteracje: silny spill magenta 11 → 0 (próg q>80), drobne obwódki nadal widoczne. 6/6 plików identycznych po powtórzeniu. Potrzebna korekta łącznika, pawilonu, metalowej balustrady, lamp, nasadzeń i kamery. 66/658 DONE, 0 nowych DONE/generacji, 1/4 handoffów (Skierniewice oczekuje), lease zwolniony. Skrypt i raport, bez promocji runtime: docs/wallpapers/audit/2026-12-01/skierniewice-roof-matte.json.


## 2026-12-01 — Wiskitki: miejscowa naprawa dwóch lancetów

Wiskitki:BASE — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Pełny wynik ImageGen odrzucony jako zastępstwo mastera (przestawione obiekty i zmieniona bryła); użyto wyłącznie dwóch wycinków okien, zarejestrowanych i dopasowanych kolorystycznie do pierwotnego RGB. 8 743 zmienionych pikseli, 1 564 609 bez zmian, zero zmian poza dwoma obszarami. Obejrzano źródło, zdjęcia, wynik oraz kompozyty z jasnym/ciemnym tłem; 3/3 plików identycznych po powtórzeniu. Poprawiony master wiskitki-kosciol-20261201T0900Z-tower-repair-lancets przekazywany w DriveDeck-20261201T0900Z-wiskitki-lancets.zip; ZIP sprawdzony bajtowo. Górne zwieńczenia, wejście, nasadzenia, margines oraz resztkowe obwódki nadal do naprawy. 66/658 DONE, 0 nowych DONE, 1 generacja użyta lokalnie (odrzucona jako cały kadr), 2/4 aktywne przekazania; lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/wiskitki-lancets-local-repair.json.


## 2026-12-01 — Wiskitki: lokalny pilot górnych żaluzji wież

Wiskitki:BASE — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Na zweryfikowanej poprawionej wersji lancetów przeniesiono dwie czerwonobrązowe faktury żaluzji z istniejącego donora. 1 183 piksele zmienione, 1 572 169 bez zmian, zero zmian poza obszarami naprawy. 4/4 PNG identyczne po powtórzeniu; obejrzano referencje oraz kompozyty z jasnym i ciemnym tłem. Geometria górnych szczytów nadal do poprawy. Nowa wersja jest lokalnym pilotem, poprzedni handoff nadal WAITING_UPLOAD, bez duplikatu. 66/658 DONE, 0 nowych DONE/generacji, 2/4 aktywne przekazania. Raport: docs/wallpapers/audit/2026-12-01/wiskitki-upper-louvers-pilot.json.


## 2026-12-01 — Mszczonów: izolacja żelaznego ogrodzenia przed rekonstrukcją gruntu

Mszczonów:BASE — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Zweryfikowany oryginał PNG/ZIP; dwa lokalne wycinki ogrodzenia w natywnej rejestracji. Dwie iteracje: silny spill magenta wewnątrz ROI 1288 → 0 (próg q>65), 15 665 pikseli częściowej alfy, 7 762 odzyskane względem twardego klucza, 1 511 336 pikseli poza ROI bez zmian. 6/6 PNG odczytane, 7/7 plików identycznych po powtórzeniu. Kompozyty z jasnym/ciemnym tłem obejrzane; drobne zielone obwódki i niepewne tylne ogrodzenie nadal wymagają korekty na rzeczywistym gruncie. Nie odtworzono gruntu, nie zamrożono kamery, nie zaliczono BASE. Następna czynność: miejscowa rekonstrukcja artystyczna gruntu z wykorzystaniem maski wykluczającej niebo i osobnej alfy ogrodzenia; bez powtórzenia tego samego testu. 66/658 DONE, 0 nowych DONE/generacji, 2/4 aktywne handoffy; lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/mszczonow-fence-matte.json.


## 2026-12-01 — Grodzisk: wydzielenie widocznego żywopłotu

Grodzisk:BASE pozostaje ACCEPT_FOR_REPAIR / REWORK / QUEUED. Zweryfikowany oryginał 1672×941, maska własności 26 033 piksele, pas niepewności 1 384 piksele, łącznie 27 417 do wykluczenia przy rekonstrukcji. Odtworzenie oryginału z maską i dopełnieniem identyczne; 6/6 plików powtarzalne. Obejrzano źródło, porównanie i fotografie obiektu. Nie odtworzono zasłoniętego muru ani gruntu, nie zatwierdzono alfy ani geometrii. Raport: docs/wallpapers/audit/2026-12-01/grodzisk-hedge-ownership.json; skrypt: scripts/wallpapers/pilot_grodzisk_hedge.py. Bez nowych handoffów i DONE; 66/658 DONE, 2/4 WAITING_UPLOAD.


## 2026-12-01 — Gliwice: pierwszy master radiostacji

`gliwice-radiostacja:BASE`: rzeczywisty nowy RGB 1672×941, pełna drewniana kratownica i stopy, ACCEPT_FOR_REPAIR / REWORK / QUEUED. Zweryfikowany oryginał i ZIP bez konwersji, SHA-256 i manifest zgodne; wąski górny margines, korekta skali/platform, rozdzielenie roślinności i maskowanie otworów kratownicy nadal wymagane. Nie zamrożono kamery, nie wyeksportowano warstw. Raport: docs/wallpapers/audit/2026-12-01/gliwice-first-master.json. 66/658 DONE, 0 BASE DONE, 3/4 WAITING_UPLOAD, lease zwolniony. Bez zmian runtime.


## 01.12.2026 — Gliwice: pilot maski azurowej kratownicy
wallpapers-20261201T1405Z-gliwice-lattice: v2 uwzglednia takze zamkniete przeswity bez rdzenia chroma. 115 osobnych obszarow klucza >=8 px poza najwiekszym, 33605 pikseli czesciowej alfy, 17027 pikseli usuwanych przez twardy klucz zachowuje niezerowa alfe. Silna magenta wg progu 40: 7526 -> 0; pozostaja subtelne czerwone/zielone krawedzie i niepewne polprzezroczyste fragmenty. Dwa kompozyty i porownanie obejrzane, 6/6 plikow identycznych w replay. Bez zmiany oryginalu, geometrii, runtime, nowych DONE ani handoffow; 3/4 nadal oczekuja. Status REWORK/QUEUED, lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/gliwice-lattice-matte.json.


## 2026-12-01 — Zabrze: pierwszy master wieży ciśnień
`zabrze-wieza-cisnien:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Nowy oryginalny RGB PNG 1672×941, ZIP z manifestem i pełnym odczytem bez konwersji. Charakterystyczna ceglana wieża z otwartymi prześwitami i przeszkloną windą rozpoznawalna; do miejscowej korekty dach, wysokość windy i górny łącznik, dolne kondygnacje, margines oraz nasadzenia. Kamera niezamrożona, brak finalnej alfy i odbioru BASE. 62/610 podstawowych DONE, 4/48 lokalnych DONE, 4/4 WAITING_UPLOAD, lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/zabrze-first-master.json. Bez zmian runtime.


## 01.12.2026 — Zabrze: pilot maski prześwitów
wallpapers-20261201T1602Z-zabrze-open-bays: miękka maska poprawia prześwity podpór i stalowej balustrady względem twardego klucza. 14 odrębnych komponentów rdzenia chroma >=8 px poza największym, 17 706 pikseli częściowej alfy, 10 592 pikseli usuwanych twardym kluczem zachowuje niezerową alfę. Silna magenta 5280 → 0 wg zdefiniowanego progu; 181 478 chronionych pikseli bez zmian. Dwa kompozyty obejrzane, subtelne przebarwienia nadal możliwe; 5 PNG i metrics odtworzone bajtowo identycznie. Master RGB zachowany; ACCEPT_FOR_REPAIR / REWORK / QUEUED. Następna praca: miejscowa korekta dachu, windy, górnego łącznika i cokołu, nie kolejne maskowanie tej samej wersji. Brak nowych transferów (4/4 WAITING_UPLOAD), generacji i DONE. Raport: docs/wallpapers/audit/2026-12-01/zabrze-open-bays-matte.json.


## 01.12.2026 — Gliwice: odwracalny pilot kadru
wallpapers-20261201T1655Z-gliwice-frame: wspólna translacja +24 px wybrana roboczo spośród 0/24/36 px. Margines silnego nie-chroma 21→45 px (jawny próg), 1 533 224 zachowanych pikseli RGB i RGBA identycznych po translacji; dolny pas gruntu 24 px odcięty, widoczne stopy masztu i lampy pozostają. +36 odłożone z powodu dolnego marginesu. Kompozyty jasny/ciemny obejrzane, 7/7 plików odtworzone bajtowo identycznie. Nadal potrzebny szerszy kadr z większym gruntem, korekty kratownicy, roślinność i spill. Oryginał pozostaje najlepszym masterem, brak nowego handoffu. ACCEPT_FOR_REPAIR / REWORK / QUEUED; 62/610 podstawowych DONE, 4/48 lokalnych DONE, BASE i QA 0/53, 4/4 WAITING_UPLOAD. Raport: docs/wallpapers/audit/2026-12-01/gliwice-reversible-frame.json.


## 2026-12-01 — zbiorcza paczka trzech oczekujących masterów

- Kolejka nadal 4/4; bez nowego PR dla aktywnych handoffów. Wiskitki (naprawa wież), Gliwice, Zabrze: 3/3 oryginalne ZIP zgodne z HANDOFF, 3/3 PNG zachowane bajt w bajt i sprawdzone po ponownym odczycie. Alternatywny ZIP `DriveDeck-20261201-pending-3.zip` (5 127 761 B), bez nowych identyfikatorów. Skierniewice zachowują poprzedni osobny handoff (brak lokalnych bajtów w tym przebiegu). Brak nowej oceny artystycznej/DONE; nie zmieniono agenta ani runtime. Raport: docs/wallpapers/audit/2026-12-01/pending-three-master-batch.json.


## 01.12.2026 — Zabrze: odrzucone dwie próby lokalnej rejestracji dachu
Dwa deterministyczne warianty zwężenia dachu (A/B), bez nowego ImageGen i bez nowych handoffów. Oba zachowują piksele poza ROI, lecz wyginają proste krawędzie okien i płaszczyzn dachu; odrzucone po oględzinach. Najlepszy oryginał RGB i WAITING_UPLOAD bez zmian. REWORK / HOLD dla tej metody; wznowienie po celowanej rekonstrukcji prostych połaci lub rejestracji płaszczyzn. 62/610 DONE, 4/48 lokalne, 0 BASE DONE, 0 pełnych QA, kolejka 4/4. [Raport](audit/2026-12-01/zabrze-roof-registration-trial.json).


## 01.12.2026 — Gliwice: rozdzielenie dwóch grup krzewów (pilot)
Na oryginalnym masterze `06ed5371…` wydzielono 3748 pikseli wnętrza krzewów i 2355 pikseli nierozstrzygniętego obrzeża/nakładania się roślin. Odtworzenie oryginału z trzech rozłącznych klas jest dokładne; 0 zmian poza maską, 8/8 plików powtarzalnych. Nie odtworzono zasłoniętego gruntu; maski nie są finalną alfą i nie przenosi się ich na zmienioną geometrię. Oryginał pozostaje najlepszym masterem; REWORK/QUEUED, 4/4 handoff, brak nowych PR pasujących do oczekujących masterów. Hiellego i dwie lokalne sceny: kanał odczytu zwraca pusty binarny content. Kolejny krok: rzeczywista rekonstrukcja tła po zmianie geometrii. Raport: docs/wallpapers/audit/2026-12-01/gliwice-shrub-ownership.json. 62/610 + 4/48 DONE, 0 nowych DONE. Bez zmian runtime, agenta i harmonogramu.


## 2026-12-01 — Hiellego v2 recovery / edit envelope
Odzyskano z Biblioteki oryginalny v2 Hiellego (2 955 266 B, SHA-256 zgodny z camera.json). Obejrzano źródło i referencję Onet; przygotowano lokalną rozłączną maskę zakresu edycji: 53 521 px donic, 34 309 px murku, 1 013 px niepewnego dalszego obszaru, 6 500 px bufora; 1 478 009 px poza diagnostycznym zakresem bez zmian, 8/8 identyczny replay. Archiwum split v4: trzy hashe zgodne i 0 różnic kompozytu na trzech tłach, lecz historyczny błąd wyposażenia pozostaje. V2 to odzyskane źródło geometrii, nie nowy zatwierdzony master. Następna czynność: izolowana rekonstrukcja artystyczna w obrębie maski po dostępności transportu; nie używać masek jako korzeni. 4/4 handoff, 0 nowych DONE i generacji. Raport: docs/wallpapers/audit/2026-12-01/hiellego-v2-recovered-edit-envelope.json.


## 01.12.2026 — odzyskanie kolejki po braku czterech paczek
Właściciel nie widzi czterech brakujących ZIP-ów. Przeszukano 74 dostępne pliki i mastery w ZIP po SHA-256: 0/4 oryginałów, brak odpowiadających PR intake. Anulowano wyłącznie niedostępne przekazania (CANCELLED; BLOCKED_INPUT, nie odrzucenie artystyczne). Skierniewice, Gliwice, Zabrze: TODO / REGENERATE_UNDELIVERED / QUEUED z zachowaną historią i nowym ID wymaganym przy generacji. Wiskitki: REWORK / REPAIR_EXISTING / QUEUED; zachowano rzeczywisty master v2 z PR #15, 1 924 944 B, SHA-256 b6c5a9a17f950fbb6d47bec26cd7e585200730ce9f4e8c0a3d58b1c6cbf6a720 (PNG i człon ZIP zgodne). Nie ponawiać importu v2; odtworzyć miejscową poprawkę albo odzyskać dokładny nowszy plik. 4 → 0 aktywnych handoffów, 66/658 DONE bez zmian, brak nowych generacji, BASE DONE i pełnego QA. Nie zmieniono agenta ani harmonogramu. Raport: docs/wallpapers/audit/2026-12-01/missing-handoff-recovery-44b6a5d.json.


## 01.12.2026 — Skierniewice: nowy master po niedostępnym handoffie
Niezależna generacja skierniewice-palac-prymasowski-20261201T2205Z-redelivery-v1; faktyczny plik PNG RGB 1672×941, 2406891 B, SHA-256 dc9630e0405ab1e8b6f5a5dc6423c1ca25400c22aefc3d1de03110ba91c1398c. Obejrzano oryginał oraz alternatywne fotografie. ACCEPT_FOR_REPAIR: rozpoznawalny pałac, właściwa kolorystyka i żelazny balkon, grunt i puste rabaty. Do naprawy: marginesy boczne (8/4 px), geometria dwukondygnacyjnego łącznika/pawilonu i kadr. ZIP DriveDeck-20261201T2205Z-skierniewice-redelivery.zip, 2279963 B, manifest, CRC i pełny odczyt oryginału PASS. Nowy handoff WAITING_UPLOAD, stary CANCELLED; lease zwolniony. 1/4 aktywnych przekazań, 66/658 DONE bez zmian, 0 nowych BASE DONE i pełnych QA. Nie zmieniono agenta ani harmonogramu. Raport: docs/wallpapers/audit/2026-12-01/skierniewice-redelivery-2205.json.


## 02.12.2026 — Wiskitki: odzyskana miejscowa korekta okien
Dwa ostrolukowe okna pod zegarem i okulusem przywrocone przez rejestracje fragmentow starszego rzeczywistego mastera v1 na zweryfikowanym v2 (PR #15). 4608 zmienionych pikseli, 1568744 bez zmian, 0 poza ROI; obejrzano referencje oraz przed/po i jasny/ciemny kompozyt diagnostyczny. 4/4 PNG odtworzone bajtowo. ACCEPT_FOR_REPAIR, RGB 1672x941, SHA-256 a2b81b9fe15e96a4ffb71d234981b2e699fa474d75f11213a831ffa63478fd7e. ZIP DriveDeck-20261201T2304Z-wiskitki-recovery.zip (1688262 B), manifest/CRC/pelny odczyt PASS, nowy WAITING_UPLOAD. Stare anulowane wpisy zachowane. Trzy wczesniejsze obrazy z niewlasciwymi obiektami odrzucono (ratusz Skierniewice, ratusz Gliwice, szyb Zabrze); wlasciwy Skierniewice redelivery oczekuje, Gliwice radiostacja i Zabrze wieza cisnien nadal TODO. 2/4 aktywne handoffy; 66/658 DONE bez zmian, 0 nowych BASE DONE i pelnych QA. Lease zwolniony. Raport: docs/wallpapers/audit/2026-12-01/wiskitki-registered-redelivery-2304.json.


## 02.12.2026 — Gliwice: odtworzony master radiostacji, Zabrze do niezależnego wznowienia
Nowy właściwy RGB master Gliwic 1672×941, ACCEPT_FOR_REPAIR, 1777164 B, SHA-256 527c9afc5262d6eafed56fb039960f9ad8f588ebad6cbd2077c7812319b0d7a8. ZIP DriveDeck-20261202T0001Z-gliwice-redelivery.zip (1591695 B) zweryfikowany z pełnym odczytem i manifestem. 3 powtórzenia masztu zamiast Zabrza odrzucono, nie przekazano; HOLD dla powtórzonej metody, świeży kontekst lub odzyskanie oryginału. 3/4 aktywne handoffy; istniejący ZIP Wiskitek ponownie zweryfikowany. 66/658 DONE, 43 REWORK, 548 TODO, 1 REVIEW, brak nowych BASE DONE i pełnych QA. Lease zwolniony. Raport: docs/wallpapers/audit/2026-12-02/industrial-redelivery-0001.json.


## 02.12.2026 — Gliwice: matte na odzyskanym masterze
Z nowego, rzeczywistego ZIP-a odczytano RGB 1672×941, SHA-256 527c9afc5262d6eafed56fb039960f9ad8f588ebad6cbd2077c7812319b0d7a8. Przezroczyste piksele: 1 221 223; częściowa alfa: 26 631. Silna magenta na widocznych pikselach: 7617 (hard key) → 0 (soft matte), 325 498 pikseli chronionych bez zmian. Pięć PNG odtworzono bajt w bajt. Obejrzano kompozyty i detale kratownicy. Pozostały słabsze obwódki, geometria i własność roślinności. Fixture lokalny, nie BASE DONE. Handoff bez zmian, 3/4 aktywne, brak nowych PR; Zabrze HOLD do zmiany metody. Raport: docs/wallpapers/audit/2026-12-02/gliwice-redelivery-matte.json.


## 02.12.2026 — Gliwice: wspólny szerszy kadr na odzyskanym masterze
Próby 1,00 / 0,94 / 0,90 na dokładnym oryginale i zweryfikowanej alfie. Wariant 0,94: margines anteny (alfa > 32) 12 → 68 px, bez obcięcia źródłowego kadru, 94 100 pikseli po bokach jawnie nieznanych. 6 PNG odtworzono bajt w bajt; porównanie obejrzane, brak zamrożenia kamery i produkcyjnego BASE. Następnie odtworzyć boczne pasy i zweryfikować geometrię. Handoff bez zmian, 3/4 aktywne, brak nowych PR. 66/658 DONE, w tym 0 nowych BASE/QA. Raport: docs/wallpapers/audit/2026-12-02/gliwice-wider-frame.json.


## 02.12.2026 — Zabrze: niezależna ponowna dostawa mastera
Po świeżej ocenie zdjęć ulicznych i lotniczego wygenerowano właściwą wieżę ciśnień z ceglaną podstawą, filarami, ciemnym wielobocznym dachem i szklaną windą. ACCEPT_FOR_REPAIR; korekta trzeciej kondygnacji, wysokości windy, dachu i kadru pozostaje. DriveDeck-20261202T0305Z-zabrze-redelivery.zip — 1 oryginał RGB 1672×941, pełny lokalny odczyt i CRC/SHA-256 PASS. 4/4 aktywne przekazania; 66/658 DONE, bez nowych BASE/QA. Raport: docs/wallpapers/audit/2026-12-02/zabrze-independent-redelivery.json.


## 02.12.2026 — Zabrze: matte otwartych przęseł na odtworzonym masterze
Z dokładnego ZIP-a odczytano RGB 1672×941, SHA-256 15973b75cc5ed04c1be38903b255439686a6672223f54ac0aba9df121e35c996. Lokalne miękkie wycięcie tła i korekta drobnych prześwitów kratownicy: silna magenta na widocznych pikselach 3022 (hard key) → 308 (pierwsza miękka próba) → 13 (lokalna korekta); 924600 pikseli przezroczystych, 10241 z częściową alfą, 132506 chronionych bez zmian. Pięć PNG odtworzono bajt w bajt. Obejrzano kompozyty przed/po i jasny/ciemny. Zachowano oryginał i geometrię; resztki obwódek, szklana winda, trzecia kondygnacja i podział warstw do dalszej naprawy. Fixture lokalny, nie BASE DONE. 4/4 aktywne handoffy; brak nowych PR, 66/658 DONE, bez nowych BASE/QA. Raport: docs/wallpapers/audit/2026-12-02/zabrze-redelivery-matte.json.


## 02.12.2026 — Zabrze: odwracalny podział szklanej windy i łączników
Na przypiętym masterze i zweryfikowanej wcześniejszej alfie wydzielono 84 305 widocznych pikseli zespołu windy i mostów; 16 561 pikseli styku pozostawiono jako niepewne, nie zgadywano optycznej przezroczystości. Ponowne złożenie identyczne RGBA, dzień/noc i 7/7 PNG odtworzonych bajt w bajt. Obejrzano źródło, trzy zdjęcia obiektu i maskę. Złożono też jedną paczkę z trzema oczekującymi oryginałami (Wiskitki, Gliwice, Zabrze), bez zmiany handoff_id i hashy, CRC PASS. Skierniewice pozostają w rejestrze, ale brak oryginału w bieżącym środowisku. 4/4 handoffy; brak nowych PR; 66/658 DONE, bez nowych BASE/QA. Fixture nieprodukcyjny, geometria i optyczne szkło wymagają dalszej pracy. Raport: docs/wallpapers/audit/2026-12-02/zabrze-glass-ownership.json.


## 02.12.2026 — Wiskitki: alfa odzyskanego mastera
Na dokładnym RGB z oczekującej paczki ponownie wyliczono alfę: zachowano oba naprawione ostrołuki i grunt. Pierwszy matte odtworzył wcześniejszą maskę bajt w bajt; lokalna korekta dzwonnicy, krzyży i latarni zmniejszyła umiarkowane pozostałości magenty 98 → 71, skorygowała zielony nadmiar w 638 pikselach; 5/5 PNG powtórzono bajt w bajt. Obejrzano źródło i kompozyty na jasnym/ciemnym tle; pozostały obwódki i geometria. Nie jest to produkcyjne BASE, nowe przekazania 0, 4/4 aktywne, brak nowych PR; 66/658 DONE. Raport: docs/wallpapers/audit/2026-12-02/wiskitki-recovery-matte.json.


## 02.12.2026 — pełny niezależny readback czterech masterów i odzyskanie kolejki
Odczytano pełne bajty kandydatów Hiellego, Wiskitek (starszy intake), Mszczonowa i Grodziska z przypiętego main 09487c4; 4/4 SHA-256 i rozmiar zgodne z receipts (8677104 bajtów). Odzyskano także dokładne starsze v2 Hiellego z biblioteki (hashlib PASS), bez deklarowania nowej korekty artystycznej. Trzy oczekujące mastery Wiskitki/Gliwice/Zabrze w zbiorczym ZIP mają poprawne CRC i SHA-256. Drugie przekazanie Skierniewic anulowano z powodu niedostępnych oryginalnych bajtów, bez odrzucenia historycznej oceny artystycznej; ponownie TODO. Aktywne przekazania 3/4; nowe DONE 0. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-02/native-candidate-readback.json).


## 02.12.2026 — Hiellego: alternatywny master po korekcie v2
Otworzono dokładny v2 oraz fotografię Onet. Nowa grafika RGB przywraca jasne pionowe podziały lewej elewacji, barierkę zamiast donic i muru oraz prawe puste misy nasadzeń; generator zmienił kadr i proporcje łącznika, więc to alternatywny master ACCEPT_FOR_REPAIR, nie lokalna korekta pikselowa. Oryginał w DriveDeck-20261202T0756Z-hiellego-v2-repair.zip (CRC, SHA-256, odczyt członka ZIP PASS); 4/4 aktywne przekazania. Nie zmieniono runtime, BASE DONE 0, pełne QA 0. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-02/hiellego-v2-corrective-alternate.json).

## 02.12.2026 — Hiellego v2: miękka alfa i lokalny despill
Z oryginału RGB SHA-256 f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6 wykonano roboczą maskę dwóch otworów nieba i kompozyty na jasnym/ciemnym tle. W paśmie krawędzi silna magenta 809 → 0, 6278 pikseli częściowej alfy, 59 pikseli lokalnej korekty przy roślinności, 5/5 plików PNG odtworzono bajtowo. Nie zmieniono geometrii; wyższy błąd rekonstrukcji chroma jest ceną despillu. Zachowano ACCEPT_FOR_REPAIR, 4/4 handoff, BASE DONE 0, brak nowego QA. Skrypt i raport zapisane; PNG robocze lokalne. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-02/hiellego-v2-repair-matte.json).

## 02.12.2026 — Hiellego: robocze pola nasadzeń i zbiorcze przekazanie 4 masterów
Na dokładnym RGB f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6 oznaczono cztery widoczne wnętrza prawych mis (9573 px, jedna ucięta prawą krawędzią); maska 2/2 identyczna bajtowo, obejrzane zbliżenie. To jedynie rejestracja widocznego gruntu dla alternatywnej kamery, bez zatwierdzenia korzeni/DEPTH. Fotografia Onet niedostępna w tym przebiegu, stary v2 zachowany jako wzorzec geometrii. Złożono cztery istniejące oryginały w DriveDeck-20261202T1003Z-four-pending-masters.zip (8668250 bajtów oryginałów, CRC i pełny odczyt SHA-256 PASS), te same handoff ID, 4/4 WAITING_UPLOAD. Bez nowych generacji, BASE DONE 0 i pełne QA 0. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-02/hiellego-v2-visible-wells.json).


## 02.12.2026 — Hiellego: odwracalna separacja rdzenia odległych koron
Na dokładnym RGB f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6 wydzielono 5776 px rdzenia odległych koron, 1882 px niepewnego obszaru i zachowano 1328901 widocznych px poza ROI. Ponowne złożenie zgodne pikselowo na dziennym i nocnym tle; 5/5 eksportów identycznych. Dwie maski diagnostyczne oraz skrypt zapisane poza runtime. Wymagane odtworzenie zasłoniętych elewacji i dalszych krawędzi, bez akceptacji BASE/DEPTH/TRUNKS; kamera niezamrożona, wybrana fotografia CDN niedostępna. Cztery aktywne przekazania bez nowych PR. assets-v1: 62 DONE / 40 REWORK / 507 TODO / 1 REVIEW, lokalne 4 DONE / 3 REWORK / 41 TODO; BASE 0/53 i QA 0/53. Raport: docs/wallpapers/audit/2026-12-02/hiellego-v2-foliage-ownership.json.



## 02.12.2026 — Hiellego: odzyskany podgląd referencyjny, bramka geometrii
Odczytano i obejrzano historyczny podgląd Onet oraz rzeczywisty starszy master v2 z GitHub. Orientacyjny stosunek wysokości pasa łącznika do rozpiętości: referencja 0,20, stary v2 0,15, nowy alternatywny 0,32; nowa wersja pomija wysoki tylny blok po prawej. Wybrano stary v2 jako źródło geometrii do miejscowej korekty wyposażenia, nowy pozostaje ACCEPT_FOR_REPAIR i wzorcem wyposażenia. Bez zamrożenia kamery, nowych generacji i nowych odbiorów. ZIP czterech oczekujących masterów CRC/SHA-256/dekodowanie PASS, 4/4 WAITING_UPLOAD, brak nowych otwartych PR. assets-v1 62/610 DONE. Raport: docs/wallpapers/audit/2026-12-02/hiellego-reference-geometry-gate.json.

## 02.12.2026 — Hiellego: ograniczenie obszaru miejscowej naprawy starszego v2
Pełny odczyt 2 955 266 B starszego v2 potwierdza SHA-256 zgodny z camera.json. Zarejestrowano maskę parapetu i donic: 97 163 px rdzenia, 6 215 px przejścia, 1 469 974 px poza obszarem chronione. Podgląd na wcześniej obejrzanym kompozycie i 4/4 powtarzalne eksporty maski; skrypt odrzuca błędne źródło. Nie usunięto jeszcze donic; następna praca to lokalna korekta artystyczna i normalizacja starej alfy (1 358 770 px częściowo przezroczystych). Bez nowych generacji, zmian runtime, transferów ani DONE. 4/4 przekazania oczekują. Raport: docs/wallpapers/audit/2026-12-02/hiellego-old-v2-repair-domain.json.

## 02.12.2026 — Hiellego: normalizacja alfy starszego v2
Na pełnych bajtach źródła v2 skorygowano 1 336 320 pikseli wnętrza do alfy 255. Piksele częściowo przezroczyste 1 358 770 → 22 450; niebo 214 196 pikseli bez zmian, wszystkie RGB bez zmian. Zachowano miękkie brzegi; zapisano dokładne zakresy pikseli, sprawdzono odtworzenie i obejrzano rzeczywiste kompozyty przed/po. Duży plik wynikowy PNG nie został utrwalony: maska i skrypt pozwalają odtworzyć pełny RGBA z przypiętego mastera. Nadal konieczna miejscowa korekta donic i parapetu oraz kontrola krawędzi. Bez nowego handoff, generacji lub DONE; 4/4 WAITING_UPLOAD. Raport: docs/wallpapers/audit/2026-12-02/hiellego-old-v2-alpha-normalization.json.


## 02.12.2026 — Hiellego: odzyskanie dzierżawy i pełny natywny eksport alfy
Wygasła dzierżawa korekty artystycznej (brak utrwalonego wyniku przy HEAD 2e0edd8 i brak otwartego PR). Odzyskano dokładne źródło 2 955 266 B, wykonano lokalny natywny replay poprzedniej poprawki 1 336 320 pikseli; pełny PNG RGBA 1672×941, 2 779 650 B, SHA-256 `4005ce96bb3076c4a4f64189e658ed945148d060b1ac41d1e12ed8fe5a257033`, 2/2 identyczne eksporty i pełny odczyt lokalny. Obejrzano jasny i ciemny kompozyt; geometria bez zmian, donice/parapet nadal do naprawy. PNG lokalny, nieopublikowany jako kandydat GitHub; istniejący skrypt/maska pozwalają odtworzyć wynik. Przywrócono REWORK/QUEUED, 62/610 DONE, 4/4 aktywne handoffy, brak nowych generacji i nowych odbiorów. Raport: docs/wallpapers/audit/2026-12-02/hiellego-old-v2-native-replay-recovery.json.

## 02.12.2026 — Hiellego: odrzucona korekta całego kadru
Rzeczywista generacja z odzyskanego źródła v2 zmieniła topologię łącznika (odwrócone rozmiary łuków, brak przeszklonej kondygnacji). Rejestracja SIFT: 30 par, 5 inlierów homografii, 2 transformacji podobieństwa; 1 236 808 / 1 236 830 chronionych pikseli RGB zmienionych. Nowy wynik odrzucony, wcześniejsze mastery zachowane. Metoda pełnokadrowej edycji HOLD; następna niezależna naprawa wg kolejki; brak nowego handoffu. 62/610 DONE, 4/4 aktywne przekazania. Raport: docs/wallpapers/audit/2026-12-02/hiellego-local-edit-registration-reject.json.

## 02.12.2026 — Żyrardów, kościół: odzyskany pełny master v1
Odczytano i zweryfikowano pełne źródło z GitHub, porównano rzeczywistą fotografię 2024. Wybrano rozpoznawalny v1 do dalszej naprawy. Odtworzono wcześniejszą korektę 456 431 pikseli wnętrza i usunięto 2 584 dokładnie czerwone piksele alfa 1–3; RGB bez zmian, 40 pikseli w górnym rzędzie nadal wymaga naprawy marginesu. Pełny roboczy RGBA w repo poza runtime, SHA-256 `241ad02677888d6cd325dea3836faae572519817b08e20652baf924147a0f325`. `ACCEPT_FOR_REPAIR`, 62/610 DONE, 4/4 aktywne przekazania bez nowego handoffu. Raport: docs/wallpapers/audit/2026-12-02/church-v1-recovery-edge-repair.json.


## 02.12.2026 — Żyrardów, kościół: zamknięcie próby mixed-edge
Pełny master v1 odczytano i zweryfikowano. Jedynie 5 częściowo przezroczystych pikseli spełniło kryteria mocnego czerwonego spill przy tle; próba 6 → 1, 0 zmian pikseli nieprzezroczystych. Kompozyty dzień/noc nie wykazały istotnej poprawy. Nie zastępujemy najlepszego mastera, HOLD metody, warunek wznowienia: lokalna rejestracja i margines wież lub udokumentowany alternatywny kadr. 62/610 DONE, 4/4 handoff, brak nowego PR. Raport: docs/wallpapers/audit/2026-12-02/church-v1-mixed-edge-gate.json.


## 02.12.2026 — Hiellego: miejscowy dawca barierki
Dwie próby rejestracji wyłącznie w masce starszego v2. Druga usuwa smugi pierwszej próby i zastępuje donice oraz parapet barierką; 103 377 zmienionych pikseli, 0 poza maską, alfa bez zmian. Widoczne szwy chodnika/krawężnika i niedopasowanie cokołu elewacji: kandydat roboczy, nie BASE DONE. Pełny PNG lokalny, skrypt i raport w repozytorium. 62/610 DONE, 4/4 handoff, 0 generacji. Raport: docs/wallpapers/audit/2026-12-02/hiellego-isolated-railing-donor.json.


## 2026-12-02 — wallpapers-20261202T2103Z-pkin-source-edge
- Field-batch v1 is a recognizable PKiN, full spire unlike frontal v1, usable as repair source, not a confirmed north park frame. Viewed all three native layers and archived day preview. Exact 3/3 manifest SHA-256 verified and full decode, 0 overlaps, 0 fully transparent ground pixels below y=800, 0 bottom-row gaps. Actual 756 bounded RGB edge corrections (70 magenta, 686 green), alpha unchanged, decoded roundtrip exact, dark crop before/after inspected; residual fringe and natural patina require semantic caution. Selected official photo failed retrieval; independently viewed supplementary park photos confirm fountain/trees and differing views. Missing basin, spire margin 13 px, unverified adjacent skyline, baked lawn: still REWORK.
- Full candidate, reversible RGB patch, actual before/after crop, staged full bytes readback: 698d6f940ebe8c59ff0beab07a64974fdd98517c. No production QA or new handoff, no runtime. Source-bound replay script provided (not run in Python in this environment). Hiellego prior donor bytes unavailable here; no duplicate warp or fifth handoff.
- Status: 62 DONE / 40 REWORK / 507 TODO / 1 REVIEW; BASE 0/49; QA 0/49; active_run released. docs/wallpapers/audit/2026-12-02/pkin-field-v1-edge.json

## 02.12.2026 — Hiellego: odzyskany fragment i lokalna naprawa bruku
Odzyskano 102 989 pikseli nieprzezroczystych z bezstratnego zarejestrowanego podglądu; 389 pikseli częściowej alfy pozostawiono z pierwotnego źródła. 6 030 pikseli bruku poprawiono w pierwszej próbie, bez zmian alfy i poza maską; druga próba mniej korzystna. Nadal widoczne szwy chodnika, cokołu i końca barierki. Lokalny kandydat, nie pełne BASE. 62/610 DONE, 4/4 handoff, zero generacji. Raport: docs/wallpapers/audit/2026-12-02/hiellego-curb-recovery.json.


## 2026-12-02T23:00:43Z — Hiellego: ograniczony szew chodnika

Lokalna korekta 1 576 pikseli po stronie wstawionego fragmentu zmniejszyła średni skok RGB pionowego szwu z 18,11 do 9,37; brak zmian alfy i pikseli poza maską. Druga próba poszerzyła ciemną plamę, odrzucono. Zachowano pierwszy wariant lokalny; dalsza korekta tonalna HOLD, potrzebne nowe wejście geometryczne. 62/610 DONE, 4/4 handoff, zero generacji. Raport: docs/wallpapers/audit/2026-12-02/hiellego-pavement-seam.json.

## 2026-12-03 — Hiellego: lokalna geometria krawężnika

Z istniejącego mastera odtworzono ciągłość krawężnika metodą geometryczną; wybrano wariant 1 (5965 pikseli, 0 zmian alfy i poza maską, 2/2 powtórzenia). Wariant 2 odłożono z powodu rozmycia. Pełny master lokalny, skrypt i maska w repo. Kraków/Sukiennice i Gdańsk/Żuraw: 6/6 istniejących warstw zgodnych z SHA-256 manifestów, podglądy i referencje obejrzane; zachować do ukierunkowanej naprawy. 62/610 DONE, 0/49 BASE/QA, 4/4 handoff bez zmian. Brak nowej generacji, finalnego audytu i nowej paczki. Raport: [docs/wallpapers/audit/2026-12-03/hiellego-curb-plane.json](docs/wallpapers/audit/2026-12-03/hiellego-curb-plane.json).


## 2026-12-03 — Hiellego: pozostałość donicy przy końcu barierki

Z odzyskanego źródła curb-plane (pełny SHA-256 zgodny) wykonano dwie lokalne rejestracje tekstury. Wybrano wariant 2: 1119 zmienionych pikseli, 0 zmian alfy i poza maską, 2/2 powtórzenia plus odtworzenie z wycinka. Wyraźny pionowy relikt donicy zmniejszony, pozostaje ciemna smuga i problem cokołu. Czerwone piksele krawędzi (392, alfa 1–4) nie wymagają kolejnej korekty. Master lokalny, skrypt i maska w repo. 4/4 handoff bez zmian, brak nowych PR; 62/610 DONE, 0/49 BASE/QA. Następna niezależna scena zamiast ponownej korekty bruku. Raport: docs/wallpapers/audit/2026-12-03/hiellego-railing-endpoint.json.


## 2026-12-03 — Kraków i Gdańsk: niezależna naprawa RGB krawędzi architektury

Odzyskano 6/6 istniejących warstw (pełne rozmiary i SHA-256), poprawiono 599 pikseli Sukiennic i 178 pikseli Żurawia bez zmiany alfy. Dwa pełne PNG kandydackie, dwa porównania rzeczywistych kompozytów na jasnym/ciemnym tle i dwie odwracalne poprawki; 6/6 pełny readback z rewizji staging. ACCEPT_FOR_REPAIR, nadal REWORK, niewielka poprawa techniczna, nie finalna geometria. Kraków: pawilony, arkady i kadr; Gdańsk: drewniany mechanizm i prawa pierzeja. 4/4 handoff, brak nowych PR; 62/610 DONE, 0/49 BASE/QA. Bez generacji, zmian runtime i pełnego audytu produkcyjnego. Raport: docs/wallpapers/audit/2026-12-03/krakow-gdansk-field-v1-edge.json.


## 2026-12-03 — Wrocław i Poznań: selektywna naprawa RGB krawędzi

Odzyskano i zweryfikowano 6/6 źródłowych warstw RGBA; poprawiono 635 pikseli Wrocławia i 597 Poznania bez zmiany alfy ani geometrii. Dwa kompletne PNG architektury, dwa rzeczywiste porównania jasne/ciemne oraz dwie odwracalne listy korekt; pełny odczyt staging 6/6. ACCEPT_FOR_REPAIR, nadal REWORK. Wrocław: szczyty i proporcje skrzydła; Poznań: pośrednia wieżyczka, schody i rytm loggii. Nie powtarzać chroma-only; potrzebna lokalna korekta artystyczna. 4/4 handoff, brak otwartych PR, cztery próby odczytu zapisanych blobów 404, wcześniejsze dostawy nieanulowane. 62/610 DONE, 0/49 BASE/QA. Bez generacji i zmian runtime. Końcowy audyt oraz optymalizacja PNG pozostają niewykonane. Raport: docs/wallpapers/audit/2026-12-03/wroclaw-poznan-registered-edge.json.



## 2026-12-03 — Hiellego: odzyskany master endpoint-v2 do importu

Odzyskano rzeczywisty lokalny PNG 1672×941 RGBA (2 837 910 B, SHA-256 zgodny z wcześniejszym wybranym kandydatem). ZIP z jednym niezmienionym oryginałem i manifestem, pełny odczyt/CRC/identyczność bajtów PASS. Stary niedostępny w obecnym środowisku handoff RGB Hiellego zastąpiono nowym identyfikatorem; historyczna akceptacja pozostaje, bez twierdzenia o zawartości telefonu. ACCEPT_FOR_REPAIR, 4/4 aktywne przekazania, 0 nowych generacji, 62/610 DONE, 0/49 BASE/QA. Bez zmian runtime, agenta i harmonogramu; oczekuje na receipt oraz produkcyjny audyt. Raport: docs/wallpapers/audit/2026-12-03/hiellego-endpoint-redelivery.json.


## 2026-12-03 — Łódź i Katowice: odzyskanie i selekcja materiałów do naprawy

Pełny odczyt 6/6 istniejących warstw z przypiętego main, 4635781 B, zgodność SHA-256 z manifestami i nagłówki 1672×941 RGBA8. Obejrzano istniejące podglądy i przypięte fotografie. ACCEPT_FOR_REPAIR dla obu zestawów, bez nowej grafiki, kompozytu, audytu produkcyjnego lub DONE. Łódź: kanał wody, balustrady i prawa bryła albo udokumentowany alternatywny kadr; Katowice: cylinder dachu, podpory i tarasy. Zachowane oryginały, konkretne dalsze działania w iteration. 4/4 handoff, bez nowych PR i zmian runtime. Raport: docs/wallpapers/audit/2026-12-03/lodz-katowice-source-review.json.


## 2026-12-03 09:04Z — korekta bramki referencyjnej Łódź/Katowice

Spodek: rzeczywisty świetlik centralny jest małą wystającą kopułą; poprzednie zalecenie usunięcia rzekomo fikcyjnego cylindra zastąpiono korektą kształtu i widoczności zależną od udokumentowanego kadru. Łódź: potwierdzone suche sektory placu, ale nie zgodność aktualnego kadru i wieży; brak zwolnienia z warstwy wody. Oba istniejące podglądy i nowe fotografie obejrzane; ACCEPT_FOR_REPAIR, bez nowych pikseli, DONE, kompozytów czy generacji. 4/4 handoff, brak PR, brak zmiany runtime. Raport: docs/wallpapers/audit/2026-12-03/lodz-katowice-alternate-reference-gate.json.


## 2026-12-03 — Gdynia: odzyskanie roli wody; Szczecin: weryfikacja fontanny

Gdynia: rzeczywiste 3/3 pełne SHA-256, CRC/Adler i dekodowanie RGBA8. Istniejąca warstwa near jest wyłącznie widoczną wodą portu (190 026 pikseli); bezstratnie zarejestrowano ją jako osobny kandydat `water.png`, 0 nakładających się pikseli, 0 luk dolnego planu, identyczne pełne złożenie przed/po w pamięci. Olinowanie i kamera nadal wymagają korekty. Szczecin: rzeczywiste zdjęcia potwierdzają fontannę z bocznymi figurami i niezgodność obecnej niszy, basenu oraz kolumn; alternatywny kadr uliczny bez Odry nie oznacza braku wody. Obie sceny REWORK/ACCEPT_FOR_REPAIR. Bez końcowego audytu, nowego rysunku, generacji, DONE lub zmian runtime. 4/4 handoff, brak PR. Raport: docs/wallpapers/audit/2026-12-03/gdynia-water-role-szczecin-reference.json.


## 2026-12-03 — Szczecin: miejscowa naprawa kolumnad

Odzyskano pełny źródłowy PNG RGBA 1672×941 (SHA-256 zgodny z manifestem, CRC/Adler i pełne dekodowanie). Miejscowa korekta RGB w otworach dwóch pawilonów: 733 zmienione piksele, silne różowe/fioletowe zafarby 310 → 0 w zdefiniowanych domenach, alfa i piksele poza domeną bez zmian. Zachowano oryginał, odwracalną poprawkę i rzeczywiste kadry przed/po na jasnym i ciemnym tle. Pozostałe niebieskawe krawędzie oraz geometria fontanny, basenu i latarni wymagają nowego wejścia. ACCEPT_FOR_REPAIR; brak nowego BASE DONE, pełnego QA, generacji lub zmiany runtime. Cztery handoffy bez zmian. Raport: docs/wallpapers/audit/2026-12-03/szczecin-aperture-matte-pilot.json.


## 2026-12-03 — Bieszczady: bramka podłoża pod sezonową roślinnością

Pełny odczyt 3/3 istniejących PNG RGBA8 (1672×941, SHA-256 zgodny z manifestem, pełny DEFLATE/Adler). Wszystkie 174 370 pikseli flora_front są nieprzezroczyste i nie mają pod spodem żadnego piksela terrain_near ani terrain_far; 0 pikseli podpartych. To nie jest poprawna niezależna warstwa sezonowa. Zachowano roślinność i maskę jako domenę rekonstrukcji, nie dodano sztucznego podłoża. Kadr połoniny nadal wymaga artystycznej korekty; pełny RGB master niedostępny w tym przebiegu (RPC), bez odrzucenia z powodu transportu. REWORK/HOLD do nowego rzeczywistego podłoża i kadru, bez powtarzania pomiaru. Brak nowego PNG, generacji, DONE i zmian runtime; 4/4 handoff bez zmian. Raport: docs/wallpapers/audit/2026-12-03/bieszczady-ground-support-gate.json.


## 2026-12-03 — Bałtyk: odzyskany oryginalny RGB i alternatywa kadru

Odczyt pełnego RGB 1672×941 (1 837 307 B, SHA-256 zgodny z manifestem, obliczony w JS), obejrzany oryginał oraz istniejący kompozyt. Zdjęcie MiVic z 07.06.2007, CC BY 3.0, potwierdza rzeczywisty niższy widok z wydmy z morzem po lewej i plażą w środku; nie jest to identyczna geometria. Zachować master jako ACCEPT_FOR_REPAIR, bez zamrożenia kamery; naprawić własność przyboju na źródłowym RGB oraz odtworzyć ciągły piasek pod trawami. Nie powtarzać wcześniejszego pomiaru schodków. Tatry: obejrzany podgląd, pełny RGB nadal niedostępny (RPC), bez zmiany decyzji. Brak nowych grafik, DONE, handoffów i zmian runtime. Raport: docs/wallpapers/audit/2026-12-03/baltyk-original-alternative-reference.json.


## 2026-12-03 — Kaszuby: częściowa naprawa przypisania brzegu do warstw

Przeniesiono 115 połączonych pikseli zielonego cypla z water do terrain_far, bez zmiany widocznego RGBA, alfy kompozytu lub nakładania. Trzy warstwy źródłowe i trzy nowe PNG przeszły pełne porównanie SHA-256 w konektorze; obejrzano rzeczywisty wycinek przed/po. ACCEPT_FOR_REPAIR / REWORK; geometria kadru, pozostałe schodki linii brzegowej i roślinność sezonowa nadal otwarte. Brak optymalizacji/audytu Python, brak nowego DONE, 4/4 aktywne handoffy bez zmian. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-03/kaszuby-bank-core-pilot.json).

## 2026-12-03 — Tatry: robocza maska widocznej wody

Odczytano i zweryfikowano pełne trzy warstwy RGBA 1672×941 (SHA-256, CRC, dekodowanie). Wyeksportowano odwracalną maskę 415 372 pikseli istniejącej tafli, 0 pikseli nakładania na ląd lub poza wodą. Obejrzano faktyczny kompozyt przed/po nałożeniu maski. Maska nie koryguje jeszcze prostej linii brzegu, geometrii masywu i roślinności; pełny RGB nadal niedostępny (RPC). Zachować v1 jako materiał do naprawy, nie zmieniać runtime i nie powtarzać ekstrakcji bez zmiany geometrii. REWORK / ACCEPT_FOR_REPAIR; 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 handoffy. Brak nowej generacji, audytu/optimize Python i końcowego QA. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-03/tatry-water-footprint-pilot.json).

## 2026-12-03 — Jura: odzyskany oryginal i czesciowa korekta roli muru

Odzyskano pelny RGB 1672 x 941 (3 068 983 B, SHA-256 zgodny z v1), obejrzano rzeczywisty master i fotografie niskich kadrow Ogrodzienca. Trzy warstwy zrodlowe zweryfikowano SHA-256, CRC, Adler i dekodowaniem. Przeniesiono 2333 nieprzesloniete piksele murowanego fragmentu z terrain_far do architecture, bez zmian widocznego kompozytu, bez nakladania warstw i bez zmian alfy poza wyznaczonym obszarem. Obejrzano wycinek przed/po; trzy nowe PNG przeszly pelny odczyt z rewizji etapowej. ACCEPT_FOR_REPAIR / REWORK; to czesciowa korekta, pozostaje geometria wiezy i sasiednich murow, rzeczywiste granice skala/mur, sezonowa zielen, natywny audit i optymalizacja. Nie zmieniano runtime ani HANDOFF (4/4). 62/610 DONE, 0/49 BASE, 0/49 QA, 0 nowych generacji. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-03/jura-masonry-core-pilot.json).


## 2026-12-03 — Mazury: odzyskany oryginal i czesciowa korekta widm trzcin

Odzyskano pelny RGB 1672 x 941 (2 216 197 B, zgodny SHA-256), 5 plikow warstw/maski zgodnych z manifestem; 4 warstwy zdekodowane z kontrola CRC/Adler. Pilot z rzeczywistej tekstury wody z tego samego kadru: 146761 zmienionych pikseli RGB, 121367 pod nieprzezroczystymi trzcinami, 25394 poza nimi, 0 zmian alfa. Obejrzano wycinek przed/po z trzcinami i bez; jasne obwodki ograniczone, ciemne widma pozostaja. Zachowano oryginalny master i warstwy, pilot odwracalny; nie jest czysta tafla ani gotowy BASE. Dwa nowe PNG pelny staged readback SHA-256 PASS. Nastepnie szersza spojna maska i rekonstrukcja podloza pod trzciny. Brak natywnego Python audit/optimize i pelnego QA; 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 handoffy, 0 generacji. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-03/mazury-water-reed-donor-pilot.json).


## 2026-12-03 — Roztocze: czesciowa korekta przeswitow balustrad

Odczytano i zdekodowano 4 rzeczywiste warstwy RGBA 1672 x 941 z kontrola CRC/Adler, 3 warstwy i podglad zgodne SHA-256. Obejrzano oryginalny podglad, izolowana architekture i rzeczywista fotografie Stawow Echo. W pamieci przeniesiono 10619 nieprzezroczystych pikseli z architektury do wlasciwych warstw: 10382 piasku, 237 wody; 0 roznic RGB pelnych kompozytow na jasnym i ciemnym tle, 0 zmian poza maska, 0 nowych nakladan w naprawianych pikselach. Obejrzano powiekszone porownanie przed/po; pozostaja pasma przy krawedziach. Zapisano odtwarzalna maske i przepis naprawy, nie nowe PNG. Pelny master RGB i natywny audit/optimize/hashlib nadal BLOCKED_INPUT. REWORK / QUEUED, nie zamrozono kadru; 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 handoffy, 0 generacji. [Raport i przepis](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-03/roztocze-railing-ownership-replay.json).


## 2026-12-03 — Torun: odzysk obu oryginalow i wybor materialu naprawczego

Odczytano pelne dwa historyczne JPEG 2752 x 1536 (1 445 694 B i 856 219 B, razem 2 301 913 B), SHA-256 obu zgodne, SOF i EOI sprawdzone; po raz pierwszy w tym cyklu obejrzano rowniez attempt1, niedostepny w audycie 28.11. Obejrzano przypieta fotografie i drugi rzeczywisty kadr SW. Attempt1 ma ucieta wieze i niepoprawne wklesle skrzydla; attempt2 zachowuje pelna wieze, detal cegly i narozna wiezyczke, ale nie potwierdzono jego kadru, ma brak kontekstu rynku i utrwalone ostre cienie. Zachowano attempt2 jako preferowane zrodlo naprawcze/donor, nie zaakceptowany master, attempt1 jako wtorny donor. REWORK/HOLD do dostepu do natywnych bajtow i rejestrowanej korekty artystycznej; bez kolejnej identycznej oceny lub chroma-only. 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 handoffy; zero nowych generacji, eksportow i zmian pikseli. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-03/torun-two-originals-recovery.json).


## 2026-12-04 — Roztocze: odzysk pełnego RGB i kompletna weryfikacja źródeł

Odzyskano i obejrzano rzeczywisty master RGB 1672 × 941, 2 888 795 B, oraz potwierdzono SHA-256 wszystkich sześciu źródeł (łącznie 5 860 273 B); nowo zweryfikowane master i terrain_far. Rzeczywista fotografia Stawów Echo potwierdza motyw kładki, piasku i wody, ale wymagane są korekty asymetrii zejścia, linii brzegu, łąki i krawędzi lasu. ACCEPT_FOR_REPAIR / REWORK; próba rozszerzenia korekty apertur przerwana błędem RPC, nie potwierdzono nowych pikseli. Zachowano wcześniejszy przepis przeniesienia 10 619 pikseli; natywny audit, eksport i pełny readback pozostają otwarte. 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 handoffy bez zmian. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/roztocze-full-source-recovery.json).


## 2026-12-04 — pierwsze cztery mastery Termux: niezalezny pelny readback z main

Bydgoszcz, Rzeszow, Lublin i Bialystok: pelne 4/4 PNG (9512335 B), SHA-256 i rozmiar zgodne z HANDOFF oraz receipt, Git blob zgodny, IHDR 1672 x 941. Wczesniejsze dowody dotyczyly telefonu i lokalnego ZIP; teraz niezaleznie odczytano wszystkie bajty z przypietego main. Zachowano ACCEPT_FOR_REPAIR i plany korekt, bez nowej oceny artystycznej, zmiany pikseli, odbioru BASE lub finalnego QA. 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 aktywne przekazania. Natywny DNS/Python pozostaje niedostepny; brak nowych paczek. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/first-four-main-master-readback.json).


## 2026-12-04 — Olsztyn, Opole, Kielce, Radom: pelny niezalezny readback intake

12/12 plikow (4 mastery RGB 1672 x 941, 4 intake.json i 4 review.jpg), 9923547 B; pelny SHA-256 i rozmiar zgodne z receipt oraz rejestrem masterow. Obejrzano cztery zweryfikowane podglady. Zachowano ACCEPT_FOR_REPAIR i plany korekt, bez nowej oceny referencyjnej, zmiany pikseli lub BASE DONE. 62/610 DONE, 0/49 BASE, 0/49 QA, 4/4 aktywne przekazania. Nie ma nowych PR ani galezi dla oczekujacych hashy; dwa proby odczytu blobow Wiskitki i Hiellego 404. Brak natywnego transportu Python; brak nowych paczek. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/four-intake-package-readback.json).

## 4.12.2026 — local agent v5 verified-download cleanup

Owner requested removal of downloaded files after successful import. 15 cleanup helper tests PASS (mocked API); exact tested block hash recorded. Retain original private working data, receipts, unknown/unverified downloads, whole partially failed ZIP. Verified candidate on current main or expected open PR, full byte comparison, file identity before deletion. Existing v4 importer and extended queue support unchanged. No new generation, QA, upload, deletion on phone, DONE or runtime change. Phone install pending; hourly schedule unchanged.


## 2026-12-04 — odbiór czterech oczekujących masterów Termux

PR #21 Hiellego, #18 Wiskitki, #19 Gliwice, #20 Zabrze: 12/12 pełnych plików zgodnych z SHA-256 i rozmiarem receipt, 4/4 masterów (8358365 B), REF/camera bez zmian, obejrzane podglądy i referencje. ACCEPT_FOR_REPAIR, wszystkie cztery BASE pozostają REWORK; limit handoff 4 → 0. Żadnego nowego DONE, generacji lub naprawy pikselowej. Pełny eksport i audyt nadal wymagane. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/four-pending-intake-reconciliation.json).

## 2026-12-04 — Hiellego: zarejestrowana korekta górnego pasa muru

Dokładny master endpoint-v2 z main i starszy v2: SHA-256 obu źródeł zgodne, 183677/183677 próbek RGB w niezmienionej architekturze identycznych. Pierwszą szerszą próbę odłożono z powodu ciemnego śladu starego parapetu. Węższa poprawka obejmuje 1279 pikseli, bez zmiany alfy i bez zmian poza maską; obejrzano porównanie i referencje. Zapisano rzeczywisty crop 500 × 160, porównanie i skrypt dokładnego odtworzenia. Pełny master pozostaje poprzedni; pełny eksport przez konektor nie powiódł się (h2), DNS natywny niedostępny, brak końcowego kompozytu i audytu. REWORK/QUEUED, ACCEPT_FOR_REPAIR, 62/610 DONE, 66/658 z lokalnymi, BASE 0/49, handoff 0/4. Bez nowych generacji i zmian runtime. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/hiellego-upper-masonry-donor.json).


## 2026-12-04 — Bałtyk: natywna naprawa własności przyboju

Odzyskano z biblioteki dokładny oryginał RGB 1672×941 (SHA-256 zgodny). Na podstawie rzeczywistej granicy barw, a nie wygładzania starej maski, zmieniono przypisanie 7 657 pikseli (6 869 dodanych do wody, 788 odjętych). Skoki granicy ≥8 px w kolumnach: 16→3, max 25→12; w wierszach 15→0. Bez nakładania i luk w podziale, bez zmian widocznego RGB; 5/5 plików odtworzonych bajt w bajt. Zapisano dokładną maskę diagnostyczną i skrypt replay, pełne warstwy i kompozyty tylko lokalnie. ACCEPT_FOR_REPAIR / REWORK / QUEUED; pozostaje horyzont i spill, mokry piasek/piana, trawy, geometria i produkcyjny audyt. Bez nowego DONE, generacji lub handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/baltyk-native-shore-ownership.json).


## 2026-12-04 — Bałtyk: miękka alfa horyzontu otwartego morza

Na dokładnym RGB i poprzedniej masce przyboju odtworzono 2 040 półprzezroczystych pikseli horyzontu; 682 dodano do domeny wody. W obu kompozytach diagnostycznych liczba pikseli z magentowym zafarbem w wybranym ROI 678→0, bez zmian poza nim i bez nakładania warstw. Próbę przypisania dodatkowych 441 pikseli odrzucono po obejrzeniu nakładki (obejmowała las). Osiem plików odtworzono bajt w bajt. Zapisano maskę i skrypt replay; pełne warstwy lokalne. ACCEPT_FOR_REPAIR / REWORK / QUEUED; pozostał brzeg przy lesie, piana i mokry piasek, trawy, pełne QA. Zero nowych DONE/generacji/handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/baltyk-horizon-soft-matte.json).


## 2026-12-04 — Bałtyk: miękka alfa krawędzi lasu

Na dokładnym RGB i poprzednim replay przyboju/horyzontu wykonano dwie próby. Preferowana v2: 1 204 piksele RGB/alfa zmienione, 269 odzyskanych częściowo widocznych pikseli; magentowy zafarb 907→120 w obu kompozytach diagnostycznych. Poprzedni rzeczywisty kompozyt dzienny poza maską bez zmian, warstwa wody identyczna SHA-256, 8/8 plików replay identycznych. Zachowano oryginał. ACCEPT_FOR_REPAIR / REWORK / QUEUED; pozostały zamknięte prześwity gałęzi i daleki brzeg, piana/mokry piasek, trawy, produkcyjne QA. Bez nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/baltyk-forest-edge-matte.json).


## 2026-12-04 — Bałtyk: daleki brzeg, miękka alfa i przypisanie wody

Na odzyskanym dokładnym RGB i sześciu odtworzonych plikach poprzedniego replay wykonano dwie próby śledzenia sylwetki i suchego brzegu. Preferowana v2: 340 pikseli RGB/alfa zmienionych, 164 odzyskane piksele krawędzi, 505 pikseli lasu/piasku usuniętych z domeny wody bez zmiany ich kompozytu, 6 pikseli dodanych do wody. Magentowy zafarb 136→2 na obu tłach diagnostycznych; brak zmian poza maską, nakładania warstw; 10/10 plików replay identycznych. Dwie maski i skrypt zachowane, pełne warstwy lokalne. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Pozostały drobne resztki zafarbu, piana/mokry piasek, trawy, komplet warstw i produkcyjny audyt. Bez nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/baltyk-distant-shore-matte.json).


## 2026-12-04 — Bałtyk: rdzeń piany i mokrego piasku

Na dokładnym RGB i wcześniejszym kompozycie dziennym wykonano dwie próby separacji materiałów. Wybrana v2: 5 683 piksele piany, 10 875 pikseli mokrego piasku, brak nakładania. Złożenie z pianą identyczne bajtowo z poprzednim kompozytem, zmiany tylko w odpowiednich maskach; 9/9 lokalnych plików powtarzalnych. Wersja bez piany pozostawia resztki grzbietów fal, test mokrości ma ostre krawędzie i zakończenie x780. To rdzenie masek, nie finalna warstwa. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Bez nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/baltyk-foam-wet-sand-core.json).


## 2026-12-04 — Bałtyk: miękkie przejście mokrego piasku (pilot v2)

Odtworzono dokładnie poprzedni rdzeń i test twardej maski, korzystając z oryginalnego RGB i przypiętego kompozytu. Dwie próby: przestrzenne zmiękczenie oraz modulacja kontrastem źródła. V2: 15 914 pikseli maski, 15 640 półtonów; skoki wewnętrzne >=128/255 na sąsiadach lądu 1728 → 0, maksimum na ostatnich sześciu kolumnach 255 → 5, bez ingerencji w wodę i poza domenę. Obejrzano porównanie i pełny kompozyt, 8/8 PNG powtarzalne. Zachowano oryginał oraz skrypt odtwarzający; maska i podglądy pozostają lokalne. ACCEPT_FOR_REPAIR / REWORK / QUEUED; nie jest to finalny materiał, relighting ani nowy BASE. Kolejny przebieg: niezależny TODO lub rzeczywisty donor artystyczny Hiellego, bez powtarzania tego samego progu. Brak nowych DONE, generacji i przekazań. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/baltyk-wet-sand-soft-transition.json).


## 2026-12-04 — Wiskitki: konserwatywny rdzeń dwóch górnych żaluzji

Pełne RGB 1672×941, a2b81b9fe15e… zweryfikowane i rozkodowane z przypiętego main. Oględziny rzeczywistych zdjęć i dwóch wariantów nakładki: v1 1253 piksele (557+696) izoluje ciemne wnętrza; v2 1409 pikseli obejmuje fragment parapetu, odrzucony. Maska techniczna do celowanej naprawy, RGB bez zmian, REWORK/QUEUED; żaden BASE/QA DONE. Skierniewice: dwie poprzednie kopie niedostępne w GitHub (404), brak odnalezionego oryginału, bez nowej rezerwacji. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/wiskitki-upper-louver-domain.json).


## 2026-12-04 — Wiskitki: miejscowa korekta barwy dwóch górnych żaluzji

Na przypiętym RGB a2b81b9fe15e… obejrzano rzeczywiste zdjęcia i powiększenia przed/v1/v2. Zmieniono 1253 piksele (557+696) na stonowaną czerwonobrązową barwę, zachowując istniejące poziome lamele i całe obramowanie; poza maską 0 zmian. V2 zbyt nasycona. Zapisano odwracalny patch RGBA 440×81 w (903,221) i skrypt z pełnymi odciskami RGB; natywny replay na rzeczywistym maskowanym RGB i kontrola PNG/hashlib PASS. Nie jest to pełny master ani BASE DONE. Nadal potrzebne szczyty wież, nasadzenia i warstwy. Skierniewice: obejrzano przypięte zdjęcie, brak bezpiecznej ścieżki nowej generacji/odbioru w tym przebiegu. 62/610 DONE, 66/658 łącznie, 0 nowych handoffów. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/wiskitki-louver-tone.json).


## 2026-12-04 — PR #22: kontrola czterech odzyskanych masterów w runtime

Nowy otwarty PR #22 (`3e9b36c`) rozszerza indeks z 18 do 33 ID scen, nie jest intake. Niezależny pełny odczyt 4 WebP Bydgoszcz/Lublin/Rzeszów/Białystok (1 369 036 B): 4/4 SHA-256, rozmiar, RIFF i VP8X 1672×941 zgodne; obejrzano rzeczywiste obrazy oraz zrekonstruowane bezstratne płaszczyzny ALPH (filtr 0). Magenta przechowywana w RGB nie oznacza nieprzezroczystego nieba: w Rzeszowie i Białymstoku duży obszar nieba w płaszczyźnie alfa jest czarny. Lublin nadal bez marginesu nad zwieńczeniem; Bydgoszcz/Lublin mają podejrzane kolorowe obwódki RGB, widoczność wymaga natywnego kompozytu. Cztery ścieżki i SHA-256 masterów z indeksu zgodne z HANDOFF. Nie zmieniono grafiki, runtime, PR ani statusów; brak nowej oceny artystycznej z fotografią, końcowego QA i nowej generacji. BASE REWORK, 62/610 DONE, 66/658 łącznie, 0/4 aktywnych handoffów. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/runtime-pr22-four-returned-masters.json).


## 2026-12-04 — PR #22: pochodzenie i QA trzech dalszych scen

Bielsko-Biała, Kielce, Opole: 3/3 WebP (746 622 B) i 3/3 oryginalne mastery PNG (6 771 169 B) pełny SHA-256 zgodny z indeksem przypiętego PR. Obejrzano RGB runtime i rzeczywiste płaszczyzny ALPH oraz fotografie referencyjne. Opole: brak tarczy zegara i odmienna bryła górnej kondygnacji, margines około 6 px; Kielce: rytm okien/loggia i prześwity latarni, margines około 11 px; Bielsko: pięcioosiowa kompozycja frontu i nisza rzeźbiarska, margines około 24 px. Zachowano wszystkie trzy jako ACCEPT_FOR_REPAIR / REWORK. Bez pełnego kompozytu, bez nowej generacji, naprawy i DONE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-04/runtime-pr22-source-provenance-three.json).


## 2026-12-04 — PR #22: Mszczonów i Grodzisk, weryfikacja dwóch lokalnych źródeł

Odczyt pełnych PNG (3 542 338 B) z main i WebP (294 644 B) z przypiętego PR; 4/4 SHA-256 zgodne z indeksem, 1672×941. Obejrzano prezentacje RGB i rzeczywiste płaszczyzny ALPH oraz fotografie alternatywne. Mszczonów: para wysokich okien i ślepe nisze, margines iglicy, nasadzenia; Grodzisk: górna kondygnacja wieży, prostokątne żaluzje, krzyż na szczycie i kontekst nasadzeń. ACCEPT_FOR_REPAIR zachowane. Brak natywnego pełnego renderu oryginału, nowych korekt i finalnego QA. PR otwarty, brak nowych handoff i DONE. Raport: docs/wallpapers/audit/2026-12-04/runtime-pr22-local-churches-source-gate.json.


## 2026-12-04 — Skierniewice: ponowne przekazanie na prośbę właściciela

Dwa wcześniejsze oryginały niedostępne w lokalnych archiwach i odczycie plików; oba Git blob 404. Nowy niezależny master Pałacu Prymasowskiego (nie ratusz), RGB 1672×941, 2 444 747 B, SHA-256 dbe0e05e33b77a33f680df7d6e700b0d73d1437f3b660a68605dccbc17845bfd. Oględziny referencji i mastera: ACCEPT_FOR_REPAIR; do korekty centralny tympanon, rytm okien, balkon, proporcje pawilonu i marginesy. Oryginał bez konwersji w ZIP DriveDeck-20261204T2101Z-skierniewice-replacement.zip; manifest, CRC i pełne bajty zgodne. Handoff WAITING_UPLOAD, lease zwolniony, BASE REWORK. Bez finalnej alfy/kompozytu, bez nowego DONE, bez zmian runtime/agenta. Raport: docs/wallpapers/audit/2026-12-04/skierniewice-requested-replacement.json.


## 2026-12-04 — PR #22: Gliwice i Zabrze, niezależne QA źródła i alfy

Pełny odczyt 2 oryginalnych PNG (3 832 966 B) i 2 WebP (382 740 B): 4/4 SHA-256 zgodne z indeksem, 1672×941. Obejrzano oryginały, RGB runtime, rzeczywiste płaszczyzny ALPH (filtr 0) i fotografie. Gliwice: główne prześwity kratownicy zachowane, drobne górne wymagają kontroli kompozytu; margines ok. 12 px, nadal do korekty dolne podpory i park. Zabrze: główne prześwity zachowane, szklana winda nie wycięta; potwierdzono trzecią kondygnację podstawy, wyższy pion szklany i różnice dachu/mostu. Oba ACCEPT_FOR_REPAIR, bez zmiany statusów. Skierniewice: 1/4 WAITING_UPLOAD, bez nowego intake; brak dostępu do bajtów poprzedniej paczki w obecnym środowisku nie jest odrzuceniem. Bez nowej generacji, naprawy, finalnego QA ani zmian runtime. Raport: docs/wallpapers/audit/2026-12-04/runtime-pr22-industrial-source-gate.json.


## 2026-12-05 — PR #22: Częstochowa, Radom, Olsztyn, Wiskitki

Pełny odczyt 4 PNG (8932755 B) i 4 WebP (1014706 B), 8/8 SHA-256 zgodne z indeksem, 1672×941. Obejrzano RGB runtime i rzeczywiste płaszczyzny ALPH (filtr 0), oryginał Wiskitek i fotografie. Częstochowa: miecz, relief, prześwit bramy i ciasna iglica; Radom: wieża/herb, drzewa; Olsztyn: kładka/próg/wierzba, woda i piana wciąż spłaszczone; Wiskitki: PR nie obejmuje późniejszego patcha żaluzji, zachować patch i skorygować szczyty. ACCEPT_FOR_REPAIR pozostaje, bez awansu etapów. Skierniewice: odnaleziono metadane ZIP w Bibliotece, ale brak autoryzowanej ścieżki odczytu bajtów; 1/4 WAITING_UPLOAD bez nowego PR. Bez generacji, naprawy, kompozytu, zmian runtime i DONE. Raport: docs/wallpapers/audit/2026-12-05/runtime-pr22-four-remaining-source-gate.json.


## 2026-12-05 — PR #22: integracja wcześniejszych napraw Warszawy i Krakowa

Nowy dowód: PR #22 oprócz 15 nowych ID zmienia 6 istniejących scen. Warszawa i Kraków: 10/10 pełnych SHA-256 zgodnych z indeksami (6 PNG 4419352 B, 4 WebP 983258 B), 1672×941. PR korzysta z dokładnych wcześniej poprawionych warstw architektury oraz niezmienionych warstw gruntu. Obejrzano stare/nowe RGB runtime, poprawione PNG i rzeczywiste nowe ALPH (filtr 0). Nie stwierdzono kwadratowych rozszerzeń sylwetek w ALPH widocznych w podglądzie RGB. Pozostają wcześniejsze naprawy geometrii i kadru; ACCEPT_FOR_REPAIR bez awansu etapów. Brak nowych generacji, napraw i kompozytów; 62/610 DONE, 1/4 aktywne przekazania. Nie zmieniano runtime ani PR. Raport: docs/wallpapers/audit/2026-12-05/runtime-pr22-existing-repairs-warsaw-krakow.json.


## 2026-12-05 — PR #22: pozostałe cztery wcześniejsze naprawy

Gdańsk, Wrocław, Poznań i Szczecin: 20/20 SHA-256 zgodnych z indeksami (12 PNG 11017935 B, 8 WebP 2406728 B), 1672×941. Potwierdzono przypięte poprawione warstwy architektury i niezmienione grunty, obejrzano stare/nowe RGB runtime oraz rzeczywiste nowe ALPH. Zachowane detale dachów i wież; Szczecin nadal wymaga ustalenia własności prześwitów rotund i geometrii fontanny. ACCEPT_FOR_REPAIR bez awansu etapów; brak nowej naprawy artystycznej, generacji i kompozytu. Zamknięto ograniczoną kontrolę czterech pozostałych wcześniejszych poprawek PR22, nie produkcyjne QA. PR otwarty, mergeable=false w odczycie; bez zmian PR/runtime. Skierniewice: zarejestrowany blob zastępczy 404, bez nowego intake, 1/4 aktywne przekazania. 62/610 DONE, BASE i QA 0/49. Raport: docs/wallpapers/audit/2026-12-05/runtime-pr22-existing-repairs-four-final.json.


## 2026-12-05 — Mazury: rzeczywista naprawa wody pod prawymi trzcinami

Na przypiętym v2 i poprzednim pilocie (6/6 pełnych SHA-256 źródeł) wykonano szerszą ciągłą rekonstrukcję tekstury wody, z 64-pikselowym miękkim przejściem. 141629 zmienionych pikseli RGB, 78119 pod trzcinami (alfa > 3); 0 zmian alfy i poza domeną. W pierwszej próbie 529 nieprawidłowych donorów; druga próba dobrała poprawne donory dla wszystkich. Obejrzano faktyczny kadr źródłowy, fotografię Śniardw, kompozyt przed/po z trzcinami włączonymi i wyłączonymi oraz diagnostyczny dzień/noc. Ciemne kontury prawych trzcin w wodzie zniknęły wizualnie, zachowano brzeg; lewa strona i korzenie w piasku nadal wymagają pracy. Odwracalny patch RGBA 592×360, dwa porównania, 3/3 pełne SHA-256 po odczycie rewizji staging, skrypt replay (nieuruchomiony natywnie). ACCEPT_FOR_REPAIR, REWORK/QUEUED; kamera niezamrożona. 62/610 DONE, BASE i QA 0/49, 1/4 aktywne przekazania. Bez nowej generacji, eksportu runtime i handoff. Raport: docs/wallpapers/audit/2026-12-05/mazury-right-bank-broad-donor.json.


## 2026-12-05 — Mazury: naprawa wody pod lewymi trzcinami

Na przypiętym pilocie i odtworzonym prawym patchu (6/6 pełnych SHA-256 źródeł) wykonano lewostronny ciągły donor wody. Zmieniono 100811 pikseli RGB, w tym 46420 pod trzcinami; 0 zmian alfy, 0 zmian poza domeną; 543 donory zastępcze, 0 brakujących. 404 piksele pod trzcinami pozostały identyczne. Obejrzano faktyczny master, fotografię Śniardw, pełny kadr i crop przed/po z trzcinami włączonymi/wyłączonymi. Ciemne kontury na lewej wodzie znacznie zredukowane, prawa poprawka zachowana, korzenie i trawa na piasku nadal wtopione. Patch 480×330 i dwa rzeczywiste porównania, 3/3 pełne SHA-256 po odczycie staging; skrypt odtworzenia obu patchy (natywnie nieuruchomiony). ACCEPT_FOR_REPAIR, REWORK/QUEUED. Kamera niezamrożona; brak końcowego QA. 62/610 DONE, BASE i QA 0/49, 1/4 aktywne przekazania. Bez nowej generacji, runtime i handoff. Raport: docs/wallpapers/audit/2026-12-05/mazury-left-bank-broad-donor.json.


## 2026-12-05 — Mazury: naprawa piasku pod trzcinami

Na przypiętym v2 wykonano zarejestrowaną rekonstrukcję piasku na obu brzegach z ciągłego donora tej samej warstwy (124155 zmienionych pikseli RGB; 0 zmian alfy i poza domeną; 0 brakujących donorów). Obejrzano źródłowy master, fotografię Śniardw, porównanie piasku i pełne diagnostyczne kompozyty dzień/noc z trzcinami włączonymi/wyłączonymi; 6/6 źródeł i 4/4 nowe PNG zgodne SHA-256 po odczycie staging. Odtworzono wcześniejszy wodny patch obu brzegów bez zmian. Piasek oczyszczony, ale kontakt trzcin z podłożem nadal zbyt ostry; konieczna osobna warstwa korzeni/traw i geometria brzegu. ACCEPT_FOR_REPAIR, REWORK/QUEUED, 62/610 DONE, BASE/QA 0/49, 1/4 aktywne przekazania. Bez nowej generacji, runtime i handoff. Natywny replay, optymalizacja i audyt produkcyjny nieuruchomione. Raport: docs/wallpapers/audit/2026-12-05/mazury-near-sand-donor.json.


## 2026-12-05 — Mazury: odwracalna warstwa kontaktu trzcin

Z istniejącego zarejestrowanego terenu wydzielono osobny fragment RGBA korzeni i traw: 43 604 piksele alfa > 0 (5 647 pełna, 37 957 częściowa; lewy brzeg 19 944, prawy 23 660). Wcześniejszy piasek, woda i trzciny pozostają bez zmian. Obejrzano oryginał, fotografię Śniardw oraz rzeczywisty złożony wycinek przed/po i off/on; 4/4 źródła i 2/2 nowe PNG zgodne SHA-256 po odczycie staging. Poprawiono kontakt, nie zatwierdzono kamery, brzegu ani całego BASE. ACCEPT_FOR_REPAIR, REWORK/QUEUED; 62/610 DONE, BASE/QA 0/49, handoff 1/4. Brak nowej generacji, zmian runtime i handoff. Natywny replay, pełne złożenie dzień/noc, optymalizacja i audyt nadal wymagane. Raport: docs/wallpapers/audit/2026-12-05/mazury-root-contact.json.


## 2026-12-05 — Mazury: pełne złożenie diagnostyczne i nowa referencja geograficzna

Cztery rzeczywiste PNG 1672×941 dzień/noc z roślinnością on/off złożono z całego łańcucha napraw, osobnych korzeni i trzcin oraz oryginalnych shared sky_day/sky_night. 10/10 źródeł SHA-256, 4/4 zdekodowane hashe poprawek, 5/5 PNG pełny staging readback. Obejrzano rzeczywisty przegląd 4-up oraz cztery zdjęcia Mat86 z geotagiem Łuknajno (Commons, CC BY 3.0, 21.07.2016); nie kopiowano pikseli zdjęć. Widać, że prosta piaszczysta plaża i ciągły pas dalekiego brzegu nie oddają nieregularnych płytkich szuwarów. Kadr 03 jest nowym kandydatem referencyjnym do artystycznej korekty, nie zatwierdzonym zamrożonym kadrem. Zachowano oryginał v2 i wszystkie naprawy. ACCEPT_FOR_REPAIR, REWORK/QUEUED; 62/610 DONE, BASE/QA 0/49, handoff 1/4. Brak nowych generacji, zmian runtime i handoff; nocna barwa diagnostyczna, natywny replay, optymalizacja i audyt nadal wymagane. Raport: docs/wallpapers/audit/2026-12-05/mazury-registered-composite.json.


## 2026-12-05 — Mazury: usunięcie magentowej obwódki dalekiego lasu

Naprawiono 2725 pikseli RGB (2478 z alfa ≥32), pobierając kolor z najbliższych zielonych pikseli rzeczywistej warstwy terrain_far. Alfa i obszar poza wycinkiem bez zmian; zarejestrowany patch 1672×17 w [0,356]. Obejrzano powiększony wycinek rzeczywistych kompozytów dziennych i nocnych przed/po; jest to diagnostyczna korekta różnicowa, nie pełny replay. 3/3 wejścia i 2/2 nowe PNG zgodne SHA-256 po pełnym odczycie staging. ACCEPT_FOR_REPAIR, REWORK/QUEUED; 62/610 DONE, BASE/QA 0/49, handoff 1/4. Brak nowych generacji i zmian runtime. Nadal konieczna artystyczna korekta nieregularnej linii brzegowej, natywny replay, optymalizacja i audyt. Raport: docs/wallpapers/audit/2026-12-05/mazury-far-despill.json.



## 2026-12-05 — Sopot: wybrany licencjonowany kadr przed generacją

Zapisano nowy, pojedynczy kadr sopot-molo z rzeczywistego zdjęcia Sopot pier 2.jpg (CC0, 26.11.2017, 54.447756/18.576343, 220°), po obejrzeniu podglądu 960×660. Latarnia, plaża, woda i schody/balustrady po prawej; bez mieszania z wcześniejszym kadrem osiowym. Zapisano przybliżone punkty kontrolne i orientacyjny 16:9, inwentarz warstw oraz historię poprzedniego wyboru. REF pozostaje DONE; BASE TODO, kamera niezamrożona. Brak nowej grafiki, naprawy, handoff i zmian runtime. 62/610 DONE, BASE/QA 0/49, handoff 1/4. Raport: docs/wallpapers/audit/2026-12-05/sopot-licensed-camera-preflight.json.


## 2026-12-05 — Skierniewice: odzyskany oryginał z PR #23

Agent Termux dostarczył dokładny master Pałacu Prymasowskiego (2 444 747 bajtów, 1672×941 RGB). Pełny odczyt 3/3 plików z PR i rewizji receipt: zgodne SHA-256; REF/camera bez zmian. Obejrzano oryginał oraz fotografie referencyjne. ACCEPT_FOR_REPAIR, REWORK/QUEUED; skorygować fałszywy centralny szczyt, balkon, pilastry, okna i pawilon. Handoff REVIEWED, 0/4 aktywnych; bez nowej generacji, naprawy pikseli, produkcyjnej alfy, runtime lub nowego DONE. Assets-v1 62/610 DONE, BASE/QA 0/49; lokalne 4/48 DONE. Zmiany PR #22 zachowane (33 eksperymentalne ID runtime). Raport: docs/wallpapers/audit/2026-12-05/skierniewice-replacement-intake-pr23.json.


## 2026-12-05 — Elbląg: dokładna referencja i szeroki kadr

Zachowano osiowe zdjęcie Sławomira Milejskiego z 21.05.2014 (CC BY-SA 3.0 PL), obejrzano pełny podgląd 960×960, udokumentowano 7 punktów geometrii oraz kratę przejazdu. Wysokość bramy przekracza wysokość mechanicznego cropu 16:9; wymagany autorski szerszy kadr. Szersze ujęcie Aktron tylko alternatywne. Odrzucono jako główne dwa kadry 16:9 (ucięta wieża lub widok z wnętrza). REF pozostaje DONE; BASE TODO; 0 nowych DONE, generacji i handoffów. Raport: docs/wallpapers/audit/2026-12-05/elblag-exact-reference-preflight.json.


## 2026-12-05 — Sopot: odzyskanie pierwszego mastera

Odzyskano rzeczywisty RGB PNG z poprzedniego przebiegu (1672×941, 2 352 516 B), obejrzano pełny oryginał i przypiętą fotografię CC0. ACCEPT_FOR_REPAIR: miejscowo poprawić bryłę kościoła, pawilonów, Domu Zdrojowego i schodów, następnie maski i warstwy. ZIP z oryginałem bez konwersji, SHA-256/CRC/manifest i pełny odczyt zgodne. Handoff WAITING_UPLOAD, lease zwolniony, BASE REWORK. Bez finalnej alfy, bez nowych DONE, bez zmian runtime. Raport: docs/wallpapers/audit/2026-12-05/sopot-first-master-recovery.json.


## 2026-12-05 — Elbląg: odzyskanie pierwszego mastera

Odzyskano oryginał RGB PNG 1672×941 (2 738 306 B), obejrzano go i dokładny osiowy kadr referencyjny. ACCEPT_FOR_REPAIR: rozpoznawalna brama, zegar, wnęka z oculusem, trzy pary otworów, krata i dach. Do korekty zbyt duża skala i szerokość wieży, proporcje wnęki/przejazdu, margines nad finiałem i prawy szereg zabudowy; następnie maski i despill. ZIP bez konwersji, SHA-256/CRC/manifest i pełny odczyt zgodne. Handoff WAITING_UPLOAD, lease zwolniony, BASE REWORK/QUEUED. 62 DONE / 42 REWORK / 1 REVIEW / 505 TODO, BASE/QA 0/49, lokalne 4/48 DONE, 2/4 aktywne handoffy (Sopot i Elbląg). Brak nowego DONE, naprawy pikseli i zmian runtime. Raport: docs/wallpapers/audit/2026-12-05/elblag-first-master-recovery.json.


## 2026-12-05 — Kalisz: udokumentowany alternatywny kadr przed generacją

Obejrzano dokładny podgląd 960×720 zdjęcia Peżota z 19.05.2024 (CC BY-SA 4.0, po rewitalizacji). Wybrano pojedynczą perspektywę trzy czwarte z prawą elewacją; 10 orientacyjnych punktów, rzeczywiste nasadzenia, podwójne latarnie, trzy frontowe i boczna arkada, granit/kostka. Brak widocznej wody nie stanowi N_A. Szeroki autorski 16:9 z zachowaniem całej wieży. REF DONE, BASE TODO, kamera niezamrożona. 62/610 DONE, 2/4 aktywne handoffy; brak nowego DONE. Raport: docs/wallpapers/audit/2026-12-05/kalisz-licensed-camera-preflight.json.


## 2026-12-05 — Kalisz: odzyskanie pierwszego mastera

Odzyskano rzeczywisty RGB PNG 1672×941, 2112964 B, SHA-256 `07af6a629b7bdca73b9253cc3af51b6ea4394d1bf0633c1b2827bf5e659d43ed`. Obejrzano oryginał oraz dokładny podgląd zdjęcia Peżota. ACCEPT_FOR_REPAIR: rozpoznawalny ratusz, trzy arkady, boczna arkada, dwie tarcze zegara; do korekty blok attyki za frontonem, proporcje wieży i bezpieczny margines. ZIP DriveDeck-20261205T2002Z-kalisz-first-master.zip (1978091 B) sprawdzony bajtowo, bez konwersji. BASE REWORK, handoff WAITING_UPLOAD, lease zwolniony. 62/610 DONE, 43 REWORK, 504 TODO, 1 REVIEW; 3/4 aktywne przekazania. Brak nowego DONE, napraw pikseli i pełnego QA. Raport: docs/wallpapers/audit/2026-12-05/kalisz-first-master-recovery.json.


## 2026-12-05 — Gorzów: dzienny kadr alternatywny przed masterem

Obejrzano poprzednią nocną fotografię i dzienny podgląd 960×1029 zdjęcia MOs810 (28.08.2022, CC BY-SA 4.0). Wybrano pojedynczą perspektywę z wieżą i lewą nawą; 12 orientacyjnych punktów, rzeczywiste donice, drzewa, torowisko i przewody. Pionowego zdjęcia nie przycinać mechanicznie; potrzebny szeroki autorski kadr z całym hełmem. REF bez zmiany DONE, BASE TODO, 62/610 DONE, 3/4 handoffy. Brak nowej generacji, naprawy i końcowego QA. Raport: docs/wallpapers/audit/2026-12-05/gorzow-daylight-camera-preflight.json.


## 2026-12-05 — Gorzów: odzyskanie pierwszego mastera

Odzyskano RGB PNG 1672×941, 2393202 B, SHA-256 `9ce09192769fd54646358cc3d53771141cb893efc15fdb2abbae05dbaa9dd700`. Obejrzano oryginał i przypięty podgląd MOs810. ACCEPT_FOR_REPAIR: rozpoznawalna wieża, nawa, torowisko; do poprawy blok zegarowy, hełm, blendy, portal i bezpieczny margines. ZIP DriveDeck-20261205T2200Z-gorzow-first-master.zip (2269656 B) sprawdzony bajtowo, bez konwersji. BASE REWORK, WAITING_UPLOAD, lease zwolniony. 62/610 DONE, 44 REWORK, 503 TODO, 1 REVIEW; 4/4 aktywne przekazania. Brak nowego DONE, napraw pikseli i pełnego QA. Raport: docs/wallpapers/audit/2026-12-05/gorzow-first-master-recovery.json.


## 2026-12-06 — Sopot i Elbląg: robocze maski alfa, cztery oryginały w jednym ZIP

Na dwóch dokładnych RGB masterach wykonano dwa warianty odcięcia klucza. Wybrany wariant obejmuje także izolowane kieszenie magenty: Sopot 24 551, Elbląg 19 404 piksele z częściową alfą, zero zmian poza dziedziną klucza. Obejrzano faktyczne kompozyty na jasnym i ciemnym tle; poprawiono krawędzie, gałęzie nadal wymagają lokalnej kontroli. Nie zmieniono geometrii ani decyzji artystycznych. Lokalne pliki RGBA/alpha i dowody z hashami; skrypt odtwarzający i raport w repo. Cztery oryginały zweryfikowano i połączono bez konwersji do DriveDeck-20261206-four-pending-masters.zip, 9143673 B, bez nowych ID i bez zmiany WAITING_UPLOAD. 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO, 4/4 handoffy. Lease zwolniony. Brak pełnego produkcyjnego QA i zdalnego odczytu nowych PNG. Raport: docs/wallpapers/audit/2026-12-06/sopot-elblag-existing-matte.json.


## 2026-12-06 — Kalisz i Gorzów: lokalna wstępna segmentacja masterów

Dwa warianty miękkiej alfy na zweryfikowanych oryginałach (1672×941). Drugi obejmuje izolowane kieszenie chroma: Kalisz 23 824, Gorzów 48 788 pikseli częściowej alfy. Wskaźnik widocznej magenty (d>25, alfa>0) spadł odpowiednio z 17 009 do 468 oraz z 38 143 do 1 003 względem twardego klucza. Obejrzano jasne i ciemne kompozyty oraz ponownie przypięte zdjęcia Peżot/MOs810. Pozostały obwódki przy lampach/roślinności, cienkie przewody i korekty architektury. Oryginały zachowane, ACCEPT_FOR_REPAIR / REWORK; 4/4 WAITING_UPLOAD, bez nowych przekazań/generacji. 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO; BASE 0/49, QA 0/49. Dowód lokalny, nie runtime, nie pełne QA. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/kalisz-gorzow-existing-matte.json).


## 2026-12-06 — Sopot i Elbląg: odwracalne maski rdzeni materiałów

Na przypiętych oryginałach i poprzednich mattes wydzielono 300 594 piksele pewnej otwartej wody (Sopot) oraz 1 825 pikseli wnętrz prętów kraty (Elbląg). Rozłączne maski, zero różnic widocznych RGBA i kompozytów na obu jednolitych tłach, zero zmian poza diagnostyczną maską; obejrzano rzeczywiste powiększenia. Piana, podpory i niepewne kontakty, zewnętrzne pręty, prześwity i tło za kratą pozostają nieprzypisane. Maski są dowodem roboczym dla dokładnych źródeł, nie finalnym eksportem ani zmianą geometrii. 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO, BASE 0/49, QA 0/49; cztery aktywne WAITING_UPLOAD, bez nowej generacji/przekazania. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/sopot-elblag-material-ownership.json).


## 2026-12-06 — Kalisz i Gorzów: lokalna redukcja resztkowej magenty

Na dokładnych oryginałach i poprzednich mattes 1672×941 wykonano dwa warianty lokalnej korekty RGB, wybrano target 0 po ocenie powiększeń na jasnym i ciemnym tle. Kalisz: 468 → 66 pikseli silnej magenty, 2 935 zmienionych pikseli; Gorzów: 1 003 → 334, 3 846 zmienionych pikseli. W obrębie wyznaczonych domen odpowiednio 402 i 669 silnych pozostałości usunięto według miernika min(R,B)-G>25 i alfa>0. Alfa i piksele poza maską bez zmian, dwa niezależne pełne replays zgodne bajtowo. Lampy, prześwity i daleka roślinność poprawione kolorystycznie, nadal wymagają korekt materiałowych i architektury. Nie udało się ponownie otworzyć zdjęć referencyjnych, nie zmieniono oceny artystycznej. Oryginały zachowane, ACCEPT_FOR_REPAIR/REWORK, 4/4 WAITING_UPLOAD, bez nowych PR/generacji/przekazań. 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO; BASE 0/49, QA 0/49. Pełne PNG lokalne, skrypt i raport w repozytorium, nie pełne QA. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/kalisz-gorzow-local-despill.json).


## 2026-12-06 — Gorzów: niezależna robocza maska przewodów trakcyjnych

Na przypiętym masterze i poprawionym matte wydzielono pięć odcinków przewodów na tle nieba: 3409 pikseli częściowej alfy, 817/817 kolumn z dodatnią alfą w badanych odcinkach. Po zawężeniu domeny nie obejmuje ona uchwytów ani dachów. Dwie reprodukcje identyczne bajtowo; zero różnic widocznych RGBA, alfy i obu kompozytów po ponownym złożeniu. Obejrzano powiększenia, pozostają złącza, przewody nad dachem, słaby kontrast i fioletowe obwódki. Nie zmieniono geometrii ani oceny artystycznej; maska tylko dla bieżącego kandydata. 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO, BASE 0/49, QA 0/49, cztery WAITING_UPLOAD; bez nowej generacji/przekazania. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/gorzow-wire-ownership.json).


## 2026-12-06 — Elbląg i Kalisz: odwracalne rdzenie ciemnych wypełnień okien

Na przypiętych masterach i najlepszych dostępnych matte wydzielono 3192 piksele siedmiu ciemnych wypełnień okien bramy Elbląga oraz 5458 pikseli wnętrz trzech osi okiennych ratusza w Kaliszu. Dwa warianty na scenę; szersze, obserwowane maski wybrano zamiast rozfragmentowanych ścisłych. Zero zmian RGBA i obu kompozytów po ponownym złożeniu, 8/8 PNG dekodowane i odtwarzalne bajtowo. Tylko robocza ochrona materiału, nie maska emisji, bez nowej oceny artystycznej. Referencje JSON odczytane, dokładne podglądy zdjęć niedostępne. Cztery WAITING_UPLOAD bez zmian, brak nowych PR; 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/elblag-kalisz-window-inserts.json).


## 2026-12-06 — Elbląg: wspólna bramka dwóch masek

Na tym samym zweryfikowanym matte połączono niezależne rdzenie kraty (1825 px) i okien (3192 px) z pozostałą grafiką. 5017 pikseli, 0 nakładania, 0 różnic widocznego RGBA/alfa i dwóch rzeczywistych kompozytów. Weryfikacja pięciu wcześniejszych rozdziałów również bez różnic. Wynik diagnostyczny, nie LIGHT ani BASE DONE; pełne PNG lokalnie, brak nowego intake, cztery przekazania bez zmian. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/elblag-joint-ownership.json).


## 2026-12-06 — Elbląg: lokalna rekonstrukcja chromatyki kory

Z 240 pikseli nieprzezroczystej kory wyznaczono lokalną paletę, zachowano luminancję i alfę. Wybrany wariant zmienia 4623 piksele w dwóch ograniczonych obszarach; nadmiar B-G>15: 3018→0 wyłącznie w badanych obszarach. Nie zmieniono kraty, okien ani lampy. Obejrzano faktyczne kompozyty i ponownie właściwą referencję. Master pozostaje ACCEPT_FOR_REPAIR (proporcje wieży, zabudowa za bramą, margines finiału). Pełny PNG lokalny, skrypt i raport w repozytorium. 62 DONE / 44 REWORK / 1 REVIEW / 503 TODO; 4/4 handoffy; lease zwolniony. Raport: docs/wallpapers/audit/2026-12-06/elblag-bark-chroma.json.


## 2026-12-06 — Elbląg: uzgodnienie wersji warstw z poprawionym matte

Poprzedni zestaw trzech ról nadal zawierał 4623 piksele sprzed naprawy kory. Przeniesiono wyłącznie już poprawione piksele do warstwy resztowej; krata i okna pozostają identyczne bajtowo, alfa bez zmian, kompozycja RGBA zgodna z wybranym matte. Dwie niezależne próby dały identyczne pliki. To uzgodnienie wersji diagnostycznych, nie nowa korekta artystyczna ani BASE DONE. Pełne PNG lokalnie, brak nowego intake, 4/4 aktywne przekazania. Następna zmiana musi dotyczyć architektury; nie powtarzać filtrów. Raport: docs/wallpapers/audit/2026-12-06/elblag-repaired-ownership.json.


## 2026-12-06 — Odbiór czterech rzeczywistych przekazań z telefonu

PR #24–27: Sopot, Elbląg, Kalisz, Gorzów. Pełne SHA-256 i rozmiary 12 plików receipt zweryfikowane na przypiętych rewizjach; wszystkie cztery mastery zgodne z oryginalnym ZIP i Git blob, REF/camera bez zmian. Zachowano wcześniejszą ocenę ACCEPT_FOR_REPAIR po ponownym obejrzeniu identycznych oryginałów. HANDOFF REVIEWED, 4/4 → 0/4. Bez nowych DONE, zmian runtime, generacji lub napraw pikseli; PR pozostają draft, finalny readback main i produkcyjny QA oczekują. Następne kroki: korekta geometrii oraz niezależne TODO. Raport: docs/wallpapers/audit/2026-12-06/four-new-intake-reconciliation.json.


## 2026-12-06 — Cztery zweryfikowane mastery trwale na main (kandydaci)

Sopot, Elbląg, Kalisz, Gorzów: z PR #24–27 przeniesiono wyłącznie 16 uprzednio zweryfikowanych plików kandydatów (bez scalania pozostałej historii). Main `63e038065f9caf63a017e223ab91bc5e7d1ee210`: pełny readback 16/16, SHA-256 i rozmiary 12/12 zgodne z poprzednim niezależnym odczytem, 4 receipt zgodne z przypiętymi blobami, nowe pomiary SHA-256 zapisane. Cztery oryginały 9 596 988 B, 1672×941. ACCEPT_FOR_REPAIR, bez nowych DONE, bez zmian runtime. Native DNS nadal niedostępny, brak nowego artystycznego QA. Raport: docs/wallpapers/audit/2026-12-06/four-new-main-candidate-readback.json.


## 2026-12-06 — Zielona Góra: odzyskanie pierwszego mastera

Odzyskano rzeczywisty oryginał RGB 1672×941, 2 363 848 B; SHA-256 `0e7285ccaaf4c6b68d81511c287a4be386678f84e0363b8f1ea550fb7f2ce3f3`. Ponownie obejrzano właściwą referencję i master. ACCEPT_FOR_REPAIR: rozpoznawalny ratusz z zieloną wieżą i czerwonym dachem, lecz brakuje trzeciej kondygnacji, proporcje elewacji i latarni wymagają rekonstrukcji, finiał za blisko brzegu. Zachować oryginał; korekta architektury przed zamrożeniem kadru i segmentacją. ZIP DriveDeck-20261206T1200Z-zielona-gora-first-master.zip ma wyłącznie manifest i oryginał; pełny lokalny readback PASS. WAITING_UPLOAD 1/4, BASE REWORK, 62 DONE / 45 REWORK / 1 REVIEW / 502 TODO. Lease zwolniony. Brak nowych generacji w przebiegu odzyskania, pełnego eksportu, zmian runtime i agenta. Raport: docs/wallpapers/audit/2026-12-06/zielona-gora-first-master-recovery.json.


## 2026-12-06 — Płock: odzyskanie pierwszego mastera

Odzyskano oryginał RGB 1672×941, 2 477 148 B, SHA-256 `358b477e3a4f58f6f1bfd7af019ce8d33f111365927d9c1805972d8d8db1d959`. Obejrzano oryginał oraz dokładną panoramę Aquarius 24 z 9.11.2022. ACCEPT_FOR_REPAIR: pięć cech rozpoznawczych obecnych; wymagają poprawy wysokość kamery, położenie kopuły względem wież, skala katedry oraz orientacja i zakończenie molo. Zachować neutralną wodę i użyteczne fragmenty architektury. Bez zamrożenia kamery. ZIP DriveDeck-20261206T1358Z-plock-first-master.zip zawiera tylko manifest i oryginał, pełny lokalny readback PASS. WAITING_UPLOAD 2/4, BASE REWORK, 62 DONE / 46 REWORK / 1 REVIEW / 501 TODO. Lease zwolniony. Brak nowej generacji, napraw pikseli, końcowego QA i zmian runtime/agenta. Raport: docs/wallpapers/audit/2026-12-06/plock-first-master-recovery.json.


## 2026-12-06 — Zielona Góra i Płock: wstępna segmentacja nieba

Z dwóch zweryfikowanych oryginałów RGB 1672×941 wykonano dwa warianty masek i rzeczywiste kompozyty na jasnym/ciemnym jednolitym tle. V2: Zielona Góra 630 759 pikseli przezroczystych, silna magenta 1198→19; Płock 675 242 przezroczystych, silna magenta 730→333. Brak zmian RGB/alfa poza domeną naprawy, 4/4 zgodność ponownego dekodowania i obliczenia pikseli. V2 ma wyższy błąd rekonstrukcji klucza po zamierzonej korekcie barw. W Płocku nadal widoczne różowe prześwity w gęstych gałęziach; w Zielonej Górze drobne kolorowe krawędzie. Zachowano oryginały, brak zmiany kamery, BASE REWORK, WAITING_UPLOAD 2/4, 62 DONE / 46 REWORK / 1 REVIEW / 501 TODO. Brak nowej generacji, pełnego eksportu i końcowego QA. Diagnostyczny ZIP lokalny, skrypt v2 i raport w repo. Następny krok: korekty architektury i kadru, nie kolejne ogólne filtry. Raport: docs/wallpapers/audit/2026-12-06/zielona-gora-plock-preliminary-mattes.json.


## 2026-12-06 — Elbląg: lokalna korekta proporcji wieży

Wybrano odwracalny V2 jako pomocniczy wzorzec geometrii: szerokość przekroju wieży 290→205 px, widoczny margines 9→73 px, 241 778 zmienionych pikseli, 0 zmian poza domeną, 0 różnic ponownego złożenia i nakładania ról. 10/10 plików powtarzalnych. Oryginał zachowany; V1 odrzucono z powodu wygiętych słupków i eliptycznego zegara. V2 nadal wymaga rekonstrukcji tła, prawej oficyny i krawędzi okapu. ACCEPT_FOR_REPAIR, REWORK, bez nowego DONE. Raport: docs/wallpapers/audit/2026-12-06/elblag-tower-geometry.json. Pełne PNG i skrypt w lokalnym diagnostycznym ZIP, bez importu. Dwa aktywne przekazania bez zmian.


## 2026-12-06 — Elbląg: lokalna naprawa roślinności po rejestracji wieży

Wariant V1 z nieprzekształconego własnego mastera zastępuje rozciągnięte gałęzie po lewej stronie bramy. 5094 zmienione piksele, 2806 zmian alfy, 0 poza domeną i 0 w chronionych rolach, 13/13 powtarzalnych plików. Zachowano oryginał. V2 ma wyraźniejszą widmową gałąź; V1 to pomocnicza korekta, nie zatwierdzone nasadzenia. Wciąż wymagany rzeczywisty donor/edycja prawego tylnego budynku i okapu. QA ZIP lokalny, nie do importu. 62 DONE / 46 REWORK / 1 REVIEW / 501 TODO; BASE 0/49, QA 0/49, 2/4 aktywne handoffy. Bez nowej generacji lub DONE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/elblag-left-vegetation-donor.json).


## 2026-12-06 — Legnica: odzyskanie pierwszego mastera

Odzyskano oryginał 1672×941 RGB, 2777571 B, SHA-256 `4ec8f3a43abff59eb5263ec584af1d0a7c57bc82ec6a9df9d53416688340da9e`. Obejrzano oryginał oraz dokładną fotografię Krzychu6 i dzienną referencję PTTK. ACCEPT_FOR_REPAIR: osiem domów i arkad, dwa sgraffita, zróżnicowane szczyty i latarnia; poprawić obramowania, szczyty, otwory poddasza, tylny teatr i margines kadru. Bez konwersji, ZIP DriveDeck-20261206T1900Z-legnica-first-master.zip sprawdzony bajtowo. HANDOFF WAITING_UPLOAD (3/4), BASE REWORK/QUEUED, lease zwolniony. Stan: 62 DONE, 47 REWORK, 500 TODO, 1 REVIEW; 0/49 BASE i pełnych QA. Brak nowej generacji, naprawy pikseli i pełnego audytu. Bez zmian runtime, agenta i harmonogramu. Raport: docs/wallpapers/audit/2026-12-06/legnica-first-master-recovery.json.


## 2026-12-06 — trzy importy: Zielona Góra, Płock, Legnica

PR #28–30: trzy oryginalne mastery RGB zachowane na main (9dfd471d64f14f1c178222a2daaeae1996484fd6), pełny SHA-256 12/12 plików po publikacji, zgodność z lokalnymi ZIP i receipt, REF/camera bez zmian. ACCEPT_FOR_REPAIR utrzymane; nie zamrożono kadrów. HANDOFF REVIEWED, 0/4 aktywnych; 62 DONE / 47 REWORK / 1 REVIEW / 500 TODO. BASE 0/49, QA 0/49; bez nowej generacji lub naprawy pikseli. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/three-new-main-intake-readback.json).


## 2026-12-06 — Legnica: wstępna segmentacja nieba

Z dokładnego oryginału RGB (SHA-256 `4ec8f3a43abff59eb5263ec584af1d0a7c57bc82ec6a9df9d53416688340da9e`) wykonano dwa warianty matte; V2 preferowany roboczo: 2155 → 198 pikseli z widoczną przewagą magenty >40, 1039 → 21 >80, 9019 częściowo przezroczystych; 570152 pikseli dolnej strefy arkad bez zmian, 7/7 PNG zgodnych po powtórzeniu. Obejrzano kompozyty i referencję; pozostały cienkie zielonkawe obwódki i lokalna magenta oraz wady architektury. Oryginał pozostaje najlepszym trwałym masterem, V2 tylko fixture na niezmienionej geometrii. REWORK/QUEUED, lease zwolniony; 62 DONE / 47 REWORK / 1 REVIEW / 500 TODO; BASE i pełne QA 0/49; HANDOFF 0/4, bez nowych generacji. DNS nadal niedostępny, ZIP diagnostyczny lokalny; bez zmian agenta i runtime. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-06/legnica-sky-matte.json).


## 2026-12-07 — Tarnów: odzyskany pierwszy master

Odzyskano wygasłą rezerwację tarnow-ratusz-20261206T2256Z-first-master z rzeczywistym RGB 1672×941, SHA-256 `c0ddd8da986366f0d48c8fa5075b471bc388261a92e960b40e09c9b019c95067`, 2357027 B. Obejrzano oryginał oraz aktualną fotografię północną Interii i źródła miejskie. ACCEPT_FOR_REPAIR: rozpoznawalny ratusz, poprawić fikcyjne drzwi północnej wieży, otwory prawej ściany, proporcje attyki i galerii oraz margines kadru. Oryginał bez konwersji; pełny ZIP/CRC/hash lokalnie PASS; WAITING_UPLOAD 1/4, lease zwolniony. 62 DONE / 48 REWORK / 1 REVIEW / 499 TODO; BASE 0/49, QA 0/49. PR #24–30 bez zmiany headów względem wcześniejszych odbiorów. Brak nowej generacji, naprawy pikseli lub końcowego QA. DNS nadal niedostępny; bez zmian agenta, runtime i harmonogramu. Raport: docs/wallpapers/audit/2026-12-07/tarnow-first-master-recovery.json.


## 2026-12-07 — Tarnów: wstępna segmentacja nieba

Z dokładnego oryginału RGB wykonano dwa warianty matte; V2 preferowany roboczo: 1286 → 69 pikseli z widoczną przewagą magenty >40, 6766 częściowo przezroczystych; 441408 pikseli chronionej dolnej strefy bez zmian, 7/7 PNG zgodnych po powtórzeniu. Obejrzano źródło, fotografię północną oraz kompozyty diagnostyczne. Pozostały zielone obwódki i słaba czytelność chorągiewki na ciemnym tle; następna praca to lokalna korekta drzwi, ceglanego pola i otworów, nie ponowny chroma pass. Oryginał WAITING_UPLOAD bez zmian, QA ZIP lokalny, nie do importu. 62 DONE / 48 REWORK / 1 REVIEW / 499 TODO; BASE 0/49, QA 0/49, 1/4 aktywne handoffy. Brak nowej generacji, pełnego audytu produkcyjnego i zmian runtime/agenta. Raport: docs/wallpapers/audit/2026-12-07/tarnow-sky-matte.json.


## 2026-12-07 — Tarnów: miejscowa korekta tonacji tarczy zegara

Na przypiętym oryginale RGB wykonano dwie ograniczone korekty tonacji ciemnego wnętrza tarczy; V2 preferowany po obejrzeniu zdjęcia i kompozytów. 2230 zmienionych pikseli, 0 poza panelem, 0 zmian alfy, 7/7 PNG identycznych po powtórzeniu. Oryginał oraz WAITING_UPLOAD bez zmian. Jest to lokalny pilot, nie poprawka portalu, geometrii ani BASE DONE. Pełne PNG nieopublikowane; skrypt i dowody w zweryfikowanej lokalnej paczce diagnostycznej. Następna praca: portal i dolna elewacja, galeria wieży oraz margines; nie powtarzać korekty tarczy. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-07/tarnow-clock-tone.json).


## 2026-12-07 — Tarnów: lokalna korekta proporcji galerii wieży

Na przypiętej roboczej wersji RGB i matte po korekcie zegara wykonano dwie ograniczone rejestracje pionowe. V1 preferowany jako pomocniczy: pas galerii 120 → 109 px, 38 406 zmienionych pikseli RGB, 1 221 pikseli alfy, 0 zmian poza domeną; 4/4 powtórzenia PNG zgodne. Obejrzano jasny i ciemny kompozyt oraz pełny podgląd dzienny; V2 mocniej rozciąga cegły. Oba zachowują błędne podwójne arkady; wymagają dalszej korekty artystycznej, nie powtórzenia kompresji. Oryginał pozostaje najlepszym trwałym masterem. REWORK/QUEUED; 62 DONE / 48 REWORK / 1 REVIEW / 499 TODO; BASE/QA 0/49; HANDOFF 1/4 (Tarnów). Brak nowej generacji, DNS nadal niedostępny, pełne PNG w ZIP diagnostycznym lokalnie. Bez zmian agenta, runtime i harmonogramu. Raport: docs/wallpapers/audit/2026-12-07/tarnow-gallery-geometry.json.


## 2026-12-07 — Koszalin: odzyskanie pierwszego mastera katedry

Odzyskano dokładny oryginał RGB 1672×941, 3 260 899 B, SHA-256 `b9d10df6e38614b71367262359cce563811605a710a2edc02a6ea0594c6f1c4e`. Obejrzano master i rzeczywistą fotografię CIT; rozpoznawalna bryła, jeden kwadratowy trzon wieży, zielony dach, ostrołuki oraz pomnik. ACCEPT_FOR_REPAIR, REWORK/QUEUED; korekta pomnika i kaplic, wieży, marginesu oraz własności roślinności przed zamrożeniem kadru. ZIP z manifestem, oryginałem i pełną kontrolą CRC/identyczności bajtów: `DriveDeck-20261207T0358Z-koszalin-first-master.zip`. WAITING_UPLOAD; Tarnów nadal oczekuje; 2/4 aktywne. 62 DONE / 49 REWORK / 1 REVIEW / 498 TODO; BASE/QA 0/49. Lease zwolniony; bez nowych generacji, napraw pikseli, końcowego QA i zdalnego odczytu PNG; DNS niedostępny. Bez zmian agenta, runtime i harmonogramu. Raport: docs/wallpapers/audit/2026-12-07/koszalin-first-master-recovery.json.


## 2026-12-07 — Koszalin: matte cienkich gałęzi (pilot)

Na rzeczywistym RGB `b9d10df6e38614b71367262359cce563811605a710a2edc02a6ea0594c6f1c4e` (1672×941, dokładne bajty ZIP) porównano V1 binarny klucz, V2 lokalną interpolację chroma i V3 z uwzględnieniem odizolowanych szczelin. Piksele widoczne z przewagą magenty >40: 17118 → 3540 → 0; V3 ma 72833 częściowo przezroczystych, 369512 dolnych pikseli bez zmian, 11/11 PNG powtarzalne, ZIP 13/13. Obejrzano źródło, fotografię CIT i kompozyty. Pozostały szare/zielonkawe obwódki gałęzi i mgiełka wokół iglaka; brak produkcyjnego PASS. Oryginał pozostaje najlepszym masterem; V3 wyłącznie lokalny fixture, bez importu. Następna zmiana: pomnik i dachy kaplic, później rejestracja i materiałowe maski; nie powtarzać tej samej metody. REWORK/QUEUED, lease zwolniony, 62 DONE / 49 REWORK / 1 REVIEW / 498 TODO; BASE i pełne QA 0/49; HANDOFF 2/4 (bez nowych wpisów). DNS niedostępny, brak pełnego audytu. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-07/koszalin-branch-matte.json).


## 2026-12-07 — Słupsk: odzyskanie pierwszego mastera

Odzyskano dokładny oryginał RGB 1672×941, 2 835 190 B, SHA-256 `c17197d0dd429948485275b63d400df060a1f0ceb62450debde7d11e569fa311`. Obejrzano master i alternatywne rzeczywiste fotografie ratusza (pierwotny URL niedostępny). ACCEPT_FOR_REPAIR, REWORK/QUEUED; naprawić galerię i dach wieży oraz górny rząd okien centralnej elewacji, zegar, margines i nasadzenia. ZIP `DriveDeck-20261207T0658Z-slupsk-first-master.zip` z manifestem i niezmienionym oryginałem, CRC i pełne porównanie bajtów PASS. WAITING_UPLOAD; 3/4 aktywne. 62 DONE / 50 REWORK / 1 REVIEW / 497 TODO; BASE/QA 0/49. Lease zwolniony; bez nowych generacji, napraw pikseli, końcowego QA i zdalnego odczytu PNG. Bez zmian agenta, runtime i harmonogramu. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-07/slupsk-first-master-recovery.json).


## 2026-12-07 — Wałbrzych: odzyskanie pierwszego mastera

Odzyskano oryginał RGB 1672×941, 2774799 B, SHA-256 `7cc5cd5b93c378d2aaea80a23008c48baac91fd2fdb9dd2ea9fa83bf432df6ef`. Obejrzano oryginał i dwie rzeczywiste panoramy zamku. ACCEPT_FOR_REPAIR, REWORK/QUEUED; skorygować szerokość kadru, proporcje wież, prawą elewację, tarasy i przesłony lasu. ZIP `DriveDeck-20261207T0856Z-walbrzych-first-master.zip` zawiera dokładny oryginał i manifest; CRC oraz pełne bajty zweryfikowane. Handoff `walbrzych-ksiaz-20261207T0856Z-first-master` WAITING_UPLOAD, lease zwolniony; 4/4 aktywne. 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO; 0 nowych DONE. Brak nowego PR intake, natywny DNS niedostępny. Brak nowych generacji i produkcyjnego QA. [Raport](docs/wallpapers/audit/2026-12-07/walbrzych-first-master-recovery.json).


## 2026-12-07 — Słupsk: wstępna segmentacja nieba i prześwitów

V3 lokalna estymacja alfy usuwa silny spill magenty (q>40: 41600 → 6480 → 0), 77700 pikseli częściowo przezroczystych; 235752 dolnych pikseli bez zmian. 14/14 powtórzeń bajtowo identycznych. Obejrzano faktyczne kompozyty na jasnym/ciemnym tle; pozostały obwódki gałęzi i mgiełka dalszej roślinności. Oryginał nadal najlepszym masterem, REWORK/QUEUED; następna praca: lokalna rekonstrukcja galerii wieży i górnych okien. ZIP diagnostyczny `QA-20261207-Slupsk-opening-matte.zip` lokalnie, nie do importu. 4/4 aktywne przekazania bez zmian, 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO. Brak nowej generacji, odbioru BASE i końcowego QA. Raport: `docs/wallpapers/audit/2026-12-07/slupsk-opening-matte.json`.


## 2026-12-07 — zbiorcze przekazanie trzech oczekujących masterów

Odtworzono jedną paczkę transportową `DriveDeck-20261207-three-pending-masters.zip` (8535550 B, SHA-256 `e37b0265b9b4e0c40979d15f18a1f0c7827a14234b4f7e81081734054b5e7631`) z trzema wcześniej zaakceptowanymi RGB masterami Koszalina, Słupska i Wałbrzycha. Pełne bajty zgodne z oryginałami, rejestrem i indywidualnymi ZIP; manifest, CRC i pełny odczyt nowego ZIP PASS. Tarnów pominięty: brak dokładnego oryginału, nie zastąpiono wersją naprawczą. Bez nowych handoffów/odbiorów, bez zmiany statusów, kolejka 4/4; 62/610 DONE. Brak nowego PR/receipt. Lokalna paczka opcjonalna; żadnych zmian agenta. Raport: `docs/wallpapers/audit/2026-12-07/three-pending-master-bundle.json`.


## 2026-12-07 — Wałbrzych: wykonalność szerszego kadru i wstępna segmentacja

V2 lokalna estymacja alfy usuwa silny spill magenty (q>40: 4942 → 0), 8374 piksele częściowo przezroczyste, 737352 dolnych pikseli bez zmian. 14/14 powtórzeń PNG bajtowo identycznych. Obejrzano faktyczne kompozyty na jasnym/ciemnym tle oraz detale horyzontu i wieży; nadal lokalne różowo-zielone obwódki. Jednolita skala 0,75 daje szacowaną szerokość zamku 45,53% zamiast 60,71% i margines górny 126 px zamiast 70 px; 43,73% całego kadru bez źródłowych pikseli, w tym wymienne niebo. Wymaga rzeczywistego poszerzenia lasu, nie rozciągania. Oryginał nadal najlepszym masterem, REWORK/QUEUED, V2 jedynie odwracalna próba techniczna. ZIP diagnostyczny `QA-20261207-Walbrzych-framing-matte.zip` lokalnie, nie do importu. 4/4 aktywne przekazania bez zmian, 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO. Brak nowej generacji, odbioru BASE i końcowego QA. Raport: `docs/wallpapers/audit/2026-12-07/walbrzych-framing-matte.json`.


## 2026-12-07 — Słupsk: miejscowa korekta tonacji zegara

V1 wybrany po porównaniu dwóch rzeczywistych wariantów i fotografii ratusza. 1751 pikseli zmienionych; 0 poza maską, 0 zmian alfy; jasność pierścienia 166,86 → 86,37/255. Obejrzano powiększenia i pełne kompozyty z jasnym/ciemnym tłem; ślady jasnej krawędzi i geometria cyfr pozostają, galeria wieży oraz okna wymagają korekty artystycznej. Zachowano oryginał jako najlepszy trwały master, V1 odwracalna lokalna korekta. ZIP diagnostyczny `QA-20261207-Slupsk-clock-local.zip` (nie do importu). 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO; BASE/QA 0/49; 4/4 przekazania bez zmian, lease zwolniony. Brak nowej generacji, pełnego QA i publikacji pełnych PNG. Raport: `docs/wallpapers/audit/2026-12-07/slupsk-clock-local.json`.


## 2026-12-07 — Koszalin: odwracalna neutralizacja koloru trawnika

V3 lokalna maska i korekta chromy (w liniowym RGB) na dokładnym oryginale. 12 724 piksele zmienione, 0 poza dozwolonym obszarem, 0 różnic RGB po przywróceniu przez osobną warstwę. Średni rozrzut chromy 0,24033 → 0,13296; średni bezwzględny błąd luminancji liniowej 0,000678. V3 ogranicza zielone kliny wokół pni z V2, ale wąski pas przy murku i część kontaktów korzeni pozostają. 12/12 odtworzonych plików identycznych przed adnotacją raportu; ZIP 13/13 odczyt/CRC PASS. Oryginał pozostaje najlepszym masterem; REWORK/QUEUED. Następna rzeczywista naprawa artystyczna pomnika i kaplic, bez ponawiania ogólnej segmentacji. 4/4 aktywne przekazania bez zmian, 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO. Żadnego nowego BASE/QA, generacji ani handoffu. Raport: `docs/wallpapers/audit/2026-12-07/koszalin-ground-ownership.json`; lokalna paczka diagnostyczna `QA-20261207-Koszalin-ground-ownership.zip` (nie do importu). Wszystkie pięć ścieżek aktualnego packera i renderera odnaleziono oraz odczytano.


## 2026-12-07 — Słupsk: odwracalne wydzielenie rdzeni latarni

V2: trzy oddzielne maski istniejących latarni, 3368 + 1659 + 922 = 5949 nieprzezroczystych pikseli; 158 mniej niż V1 po ograniczeniu chromy metalu. Zero nakładania i różnic RGBA po ponownym złożeniu, zero różnic na jasnym/ciemnym tle; 12/12 plików odtworzonych bajtowo, ZIP 16/16 CRC PASS oraz 15/15 SHA-256 i rozmiar. Obejrzano źródło, powiększone maski i kompozyty. Rdzenie nie obejmują całych obrysów ani prześwitów; nie są finalną warstwą LIGHT/DEPTH, a pozycje latarni niepotwierdzone. Oryginał pozostaje najlepszym masterem, V1 zegara i V2 rdzeni tylko lokalne zarejestrowane poprawki. Następna czynność: rzeczywista miejscowa rekonstrukcja galerii wieży, dachu i górnych okien, bez powtarzania pilota. 7/7 historycznych receiptów PR #24–30 identycznych z main, brak nowego intake. 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO; 4/4 aktywne przekazania. Brak nowych DONE, generacji i handoffów. Raport: `docs/wallpapers/audit/2026-12-07/slupsk-lamp-ownership.json`, maska `assets/wallpapers/fixtures/slupsk-lamp-ownership-20261207/union-mask.png`, skrypt `scripts/wallpapers/replay_slupsk_lamp_ownership.py`; lokalna paczka diagnostyczna `QA-20261207-Slupsk-lamp-ownership.zip` (nie do importu).


## 2026-12-07 — niezależny pełny odczyt bajtów Legnicy i Płocka

PR #30 i #29: 6/6 pełnych plików (master PNG, intake JSON, review JPG dla każdej sceny) identycznych bajtowo na przypiętych HEAD PR i main; 6/6 SHA-256 i rozmiarów zgodnych z receipt, 2/2 receipt identyczne. Odczyt Base64 przez złącze GitHub i niezależne SHA-256 w JS (wektor abc PASS), nie tylko Git SHA-1. Mastery 1672×941 z nagłówków PNG; bez nowego dekodowania pikseli lub oceny artystycznej. PR #28 nieukończony z powodu limitu wywołań, nie odrzucony. Aktualne ścieżki packera i czterech plików renderera odczytane. 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO, 4/4 aktywne handoffy; żadnej zmiany statusu produkcyjnego, nowych generacji ani QA. Raport: `docs/wallpapers/audit/2026-12-07/intake-independent-byte-readback.json`. Native DNS nadal niedostępny; odczyt w złączu nie stanowi natywnego dostępu kompozytora.


## 2026-12-07 — domknięcie bieżącej bramki bajtowej Zielonej Góry i Hiellego

PR #28: wszystkie cztery pełne pliki (w tym receipt) zgodne bajtowo z aktualnym main, SHA-256 i rozmiary zgodne z receipt. Hiellego: cztery pełne PNG (endpoint-v2, stary donor, zarejestrowany patch i porównanie) zgodne z raportem 04.12; nadal brak natywnego odtworzenia i nowego materiału artystycznego. Nie zmieniono wyboru mastera ani statusów. 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO, 4/4 handoffy. Raport: `docs/wallpapers/audit/2026-12-07/zielona-hiellego-current-byte-gate.json`. Brak nowych generacji, zmian pikseli i pełnego QA.


## 2026-12-07 — odzyskanie dzierżawy naprawy pomnika w Koszalinie

Potwierdzono niezależnie zakończenie poprzedniego wykonania i brak dalszego zapisu po commicie rezerwacji `03f9dc3`. Nie odnaleziono wyniku naprawy pomnika w dostępnych archiwach ani nowej publikacji. Zwolniono dzierżawę; `koszalin-katedra:BASE` przywrócono do REWORK/HOLD dla przerwanej metody. Oryginał RGB 1672×941 (3260899 B, SHA-256 zgodny z HANDOFF) i dotychczasowe poprawki zachowane, ACCEPT_FOR_REPAIR bez zmian. Wznowienie po rzeczywistym nowym materiale naprawczym lub alternatywnej metodzie artystycznej z dowodem przed/po; inne wykonalne naprawy nie są już blokowane dzierżawą. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO, BASE i QA 0/49, 4/4 aktywne przekazania. Nie odzyskano dokładnego oryginału Tarnowa. Brak nowych generacji, plików graficznych i odbiorów; agent, runtime i harmonogram bez zmian. Raport: `docs/wallpapers/audit/2026-12-07/koszalin-monument-lease-recovery.json`.


### 2026-12-07 — Słupsk / Wałbrzych: bramka bezpiecznego kadru na ekranie 1920×720

Na dwóch rzeczywistych, źródłowo przypiętych kompozytach sprawdzono aktualną geometrię `SceneArt.coverBottom` oraz `WallpaperPainter.drawCover`. Symulacja 800×480, 1024×600, 1280×720 zachowuje szczyt wieży, lecz Słupsk ma jedynie 1–2 px marginesu. Przy 1920×720 odcięte jest 313,09 px natywnej góry; wierzchołek Słupska ląduje na y=-356,48 px, Książa y=-277,14 px. Zachowanie całej wysokości przy tym formacie wymaga 838 dodatkowych natywnych pikseli po bokach (łącznie) lub odrębnej sprawdzonej polityki kadrowania. Wariant fit z szarymi bokami jest tylko diagnostyką, nie masterem. 22/22 obrazów identycznych po powtórzeniu. Zachowano oryginały, wcześniejsze decyzje artystyczne i REWORK/QUEUED; przed zamrożeniem geometrii uwzględnić rozpoznawalne wieże w każdym docelowym viewport. Brak zmian renderera, nowych handoff i DONE. Raport: [docs/wallpapers/audit/2026-12-07/slupsk-walbrzych-viewport-gate.json](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-07/slupsk-walbrzych-viewport-gate.json).


### 2026-12-07 — odzyskanie oryginalnego mastera Tarnowa (PR #34)

Dokładny master RGB 1672×941 (2357027 B, SHA-256 `c0ddd8da986366f0d48c8fa5075b471bc388261a92e960b40e09c9b019c95067`) odzyskano z draft PR #34. Niezależny SHA-256 wszystkich 4 plików, zgodność REF/camera i pełny odczyt bajtowy z main `9dddab81060a22a9ed226c682790676574c70d04` PASS. Obejrzano JPEG kontrolny, utrzymano wcześniejsze ACCEPT_FOR_REPAIR dla tego samego oryginału, nie BASE DONE. HANDOFF WAITING_UPLOAD → REVIEWED; aktywne przekazania 3/4. PR #31–33 oczekują pełnego uzgodnienia, limit wywołań przerwał pakiet. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO; BASE i QA 0/49. Brak nowych generacji i napraw pikseli; agent, runtime i harmonogram bez zmian. Raport: `docs/wallpapers/audit/2026-12-07/tarnow-intake-recovered.json`.


### 2026-12-07 — odzyskanie oryginałów Koszalina, Słupska i Wałbrzycha (PR #31–33)

Wszystkie 12 plików z trzech intake PR z niezależnym SHA-256 i pełnym odczytem bajtowym z main `f7a043666e622d23bdaa1d003cc363b281d45431` PASS. Oryginały łącznie 8870888 B; 3/3 pary REF/camera zgodne z przypiętym źródłem. Obejrzano JPEG kontrolny każdej sceny i zachowano poprzednią decyzję ACCEPT_FOR_REPAIR dla identycznych oryginałów. HANDOFF WAITING_UPLOAD → REVIEWED; po wcześniejszym odzyskaniu Tarnowa wszystkie cztery przekazania rozliczone, aktywne 0/4. Nie oznacza BASE DONE, zachowano plany napraw i HOLD Koszalina dla przerwanej metody. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO; BASE i QA 0/49. Brak nowych generacji i napraw pikseli; agent, runtime i harmonogram bez zmian. Raport: `docs/wallpapers/audit/2026-12-07/three-intakes-reconciled.json`.


## 2026-12-08 — Hiellego: kwalifikacja pięciu odzyskanych materiałów

Odzyskano i obejrzano pięć pełnych grafik z biblioteki, potwierdzono ich SHA-256 oraz dokładny stary v2 jako natywne źródło geometrii. Aktualny endpoint-v2 odczytano wizualnie przez złącze. 15 prób lokalnego dopasowania SIFT/RANSAC, 1 przejście dla zachowanej górnej elewacji, 0 dla docelowej dolnej elewacji i zamknięcia ulicy. Najlepszy wynik dolnej strefy: 9 inlierów (próg 12), dodatkowo nocne oświetlenie. Nie zastosowano żadnego donora, zachowano najlepszy master i wcześniejszą poprawkę. HOLD dla tej metody; wznowienie po nowym lokalnym materiale artystycznym lub zgodnym neutralnym donorze. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO, BASE 0/49, QA 0/49, handoff 0/4, lease zwolniony. [Raport](audit/2026-12-08/hiellego-library-donor-qualification.json) — nie jest to gotowa warstwa.


## 2026-12-08 — Słupsk: sześć okien, odwracalny pilot szyb

Odzyskano rzeczywisty przypięty kadr DSC_8922, zachowano najlepszy oryginał. V1: 5188 pikseli szyb, zero nakładania i zmian poza maską, dokładne odtworzenie RGBA i obu kompozytów; V2: 2276 pikseli, fragmentacja, nie używać. 26/26 powtórzeń, 18/18 plików ZIP zgodnych. Pilot na odzyskanym widocznym RGBA (nie oryginalnym lokalnym RGB); nie jest finalnym LIGHT ani BASE. Kolejne: rejestrowana korekta architektury wieży/galerii/dachu i górnych okien, potem ponowna rejestracja masek. Bez nowego DONE/generacji/handoff; 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO, BASE 0/49, QA 0/49; lease wolny, handoff 0/4. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/slupsk-middle-glazing.json).


## 2026-12-08 — trzy regionalne kadry: odzysk wejscia wizualnego

Beskidy: obejrzany alternatywny kadr Trybus (Diablak, kopiec kamienny, grzbiet; podglad, nie pelne bajty). Karkonosze: odzyskany podglad przypisanej Semper_lupus fotografii kotla przez serwis Polskie Gory; nie potwierdzono identycznosci bajtowej. Puszcza Bialowieska: bezposrednio obejrzana fotografia Jaceka Karczmarza, konkretny alternatywny kadr martwego drewna, bez lokalnych bajtow. Drawsko: nadal brak dostepnego obrazu. Zachowano pierwotne REF/camera, brak zamrozenia geometrii. Zmiana dotyczy dostepnosci wejscia i konkretnej nastepnej czynnosci, nie akceptacji masterow. Brak nowych generacji, napraw, handoff lub DONE; 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO, BASE 0/49, QA 0/49, lease wolny, handoff 0/4. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/regional-visual-reference-recovery.json).


## 2026-12-08 — Słupsk: odwracalny pilot marginesu kadru

Odtworzono dokładnie robocze RGBA z paczki V1 szyb (17/17 payloadów). Wspólne przesunięcie +40 px Y bez interpolacji, 40 rzędów bruku od dołu przyciętych; wierzchołek 3→43 px, 5188 pikseli sześciu masek bez straty, 0 zmian zachowanych pikseli, 13/13 powtórzeń, 14/14 payloadów ZIP. Obejrzano kompozyt i porównanie czterech ekranów. 800×480 / 1024×600 / 1280×720 margines 21,8 / 27,3 / 32,9 px; 1920×720 nadal FAIL (-310,5 px). Robocze rozwiązanie, nie nowy master ani zamrożenie kamery. Następnie rzeczywista korekta architektury i spójna szeroka geometria; nie powtarzać prostego przesunięcia jako rozwiązania 1920×720. Brak nowych DONE/generacji/handoff; 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/slupsk-registered-framing.json).


## 2026-12-08 — odzyskanie trzech kanonicznych zdjęć regionalnych

Bezpośrednie odpowiedzi obrazowe z przypiętych adresów obejrzano dla Beskidów (BgPN_chmury.jpg), Karkonoszy (Sniezne_Kotly_Karkonosze_1.jpg) oraz Doliny Wisły (Projekt Pulsar / Shutterstock). W dwóch pierwszych przypadkach nie trzeba używać wcześniejszego kadru alternatywnego lub przyciętego lustra; Dolina Wisły odzyskała wcześniej niedostępny obraz. Zapisano oddzielne plany neutralizacji i inwentarz. Nie potwierdzono lokalnych pełnych bajtów; zdjęcia tylko jako referencje, bez kopiowania pikseli. Brak nowych masterów, napraw, handoff i DONE; 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO, BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/canonical-regional-reference-recovery.json).


## 2026-12-08 — Słupsk: odzyskanie przerwanej dzierżawy nawierzchni

Potwierdzono zakończenie poprzedniego wykonania i wygaśnięcie lease, brak wyniku w aktualnym drzewie oraz czterech lokalnych archiwach. `slupsk-ratusz:BASE` REWORK/HOLD dla przerwanej metody; zachowano oryginalny RGB i V3, bez nowych napraw pikseli i generacji. Cztery ostatnie receipts zgodne z PR i zapisanym blobem. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO; BASE/QA 0/49, HANDOFF 0/4, lease zwolniony. Następna praca wymaga nowej metody, nie powtórki przerwanej ekstrakcji nawierzchni. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/slupsk-paving-lease-recovery.json).


## 2026-12-08 — Kaszuby: naprawa klasyfikacji brzegu na oryginalnym masterze

`region-kaszuby:BASE` REWORK/QUEUED, V2 ACCEPT_FOR_REPAIR. Odzyskano dokładny RGB, zweryfikowano pełne trzy warstwy, 196 px teren→woda i 10 px woda→teren; kompozyt i alfa bez zmian, brak nakładania. V1 odrzucony (refleksy i cienie). 11/11 powtórzeń identycznych, optymalizacja maski i warstwy wody PASS. Patch 33 przedziałów zapisany w repo; pełna woda i porównania w diagnostycznym ZIP, nie do importu. Nadal brak pełnego natywnego eksportu far, właściwego kadru i finalnego QA. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO; BASE/QA 0/49, HANDOFF 0/4. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/kaszuby-native-shore-repair.json).


## 2026-12-08 — Kaszuby: pełne zarejestrowane warstwy i niezależna woda

Odtworzono trzy poprzednie warstwy RGBA z dokładnego RGB mastera (3/3 SHA-256 zdekodowanych danych), a także oba rzeczywiste wspólne nieba (2/2 SHA-256 całych oryginalnych PNG). V2 przenosi 27 pikseli odległego prześwitu tafli do wody; 0 nakładania i zmian neutralnych kompozytów dziennych/nocnych; 9/9 plików powtarzalnych. Wariant V1 niepełny. Pakiet lokalny diagnostyczny, bez handoffu. Nowy widoczny problem: magentowa obwódka linii lasu. Nadal różnica kadru względem referencji, brak finalnej warstwy sezonowej i QA. BASE REWORK/QUEUED; 62/610 DONE, 0 nowych DONE. Raport: docs/wallpapers/audit/2026-12-08/kaszuby-registered-layers.json. Replay: scripts/wallpapers/replay_kaszuby_registered_layers.py.


## 2026-12-08 — Kaszuby: naprawa obwódki lasu na niebie (V2)

Źródło: dokładne warstwy z poprzedniej paczki, SHA-256 zweryfikowane. V2 zmienia RGB 2094 pikseli na granicy lasu i nieba (magenta >5: 2094 → 0), alfa i piksele poza maską bez zmian, brak nakładania ról. Zachowano 1117 pikseli częściowej alfy. V1 pozostawia jasny rant. Obejrzano kompozyt i zbliżenia na obu rzeczywistych niebach; 9/9 plików identycznych w powtórzeniu, 3/3 PNG w niezależnym odtworzeniu, kandydacki check_file PASS, optymalizacja bez zmiany bajtów. Kadr referencyjny z Jastrzębiej Góry jest wyższy, sezonowe kwiaty i geometria nadal wymagają rozwiązania. V2 ACCEPT_FOR_REPAIR, REWORK/QUEUED; 62/610 DONE, 51 REWORK, 1 REVIEW, 496 TODO, BASE 0/49, QA 0/49, handoff 0/4. Brak nowych generacji i końcowego odbioru. Lokalna paczka diagnostyczna `QA-20261208-Kaszuby-skyline-despill.zip` (nie do importu), skrypt odtworzenia `scripts/wallpapers/replay_kaszuby_skyline_despill.py`. Raport: `docs/wallpapers/audit/2026-12-08/kaszuby-skyline-despill.json`.


## 2026-12-08 — Kaszuby: bramka alternatywnej kamery

Odczytano i obejrzano pełny oryginał RGB (2 318 911 B, zgodny SHA-256) oraz kompozyt V2; archiwum diagnostyczne 17/17 zgodnych plików. Dwie nowo obejrzane fotografie z niższej perspektywy (Kolano w kierunku Ostrzyc, ujęcie Piotra Miemca z brzegu) potwierdzają krajobraz, lecz nie geometrię aktualnego mastera. Oryginalny wysoki kadr Jastrzębiej Góry pozostaje wybrany; nie zamrażać kamery ani nie poprawiać dalej drobnych masek przed rozwiązaniem geometrii. REWORK/HOLD dla tej metody; zachowano najlepszy V2 ACCEPT_FOR_REPAIR. Nowa metoda: lokalna korekta artystyczna wysokiej perspektywy albo udokumentowana zgodna alternatywa. Bez nowych generacji, zmian pikseli, handoffów i DONE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/kaszuby-alternate-camera-gate.json).

## 2026-12-08 — Warszawa PKiN: naprawa alternatywnego frontalnego donora

Odzyskano dokładny RGBA v1 (1672×941, 1 070 392 B, SHA-256 zgodny z rejestrem). Dwa rzeczywiste widoki parku z fontanną porównano wizualnie; pierwotny URL niedostępny. V2 normalizuje 411 582 niemal nieprzezroczyste piksele wnętrza do alfa 255 i usuwa nasycony RGB z 1 185 bardzo słabo widocznych pikseli brzegu; 43 948 pozostałych częściowo przezroczystych pikseli zachowuje alfę, 0 zmian poza maskami, wsparcie alfy 455 897 pikseli bez zmian. Rzeczywista poprawka techniczna donora, nie zastąpienie najlepszej wersji field-batch. 12/12 powtarzalność, niezależny replay PNG PASS, lokalny check_file i optymalizacja PASS (bez zmiany bajtów), 18/18 plików ZIP zgodne. Obejrzano kompozyty na jasnym i ciemnym jednolitym tle, nie na shared-sky. Nadal brak pełnego czubka iglicy/marginesu i parku z basenem; brak zamrożenia kamery. REWORK/QUEUED, lease zwolniony, 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO, BASE i pełne QA 0/49, handoff 0/4. Brak nowych generacji i DONE. Lokalny ZIP diagnostyczny (nie importować): `QA-20261208-PKiN-frontal-donor.zip`. Raport: `docs/wallpapers/audit/2026-12-08/pkin-frontal-donor-alpha.json`; replay: `scripts/wallpapers/replay_pkin_frontal_donor.py`. Natywny DNS niedostępny, PNG nie opublikowano, rejestry i replay bez zmian runtime/agenta/harmonogramu.


## 2026-12-08 — Uzgodnienie potwierdzeń importu dla sprzątania agenta (PR 28–30)

W trzech REVIEWED wpisach (Zielona Góra, Płock, Legnica) brakowało `upload_evidence`, mimo wcześniejszego pełnego odbioru transportu. Agent v5 wymaga tego pola w ścieżce bez lokalnego receipt. Odtworzono je wyłącznie na podstawie rzeczywistych potwierdzeń, 9/9 świeżych SHA-256 plików PR i 6/6 metadanych REF/camera; zgodność 9/9 blobów i rozmiarów na main (PR 28 również 3/3 pełne SHA-256 na main). Sprawdzono rzeczywiste intake i readback na main. Pozostałe 4 wpisy wymagają analogicznego uzgodnienia. Bez zmian statusów, sztuki, agenta, runtime, harmonogramu i bez potwierdzenia usunięcia pobrań na telefonie. Raport: `docs/wallpapers/audit/2026-12-08/agent-upload-evidence-reconciliation-pr28-30.json`.


## 2026-12-08 — Dokładne referencje Drawska, Żuław i Mazowsza

Odzyskano rzeczywisty render przypiętej fotografii Drawska (wcześniej BLOCKED_INPUT) oraz obejrzano pełne wyświetlone kadry Pałczewa i wierzb mazowieckich. 6/6 blobów REF/camera zgodnych z BACKLOG. Raport zawiera inwentarz, przybliżone niezarejestrowane punkty kompozycyjne i odrębne plany generacji. Nie kopiowano pikseli źródeł. Statusy BASE pozostają TODO, bez zamrożenia geometrii, nowych generacji, napraw i DONE. Handoff 0/4, lease wolny; brak możliwości pełnego odbioru nowej generacji w tym przebiegu. Raport: `docs/wallpapers/audit/2026-12-08/drawsko-zulawy-mazowsze-visual-input.json`.

### 2026-12-08 — wallpapers-20261208T2157Z-pkin-spire-donor

- PARTIAL_REGISTERED_ALTERNATE_DONOR_TIP_REPAIR, ACCEPT_FOR_REPAIR; source 0e1e130c301bb2d79ee286bc00f38c4244fe5058, lease e328959ff5e63c9bfdabc0820b6fbed603512272; V3 restored 16 rows, 32 px top clearance, 97 changed patch pixels, zero outside guarded domain. Full original donor SHA-256 matches; local candidate audit/optimizer and 2/2 replay PASS; ZIP 10/10 manifest files verified. Source and artifact details: [report](audit/2026-12-08/pkin-frontal-spire-tip.json).
- No new generation/handoff/DONE. Best field master unchanged. 62 DONE / 51 REWORK / 1 REVIEW / 496 TODO. BASE 0/49; QA 0/49. Lease released. Current direct DNS unavailable; full repaired PNG local diagnostic only; patch/replay persist. Preserve the field-batch repaired architecture as best master; retain frontal donor V3 as optional bounded reconstruction input (padded 1672x989, not frozen). No repeat tip or chroma repairs without new evidence. Next distinct method: restore park fountain/paths and tree footprint using documented coherent PKiN park viewpoint and a source-registered art donor; agree common 16:9 transform for all roles, then actual shared-sky composites, audit and full binary readback.


### 2026-12-08 — PKiN: rejestracja dawcy architektury na osi parku

Z istniejącego V3 wydzielono architekturę (bez nieodpowiedniego bruku i odłączonych bloków), zachowując dokładnie piksele w obrębie maski. Roboczy transform 0,54 + (287,121) na 1672×941, iglica około x836, margines górny 136 px; 97 998 widocznych pikseli poza konserwatywną domeną usunięto. 6/6 PNG odtworzono identycznie, 2/2 lokalne kontrole PNG i IDAT PASS, 9/9 plików archiwum. Brak rzeczywistego dawcy parku/fontanny i kompozytu z właściwym niebem. REWORK/QUEUED, najlepszy master bez zmian; 62/610 DONE, 0 nowych BASE/QA, 0 przekazań. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-08/pkin-park-axis-registration.json).

### 2026-12-09 — PKiN: nocny test chronionego kadru
Odzyskano rzeczywisty WebP nieba NIGHT z runtime; SHA-256 zgodny z index, Git blob i rozmiar zweryfikowane. Z istniejącą zarejestrowaną architekturą wykonano przybliżony test coverBottom i contain. 1600×720: 489 pikseli z alfą wypada poza ekran; 1920×720: 7969, ucięta górna wieża. Contain: 0 w obu, margines 104 px, ale pozostaje odpowiednio 321/641 px bocznego obszaru poza płótnem. 12/12 wyjść powtarzalnych. Brak nowej grafiki parku i pełnego QA, nie zmieniono mastera ani runtime. ACCEPT_FOR_REPAIR / REWORK / QUEUED, lease zwolniony, 62/610 DONE, 0 nowych DONE i handoffów. Raport: [pkin-night-viewport.json](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-09/pkin-night-viewport.json). Archiwum diagnostyczne QA-20261209-PKiN-night-viewport.zip (nie do importu).


### 2026-12-09 — Skierniewice: brakujący dowód importu dla agenta v5

Uzupełniono jedyny brakujący `upload_evidence` w stanie REVIEWED, dla PR #23 (merged). 6/6 pełnych odczytów SHA-256 i długości (trzy pliki na main i na PR), 2/2 REF/camera zgodne z pinami. Potwierdzenia PR #24–34: 11/11 metadanych zgodnych. Agent bez lokalnego receipt może teraz wykonać własną weryfikację i usunąć tylko identyczny pobrany pakiet; nie potwierdzono operacji na telefonie. Bez zmian grafiki, agenta, statusów lub harmonogramu; BASE REWORK/QUEUED, 62/610 DONE, rozszerzenie lokalne 4/48 DONE. Raport: [agent-skierniewice-upload-evidence.json](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-09/agent-skierniewice-upload-evidence.json).


## 2026-12-09 — Beskidy: odzyskany pierwszy master, przekazanie do Termux

Odzyskano rzeczywisty oryginał 1672×941 RGB, porównano z fotografią BgPN_chmury.jpg (960×720). ACCEPT_FOR_REPAIR: zachowany układ trawiastego grzbietu i zalesionych wzniesień, wymagane maski nieba, rozdzielenie roślinności i terenu; rekonstruowany stok pod chmurami przybliżony. ZIP `DriveDeck-20261209T0858-beskidy-first-master.zip` (2127029 B) zweryfikowany bajtowo, WAITING_UPLOAD 1/4, lease zwolniony. 62 DONE / 52 REWORK / 1 REVIEW / 495 TODO, 0 nowych DONE. Raport: `docs/wallpapers/audit/2026-12-09/beskidy-first-master-recovery.json`. Brak produkcyjnego BASE, nie zmieniono runtime ani agenta.


## 2026-12-09 — Beskidy: odwracalna maska horyzontu

Z rzeczywistego RGB 1672×941 (SHA-256 zgodny z oryginalnym ZIP) wydzielono alfę: 778719 przezroczystych, 5159 częściowo przezroczystych, 789474 nieprzezroczystych pikseli; 778682 piksele wnętrza zachowane bez zmiany. Widoczny silny spill q>40 względem prostego klucza 273 → 0. Obejrzano porównanie krawędzi i kompozyt na prawdziwym runtime NIGHT; jasne/ciemne tła diagnostyczne, nie produkcyjne DAY. 8/8 powtórzeń, 9/9 plików archiwum. REWORK/QUEUED, ACCEPT_FOR_REPAIR, 62/610 DONE, WAITING_UPLOAD 1/4 bez duplikatu. Brak podziału terenu/roślinności, pełnego QA, nowej generacji lub potwierdzenia importu. Raport: `docs/wallpapers/audit/2026-12-09/beskidy-skyline-matte.json`. Diagnostyczny ZIP nie jest paczką importera.


## 2026-12-09 — Beskidy: rejestracja widocznego pierwszego i dalszego planu

Z istniejącego mastera i zweryfikowanej alfy wydzielono 514609 pikseli bliskiego grzbietu oraz 280024 piksele dalszego lasu; brak luk i nakładania. GrabCut w ograniczonym pasie i odzyskanie 518 pikseli ciepłych końcówek traw; złożenie na archiwalnym rzeczywistym NIGHT identyczne pikselowo z wyjściem poprzedniej iteracji. Obejrzano referencję, kompozyt i trzy detale; pozostają drobne mieszane źdźbła, brak neutralnego gruntu i odtworzenia zasłoniętego tła. 9/9 powtórzeń, 10/10 plików ZIP. ACCEPT_FOR_REPAIR, REWORK/QUEUED, 62/610 DONE, WAITING_UPLOAD 1/4 bez duplikatu. Brak nowych generacji, pełnego QA i nowych potwierdzeń importu. Archiwum diagnostyczne nie do importu. Raport: `docs/wallpapers/audit/2026-12-09/beskidy-ridge-ownership.json`.


## 2026-12-09 — Beskidy: miękka alfa końcówek traw

Lokalna dekompozycja koloru na granicy bliskiego grzbietu i lasu: 5953 piksele miękkiej alfy, w tym 3859 dawniej przypisanych dalszemu planowi. Lokalny donor z tego samego mastera; 0 różnic widocznych pikseli po złożeniu, 0 zmian poza domeną, kompozyt na archiwalnym NIGHT identyczny bajtowo. Obejrzano trzy porównania krawędzi i pełny kompozyt; część źdźbeł i ciągłość dalszego terenu pozostają do naprawy. 7/7 powtórzeń, 12/12 plików archiwum, 12/12 potwierdzeń PR #23–34 (metadane, nie ponowny pełny hash masterów). ACCEPT_FOR_REPAIR, REWORK/QUEUED, 62/610 DONE, WAITING_UPLOAD 1/4 bez duplikatu. Brak nowej generacji, sezonowej separacji, pełnego QA i potwierdzenia importu. Archiwum diagnostyczne nie do importu. Raport: `docs/wallpapers/audit/2026-12-09/beskidy-grass-edge.json`.


## 2026-12-09 — Beskidy: selekcja materiałowa suchych traw

Na podstawie odzyskanego mastera, miękkiej alfy i świeżo obejrzanej fotografii BgPN_chmury.jpg wykonano zachowawczą maskę pewności suchych źdźbeł: 222198 pikseli niezerowych, 46902 z wagą ≥192/255, 6323 piksele w trzech chronionych domenach skał. Lokalna próba zmiany barwy: 196171 pikseli, 0 zmian poza maską, 0 zmian alfy. Obejrzano pełny kompozyt na archiwalnym NIGHT, maskę i detal. To nie pełna separacja roślinności ani gotowy sezon; brak wiarygodnego donora neutralnego gruntu i ciągłego zasłoniętego terenu. 6/6 powtórzeń, 10/10 plików ZIP, 31/31 plików wcześniejszych archiwów, 12/12 receipt PR #23–34 (metadane, bez ponownego pełnego SHA-256 wszystkich masterów), 2/2 blob REF/camera zgodne. ACCEPT_FOR_REPAIR / REWORK / QUEUED, 62/610 DONE, WAITING_UPLOAD 1/4 bez duplikatu. Następna praca wymaga zarejestrowanego donora lub celowanej naprawy artystycznej; bez niego wybierz niezależną scenę zamiast kolejnej korekty maski. Nie zmieniono runtime, agenta, harmonogramu ani statusów DONE. Raport: `docs/wallpapers/audit/2026-12-09/beskidy-material-confidence.json`. Diagnostyczny ZIP nie do importu.


## 2026-12-09 — Karkonosze: odzyskany pierwszy master Śnieżnych Kotłów

Odzyskano rzeczywisty PNG RGB 1672×941, 3235566 B, pełny odczyt i SHA-256, porównano z rzeczywistą fotografią kanoniczną. Jeden kocioł, granitowe ściany, piargi, kosodrzewina i stacja na górnym prawym grzbiecie. Do miejscowej korekty wieża po niewłaściwej stronie budynku i sylwetka anteny/dachu; szerszy kadr oraz mniejszy udział kosodrzewiny tolerowane przed zamrożeniem. ACCEPT_FOR_REPAIR / REWORK / QUEUED; ZIP sprawdzony bajtowo, WAITING_UPLOAD 2/4, 62/610 DONE, 0 nowych DONE. Brak końcowego QA i nowej generacji w tym przebiegu (odzysk poprzedniej). Brak nowego potwierdzenia importu; aktualne PR sprawdzone w zakresie 15 ostatnich wyników, nie pełne ponowne hashowanie. Raport: `docs/wallpapers/audit/2026-12-09/karkonosze-first-master-recovery.json`.


## 2026-12-09 — Karkonosze: miękka alfa grani i anteny

Natywny master 1672×941 porównano z rzeczywistą fotografią kanoniczną. Usunięto magentę, zachowując 904552 piksele wnętrza bez zmian; 3805 pikseli miękkiej alfy; silna magenta (q>40) 361→0 względem twardego klucza. Domena anteny: 73→509 pikseli niezerowych, ciągłość cienkiej anteny zachowana w kompozycie, nie jest to korekta geometrii. Obejrzano porównanie i kompozyt na archiwalnym runtime NIGHT. 8/8 powtórzeń, 9/9 plików diagnostycznego ZIP, 2/2 oczekujących oryginałów ZIP zgodne z manifestami. ACCEPT_FOR_REPAIR / REWORK / QUEUED; 62/610 DONE, WAITING_UPLOAD 2/4, brak nowych PR i DONE. Następnie lokalna korekta wieży/dachu, separacja skał, kosodrzewiny i gruntu. Brak pełnego audytu produkcyjnego, readback binarnego, dziennego nieba i potwierdzenia importu. Archiwum diagnostyczne nie do importu. Raport: `docs/wallpapers/audit/2026-12-09/karkonosze-skyline-matte.json`.


## 2026-12-09 — Karkonosze: lokalna rejestracja stacji nadawczej

Odzyskano wygasłą dzierżawę po zakończeniu poprzednich przebiegów. Obejrzano źródłowy master i kanoniczną fotografię Śnieżnych Kotłów. Z dwóch wariantów wydzielonej architektury wybrano V2: wieża po lewej stronie dachu, skrócona przesadna antena, rejestracja do zachowanego grzbietu. 3689 zmienionych pikseli, 0 zmian poza domeną, 0 różnic widocznych pikseli po złożeniu wydzielonych warstw, 0 nakładania. 12/12 powtórzonych plików i 10/10 plików diagnostycznego ZIP. Nadal do dopracowania bryła dachu i styk z terenem; następnie podział skał, gruntu i roślinności. ACCEPT_FOR_REPAIR / REWORK / QUEUED, 62/610 DONE, 2/4 WAITING_UPLOAD bez duplikatów. Bez nowej generacji, pełnego audytu produkcyjnego i potwierdzenia importu. Archiwum diagnostyczne nie do importu; binarny wynik lokalny, nie opublikowany do runtime. Raport: `docs/wallpapers/audit/2026-12-09/karkonosze-broadcaster-registration.json`.


## 2026-12-09 — Karkonosze: rdzenie materiałowe skał i roślinności

V2 bez zmiany geometrii: 167 858 pikseli rdzenia skał, 272 561 bliskiej zieleni z przewagą kosodrzewiny, 141 824 zieleni dna i 527 958 nierozstrzygniętych. Wyłączono 25 461 pikseli z maski kosodrzewiny po kontroli paproci i drzewa liściastego. Zero nakładania i utraty widocznych pikseli, identyczna alfa i architektura; 7/7 powtórzeń i plików ZIP zgodnych. Rdzenie nie są ukończonymi warstwami sezonowymi ani DEPTH. REWORK / QUEUED, 62/610 DONE, 0/49 BASE, 0/49 QA, 2/4 handoff, lease zwolniony. Brak nowej generacji, publikacji binarnej i nowego DONE. Następnie izolacja drzewa liściastego i paproci z miękkimi krawędziami albo nowy zarejestrowany donor gruntu; bez powtarzania progowania i korekt anteny. Raport: docs/wallpapers/audit/2026-12-09/karkonosze-material-ownership.json.


## 2026-12-09 — Karkonosze: lokalne rozdzielenie liści i paproci

Na zachowanym masterze V2 wykonano ręczne adnotacje 62 skupisk liści i 8 osi paproci, z lokalnymi wagami materiałowymi oraz ochroną pnia i skał. V1: 1979 pikseli liści; V2: 6541 pikseli liści, 6276 paproci, 6891 miękkich wag, 5926 pikseli pewnego widocznego rdzenia, w tym 1409 wcześniej przypisanych do zieleni dna i 4517 nierozstrzygniętych. Zmiany tylko w 12817 pikselach próbnej barwy jesiennej, zero zmian poza maską, w chronionym pniu lub alfie. Dokładna rekonstrukcja dotychczasowych widocznych pikseli. Obejrzano źródło, fotografię referencyjną oraz oba warianty, V2 lepszy, lecz niekompletny; nie stanowi gotowej sezonowej warstwy alfa ani rekonstrukcji zasłoniętego gruntu. 12/12 wygenerowanych wyjść odtworzono, 14/14 plików ZIP zgodnych. `QA-20261209-Karkonosze-leaf-ownership.zip` (7294495 B, SHA-256 `1d69cee6217b35feca64c2bf9756be7179ab2395524e1c16184620723bb23bf5`) lokalny, nie do importu. ACCEPT_FOR_REPAIR / REWORK / QUEUED; następna metoda wymaga nowego dopasowanego donora lub ograniczonej edycji artystycznej ukrytego gruntu i pełnych konturów; jeśli brak, przejść do innej sceny, bez powtarzania progowania. Sprawdzono rzeczywisty packer i klasy runtime; żadnych zmian kodu ani produkcyjnego eksportu. 62/610 DONE, 53 REWORK, 494 TODO, 1 REVIEW, BASE 0/49, QA 0/49, 2/4 aktywne handoffy; brak nowych PR po #34, nowych generacji, transferów i odbiorów. Lease zwolniony. Raport: `docs/wallpapers/audit/2026-12-09/karkonosze-leaf-ownership.json`.


## 2026-12-09 — Puszcza Białowieska: odzyskanie pierwszego mastera

Odzyskano oryginał RGB 1672×941, 4 043 687 B, SHA-256 `7358cc36dff8e5a287225e4f73294fd205b6b541899b91d7ff0138710bfbe659`. Obejrzano oryginał oraz rzeczywistą fotografię J. Karczmarza (2010), alternatywny kadr przed zamrożeniem. ACCEPT_FOR_REPAIR: rozpoznawalny starodrzew, złamany pień, martwe drewno, mech i runo; pień mniej rozfragmentowany i kadr szerszy niż referencja, bez wady krytycznej. Następnie wydzielenie martwego drewna, mchu, runa, żywych pni i przesłon oraz rekonstrukcja gruntu; bez wymyślania nieba, wody i zabudowy. ZIP `DriveDeck-20261209T2159-bialowieza-first-master.zip` (3930853 B) z manifestem i niezmienionym oryginałem, CRC i pełne porównanie bajtów PASS. WAITING_UPLOAD / REWORK / QUEUED; 3/4 aktywne przekazania; lease zwolniony. 62 DONE / 54 REWORK / 1 REVIEW / 493 TODO; BASE/QA 0/49. Brak nowych PR po #34, nowych generacji w tym przebiegu, produkcyjnego QA i potwierdzenia importu. Runtime: 33 eksperymentalne ID; bez zmian agenta, kodu i harmonogramu. Raport: `docs/wallpapers/audit/2026-12-09/bialowieza-first-master-recovery.json`.


## 2026-12-10 — Beskidy i Karkonosze: odbiór przekazań z telefonu

PR #35 i #36: dwa dokładne oryginały (5 538 111 B) przyjęte do dalszej naprawy, 6/6 niezależnych SHA-256 plików z receipt, 2/2 pary REF/camera, 8/8 pełnych odczytów na main dff062e6dc9d15bbe0dbd82d0ea5075762295bf6 zgodnych bajtowo z PR. Obejrzano JPEG obu kandydatów; zachowano wcześniejsze decyzje artystyczne i nowsze lokalne poprawki. WAITING_UPLOAD → REVIEWED, kolejka 3/4 → 1/4; Białowieża pozostaje oczekująca. BASE nadal REWORK/QUEUED, 62/610 DONE, 54 REWORK, 493 TODO, 1 REVIEW, BASE/QA 0/49. Bez nowej generacji, naprawy pikselowej, świeżej inspekcji fotografii, końcowego QA i zmian runtime. Draft PR pozostawiono otwarte. Raport: `docs/wallpapers/audit/2026-12-10/beskidy-karkonosze-intake-reconciliation.json`.

## 2026-12-10 — Białowieża: widoczne martwe drewno i mech

Oryginał RGB 1672×941 ponownie odczytany, SHA-256 7358cc36dff8e5a287225e4f73294fd205b6b541899b91d7ff0138710bfbe659, pełna zgodność z ZIP i rejestrem; obejrzano rzeczywisty master i fotografię referencyjną. Pięć obrysów, siedem obszarów przesłon; V2: 287723 piksele rdzenia (235920 drewno, 51803 mech), 35621 niepewne, brak nakładania i 0 różnic rekonstrukcji. Próbna zmiana tonu poza chronionym obrysem: 0 zmian wewnątrz; nie jest sezonem, kora/mech poza maską wymagają kontroli. 11/11 plików powtarzalnych, 12/12 zgodnych z manifestem ZIP. ACCEPT_FOR_REPAIR / REWORK / QUEUED; 62/610 DONE, 54 REWORK, 493 TODO, 1 REVIEW, BASE/QA 0/49; WAITING_UPLOAD 1/4 bez zmian. Lease zwolniony. Następnie żywe pnie, korzenie i niepewne kontakty, bez generowania ukrytego gruntu z samej maski. Bez nowej generacji, drugiej sceny, produkcyjnego QA i publikacji binarnej. Raport: `docs/wallpapers/audit/2026-12-10/bialowieza-deadwood-ownership.json`.

## 2026-12-10 — Białowieża: widoczne żywe pnie i kontakty korzeni

Master RGB 1672×941, SHA-256 7358cc36dff8e5a287225e4f73294fd205b6b541899b91d7ff0138710bfbe659; obejrzano rzeczywisty master i fotografię Commons. 10 obrysów pni, 2 domeny kontaktu i 9 przesłon liści; 113008 pikseli kory, 5096 kory przy korzeniach, 22230 mchu na żywych pniach, 61286 niepewnych. 0 nakładania na 287723 wcześniej sklasyfikowanych pikseli martwego drewna/mchu i 0 różnic rekonstrukcji. 9/9 powtarzalnych wyników i 10/10 plików ZIP zgodnych z manifestem. ACCEPT_FOR_REPAIR / REWORK / QUEUED; 62/610 DONE, 54 REWORK, 493 TODO, 1 REVIEW, BASE/QA 0/49; WAITING_UPLOAD 1/4 bez zmian, lease zwolniony. Następnie lokalne krawędzie liści/kory; ukryte podłoże wymaga dopasowanego donora. Bez nowej generacji, drugiej sceny, produkcyjnego QA i publikacji binarnej. Raport: `docs/wallpapers/audit/2026-12-10/bialowieza-living-trunks.json`.


## 2026-12-10 — Pojezierze Pomorskie: pierwszy master Jeziora Drawsko

Rzeczywista fotografia Warniłęg–Uraz ponownie obejrzana; nowy oryginalny RGB 1672×941, 2965759 B, SHA-256 3fa0404700e767a2f65843ad610211af5e0037cd09d6e8f4dfa363cb184fb9af. Zachowane dwie lesiste zatoki/cyple, niski horyzont, jezioro, korony i trawiaste zbocze. Szerszy kadr i wyższy horyzont tolerowane przed zamrożeniem; niebo i roślinność wymagają separacji. ZIP DriveDeck-20261210T0157-drawsko-first-master.zip (2824496 B), CRC, manifest i identyczność oryginału PASS. ACCEPT_FOR_REPAIR / REWORK / QUEUED; WAITING_UPLOAD 2/4, lease zwolniony; 62/610 DONE, 55 REWORK, 492 TODO, 1 REVIEW, BASE/QA 0/49. Następnie miękka maska nieba, woda, brzegi i warstwy roślinności. Bez drugiej sceny, produkcyjnego QA i publikacji binarnej. Raport: `docs/wallpapers/audit/2026-12-10/drawsko-first-master.json`.


## 2026-12-10 — Drawsko: ponowne dostarczenie zarejestrowanego oryginału

Odzyskano rzeczywisty master 1672×941 RGB, 2965759 B, SHA-256 3fa0404700e767a2f65843ad610211af5e0037cd09d6e8f4dfa363cb184fb9af. Nowy kontener `DriveDeck-20261210-drawsko-redelivery.zip` (2824496 B, SHA-256 69e24a7608e7d511741f7b9f8af992d14ddc11288f6846e947d129373b44781a), CRC, manifest i identyczność oryginału PASS; ten sam handoff i download_name, bez duplikacji rezerwacji. Poprzedni ZIP niedostępny w bieżącym kontenerze, nowa paczka ma odrębny hash. Białowieża: istniejący ZIP i oryginał ponownie zweryfikowane. REF/camera obu oczekujących masterów 2/2 par zgodnych; brak nowych PR po #36. WAITING_UPLOAD 2/4, lease wolny. 62/610 DONE, 55 REWORK, 492 TODO, 1 REVIEW, BASE/QA 0/49. Nie generowano ani nie naprawiano pikseli; brak nowego odbioru produkcyjnego. Raport: `docs/wallpapers/audit/2026-12-10/drawsko-original-redelivery.json`.

## 2026-12-10 — Drawsko: miękka maska nieba na rzeczywistym masterze

Źródło RGB 1672×941, 2965759 B, SHA-256 `3fa0404700e767a2f65843ad610211af5e0037cd09d6e8f4dfa363cb184fb9af`, CRC i manifest zgodne z HANDOFF. Obejrzano przypiętą fotografię i oba rzeczywiste kompozyty. V2 usuwa jasną obwódkę twardej maski na ciemnym tle, 419679 px całkowicie przezroczystych, 3204 px częściowo przezroczystych, 1121912 px dolnego obszaru i wszystkie nieprzezroczyste RGB bez zmian. Pozostają drobne jasne końcówki z lewej; re-kompozycja na źródłowym kolorze nieba MAE 1.27 → 1.35, więc wybór V2 wynika z widocznej redukcji obwódki, nie idealnej rekonstrukcji. 8/8 PNG powtarzalność i dekodowanie; 12/12 ZIP pełny lokalny odczyt. `QA-20261210-Drawsko-skyline.zip` jest diagnostyczny, nie do importu. ACCEPT_FOR_REPAIR / REWORK / QUEUED; następnie widoczna tafla i brzegi z przesłonami koron. Brak nowych PR po #36; dwa istniejące WAITING_UPLOAD bez zmian, brak nowych generacji, DONE i pełnego QA. Bez publikacji binarnej i runtime. Raport: `docs/wallpapers/audit/2026-12-10/drawsko-skyline-matte.json`.


## 2026-12-10 — Drawsko: maska widocznej tafli jeziora

`region-pojezierze-pomorskie:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Dokładny RGB 1672×941, zachowano oryginał i poprzednią alfę. Pierwsza domena przycięła fragmenty wody przy cyplach; poprawiona domena i maska V2: 230472 px rdzenia, 3392 px częściowych wag, 0 zmian poza maską, 0 nałożenia na niebo, 0 różnic rekonstrukcji RGBA. Obejrzano pełny kompozyt i dwa detale. 6/6 powtórzeń/odczytów PNG, 10/10 wpisów ZIP. Archiwum diagnostyczne `QA-20261210-Drawsko-water.zip` SHA-256 `22e09dbbbce16aff9d011f06549f79b1e661349e6aea502e90398c743e094b71`; nie jest paczką importu. Pozostały mieszane piksele trzciny/wody oraz prześwity w koronach; bez rekonstrukcji niewidocznej wody i bez mapy głębi. Następnie osobna strefa kontaktowa brzegu i przesłon koron. Raport: docs/wallpapers/audit/2026-12-10/drawsko-water-ownership.json. 62/610 DONE, 55 REWORK, 1 REVIEW, 492 TODO; BASE/QA 0/49; dwa oczekujące handoffy; bez nowych generacji. Nie zmieniono runtime, importera ani harmonogramu.


## 2026-12-10 — Drawsko: strefy kontaktowe trzcin i koron z wodą

`region-pojezierze-pomorskie:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Ponownie obejrzano rzeczywisty master i przypiętą fotografię; zachowano oryginał. V1 12411 → V2 9158 px trzcin; 20729 px strefy krawędzi koron, 943 px kandydatów na prześwity wody (bez odbioru produkcyjnego), 5242 px niepewnych. Zachowano 230472 px rdzenia wody, zero zmian poza przydziałem, zero nakładania na niebo, zero różnic rekonstrukcji RGBA. Obejrzano cztery natywne detale i pełny próbny kompozyt; 7/7 powtarzalnych eksportów, 11/11 wpisów ZIP odczytanych. `QA-20261210-Drawsko-contact.zip` SHA-256 `ff825c539d0c83532ba117caafc2c6ee3ba40617e14fcf14b5cde090c617698b` — diagnostyka, nie import. Następnie nowa metoda rekonstrukcji zasłoniętej wody z dopasowanego dawcy z tej sceny albo niezależny BASE; nie powtarzać progów. Hiellego HOLD bez nowego wejścia. 62/610 DONE, 55 REWORK, 1 REVIEW, 492 TODO; BASE/QA 0/49; dwa istniejące WAITING_UPLOAD. Packer i kod runtime odczytane, bez zmian. Brak nowej generacji, publikacji binarnej i pełnego QA. Raport: `docs/wallpapers/audit/2026-12-10/drawsko-shore-crown-contact.json`.


## 2026-12-10 — Białowieża i Drawsko: odbiór intake #37/#38

Dwa dokładne oryginały RGB z Termuxa zapisano jako kandydatów na main `fe0e9a2a6cc4e7cc33a7362fe47dc895e44634a3`. Niezależne SHA-256 6/6 danych receipt, 8/8 pełnych odczytów main identycznych z PR, 2/2 pary REF/camera i 2/2 lokalne oryginały. Obejrzano oba JPEG; zachowano wcześniejszą ocenę referencji i wszystkie dowody napraw. ACCEPT_FOR_REPAIR / REWORK / QUEUED; HANDOFF REVIEWED, kolejka 2/4 → 0/4. 62/610 DONE, 55 REWORK, 1 REVIEW, 492 TODO; BASE/QA 0/49. Bez nowych generacji, napraw pikselowych i produkcyjnego QA. PR pozostawiono jako draft. Raport: `docs/wallpapers/audit/2026-12-10/bialowieza-drawsko-intake-reconciliation.json`.


## 2026-12-10 — Drawsko: ograniczona rekonstrukcja wody za koronami

- region-pojezierze-pomorskie:BASE: 15 737 pikseli roboczego podkładu z rzeczywistej tafli tej samej sceny; zachowano 230 472 piksele rdzenia i identyczny kompozyt RGBA (0 różnic). V1/V2/V3 sprawdzone; V3 ogranicza kolorowe obwódki względem V2, ale odsłonięty podkład nadal ma widoczne szwy. HOLD tej metody, zachować master ACCEPT_FOR_REPAIR. Bez zamrożenia kamery i BASE DONE. Następne niezależne TODO: Żuławy, Dolina Wisły, Mazowsze (REF DONE). Raport: `docs/wallpapers/audit/2026-12-10/drawsko-bounded-backing-water.json`; ZIP diagnostyczny 10/10, nie do importu. 62 DONE / 55 REWORK / 1 REVIEW / 492 TODO; 0/4 aktywnych handoffów.


## 2026-12-10 — Żuławy: odzyskany master Palczewa

`region-zulawy:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Odzyskano rzeczywisty PNG RGB 1672×941 z przerwanej generacji, ponownie obejrzano zdjęcie Pomorskie.eu i master. Rozpoznawalny holender, uszkodzone resztki skrzydeł, ceglany portal, płaskie pola. Niższy kadr tolerowany; portal wymaga uproszczenia i korekty otworu, następnie miękka maska nieba i separacja roślinności. ZIP z identycznym oryginałem, manifest i SHA-256 PASS, HANDOFF WAITING_UPLOAD 1/4; lease zwolniony. 62 DONE / 56 REWORK / 1 REVIEW / 491 TODO, BASE/QA 0/49. Bez nowej generacji w przebiegu odzyskania, pełnego QA i publikacji binarnej. Raport: `docs/wallpapers/audit/2026-12-10/zulawy-first-master.json`.


## 2026-12-10 — Żuławy: odwracalna maska nieba V2

Raport: docs/wallpapers/audit/2026-12-10/zulawy-sky-matte.json — ACCEPT_FOR_REPAIR / REWORK / QUEUED. V2: 699128 transparentnych, 6470 częściowych, 867754 nieprzezroczystych pikseli; 0 zmian RGB nieprzezroczystych i poniżej y491. Obejrzano faktyczne kompozyty dzienne/nocne i trzy krawędzie; słabsza obwódka, pozostały końcówki liści/horyzont. 8/8 powtórzeń i 9/9 odczytów archiwum. Oryginał i WAITING_UPLOAD bez zmian, 1/4 aktywnych; 62/610 DONE, 0 nowych BASE/QA. Następnie lokalna korekta portalu lub niezależna Dolina Wisły (kanoniczne zdjęcie ponownie obejrzane). Bez publikacji binarnej, bez zmian runtime/agent/harmonogram.


## 2026-12-10 — Dolina Wisły: odzyskany master

`region-dolina-wisly:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED; HANDOFF WAITING_UPLOAD. Obejrzano oryginał i kanoniczne zdjęcie Polityka/Pulsar. Dwa połączone ramiona, zielona wyspa, łachy i łęgi; alternatywny niższy kadr, większe zadrzewienie wyspy i łachy z prawej tolerowane przed zamrożeniem. PNG RGB 1672×941, SHA-256 i pełny odczyt ZIP PASS; lease zwolniony. 62 DONE / 57 REWORK / 1 REVIEW / 490 TODO; BASE/QA 0/49; 2/4 aktywnych handoffów. Następnie separacja nieba, wody, piasku i roślinności lub niezależna scena. Bez nowej generacji, napraw pikselowych i produkcyjnego QA. Raport: `docs/wallpapers/audit/2026-12-10/wisla-first-master.json`.


## 2026-12-10 — Dolina Wisły: odwracalna alfa horyzontu V2

Oryginał SHA-256 `982f33ff629477abb58d95a9dba33d76e8e05015fbf800ef7b67071d09e1054e` zgodny z ZIP, ponownie obejrzano kanoniczną fotografię. V2: 296298 przezroczystych, 5711 częściowo przezroczystych, 1271343 nieprzezroczystych pikseli; 0 zmian RGB nieprzezroczystych i poniżej y=195. Modelowy MAE krawędzi 4,315 → 1,879; 9/9 powtórzeń PNG i 11/11 plików manifestu. Kompozyty jasnego i ciemnego nieba sprawdzone; ciemny to test krawędzi, nie nocne oświetlenie. ACCEPT_FOR_REPAIR / REWORK / QUEUED; oryginalny WAITING_UPLOAD bez zmian, 2/4 aktywne. 62 DONE / 57 REWORK / 1 REVIEW / 490 TODO; 0 nowych DONE. Raport: `docs/wallpapers/audit/2026-12-10/wisla-skyline.json`. Następnie osobne maski wody, piasku i roślinności lub niezależny master Mazowsza. Brak nowej generacji, binarnej publikacji i finalnego QA.


## 2026-12-10 — Mazowsze: odzyskanie pierwszego mastera

Odzyskano oryginał RGB 1672×941, 3392976 B, SHA-256 `9286a93561a1cccf5732dafab9eb81afc405cd002d6b3bfad5382dcb2d198b03`. Obejrzano kanoniczne zdjęcie OKO.press i master: głowiaste wierzby, polna droga, otwarte pola. Szerszy kadr i rzadsze pędy tolerowane. ACCEPT_FOR_REPAIR / REWORK / QUEUED; ZIP `DriveDeck-20261210T1503-mazowsze-first-master.zip` (3311773 B) z manifestem i pełnym odczytem PASS, WAITING_UPLOAD, lease zwolniony. 3/4 aktywne; 62/610 DONE, 58 REWORK, 1 REVIEW, 489 TODO; 0 nowych DONE. Następnie alfa gałązek, liście, pnie i styk korzeni z trawą. Brak nowego PR po #38, nowej generacji, pełnego QA i publikacji binarnej. Raport: `docs/wallpapers/audit/2026-12-10/mazowsze-first-master.json`.

## 2026-12-10 — Mazowsze: alfa cienkich pędów V2

region-mazowsze-20261210T1655Z-branch-matte-v2: ACCEPT_FOR_REPAIR / REWORK / QUEUED. Dokładny RGB z oryginalnego ZIP, ponownie obejrzana fotografia OKO.press. V2: 438940 przezroczystych, 85928 częściowo przezroczystych, 1048484 nieprzezroczystych pikseli; 0 zmian 538798 chronionych pikseli i nieprzezroczystego RGB. Modelowy błąd krawędzi 4.513 -> 1.973, nie jest niezależnym QA alfy. Nadal jasne obwódki drobnych liści i horyzontu. Archiwum diagnostyczne QA-20261210-Mazowsze-branch-matte.zip, SHA-256 68d1cd6ebc6e6cd0959bf6d3784eca58c08103425c28f9fa4c4e79a3655a1684, 8/8 powtarzalnych PNG, 13/13 weryfikacji manifestu. Brak publikacji binarnej i produkcyjnego QA. Oryginał nadal WAITING_UPLOAD; 3/4 aktywne. Assets-v1 62/610 DONE, 58 REWORK, 1 REVIEW, 489 TODO; BASE/QA 0/49. Brak nowych PR po #38, generacji i DONE; Hiellego HOLD. Dzierżawa zwolniona. Raport: docs/wallpapers/audit/2026-12-10/mazowsze-branch-matte.json.


## 2026-12-10 — Dolina Wisły: rdzenie materiałowe V3

Pilot `region-dolina-wisly:BASE`: rzeczywisty master 1672×941, SHA-256 `982f33ff629477abb58d95a9dba33d76e8e05015fbf800ef7b67071d09e1054e`, wcześniejsza mata nieba V2. Obejrzano źródło, przypiętą fotografię i wyniki V1–V3. Wybrano V3: po progowaniu pewności i lokalnej rejestracji wnętrza wody 375 942 px wody (+14 335 względem V2), 77 743 px suchego piasku, 15 458 px mokrego piasku, 352 589 px roślinności. 254 536 px w obszarze pilota pozostaje nierozstrzygnięte. 0 nakładających się pikseli; rzeczywiste złożenie pięciu domen na jasnym i ciemnym tle bez zmian względem wcześniejszej RGBA; 20/20 PNG powtarzalnych bajtowo, 22/22 wpisów archiwum zweryfikowanych. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-10/wisla-material-ownership.json). `ACCEPT_FOR_REPAIR / REWORK / QUEUED`; to maski rdzeni, nie finalna separacja ani głębia. Zachowano oryginalny master i handoff. Dalej lokalna rejestracja stref przejściowych piasku i odbić, przesłony i roślinność. Bez nowych DONE, QA, generacji i handoffów; 62/610 DONE, 0/49 BASE DONE, 3/4 aktywne przekazania. Pakiet diagnostyczny `QA-20261210-Wisla-material-ownership.zip` (SHA-256 `3fc0beff5272bc410466b467683fd9cbb4a0d29de56104963959658700f0e9f7`) nie jest paczką importera. Brak binarnej publikacji; nie zmieniono runtime, agenta, ochrony main ani harmonogramu.


## 2026-12-10 — Dolina Wisły: odzyskana iteracja brzegu, rdzenie V4

`region-dolina-wisly:BASE`: odzyskano wygasłą dzierżawę, sprawdzono dokładne bajty mastera, V3 i V2 maty nieba oraz obejrzano zdjęcie referencyjne i kompozyty. W kontrolowanym obszarze 164 663 px V4 dodał 3 462 px suchego i 1 286 px mokrego piasku bez zmiany wcześniejszych etykiet. Nierozstrzygnięte 83 587 → 78 839 px. V5 nie wybrano (rozrost mokrego piasku w płytką wodę). Pięć rozłącznych masek, rekonstrukcja i jasna/ciemna kompozycja identyczne pikselowo z V2 foreground; 12 powtarzalnych PNG, 19 plików archiwum sprawdzonych SHA-256. To diagnostyka, nie BASE DONE ani pełne QA. Oryginał WAITING_UPLOAD bez zmian, 3/4 przekazania; 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE, 0/49 QA. Dzierżawa zwolniona. Zachować V4 i oryginał; nie powtarzać V5, następnie lokalne kontury kontaktu wody, refleksy i przesłony lub inna wykonalna scena. DNS lokalny nadal niedostępny, brak publikacji binarnej. [Raport](/docs/wallpapers/audit/2026-12-10/wisla-shoreline-recovery.json).

## 2026-12-10 — Mazowsze, miejscowa korekta barwy gałęzi

`region-mazowsze:BASE`: V3 jako opcjonalna korekta RGB przy niezmienionej alfie V2. Zweryfikowany oryginał i V2, ponownie obejrzana fotografia oraz kompozyty na jasnym i ciemnym tle. 19 090 pikseli częściowej alfy zmienionych; 0 zmian alfy, nieprzezroczystych pikseli i dolnego krajobrazu. Wskaźnik ważonego nadmiaru niebieskiego względem lokalnego donora 6,982 → 3,513; błąd modelowej rekonstrukcji na obszarze korekty 2,999 → 4,139 (kompromis, nie dowód prawdziwej alfy). V4 niewybrany (większy błąd 8,200). Nadal jasne obwódki cienkich pędów; nie powtarzać tej samej metody, następnie lokalne wspólne oszacowanie pokrycia i koloru lub separacja drewna/liści. Zachować V2 i oryginał. ZIP diagnostyczny `QA-20261210-Mazowsze-local-color.zip` 19 037 106 B, SHA-256 `cd86576f8202ac608ea9ae754f9bad1bc3f1b854778833aae7ddcd99cda41ca7`, 8/8 PNG i 11/11 wpisów odczytanych. Raport: `docs/wallpapers/audit/2026-12-10/mazowsze-local-color.json`. Brak nowego PR po #38, 3/4 handoffy, 62/610 DONE, 0 BASE/QA, brak publikacji binarnej. Lease zwolniony, ACCEPT_FOR_REPAIR / REWORK / QUEUED.



## 2026-12-10 — Żuławy, Dolina Wisły, Mazowsze: odbiór przekazań #39–41

Trzy oryginały RGB (8 716 631 B łącznie) z Termuxa, 12/12 pełnych plików SHA-256, 9/9 zgodnych z receipt i jego przypiętą rewizją, 3/3 par REF/camera. Obejrzano faktyczne JPEG review; zachowano poprzednią ocenę referencji i najlepsze wersje. Zapisano 12 plików wyłącznie w candidates/ na main `e76e2fff99a9a483491e1dd17231bb847499fd99`; pełny odczyt 12/12 bajtowo identyczny z PR. HANDOFF REVIEWED, 3/4 → 0/4 aktywnych; BASE nadal ACCEPT_FOR_REPAIR / REWORK / QUEUED, bez zmiany planów napraw i historii. Żuławy: miejscowa naprawa otworu portalu; Wisła: kontury styku wody i piasku, zachować V4; Mazowsze: wspólna estymacja koloru/alfa lub separacja drewna i liści, zachować V2 oraz opcjonalne V3. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE DONE, 0/49 QA, bez nowych generacji i napraw pikselowych. Nie zmieniano runtime ani agenta; PR pozostają otwarte. Lokalny DNS nadal niedostępny, transport kandydatów przez istniejący Termux i obiekty GitHub działa. Zdjęć referencyjnych nie otwierano ponownie w tym przebiegu; wcześniejsza ocena zachowana dzięki zgodności źródeł. Raport: `docs/wallpapers/audit/2026-12-10/zulawy-wisla-mazowsze-intake-reconciliation.json`.


## 2026-12-10 — Dolina Wisły, kontur wąskiego kanału V6

`region-dolina-wisly:BASE`: ponownie odczytano pełne 2 452 997 B oryginału z przypiętego main (SHA-256 zgodny z lokalnym hashlib i receipt) i obejrzano rzeczywiste zdjęcie referencyjne oraz kompozyty przed/po. Ręcznie obrysowany, konserwatywny obszar 3 367 px, tylko uprzednio nieprzypisane i nieprzezroczyste piksele: +543 px wody (375 942 → 376 485); 282 wcześniejsze etykiety innych klas zachowane. 0 zmian wcześniejszych etykiet lub poza obszarem, 0 różnic rekonstrukcji RGBA i jasnej/ciemnej kompozycji. V6 jako odwracalna poprawka, oryginał i V4 zachowane; dokładny delta 85 przedziałów w raporcie. ZIP diagnostyczny 6 307 228 B, 11/11 plików SHA-256. Brak nowych PR po #41; 0/4 aktywne handoffy; 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO, BASE i QA 0/49. Brak nowej generacji, publikacji binarnej i pełnego QA. Lease zwolniony. Następnie ocenić wcześniejsze klasy w kontakcie z wodą i rzeczywiste odbicia albo przejść do niezależnego zadania, bez ponawiania wzrostu V5. [Raport](/docs/wallpapers/audit/2026-12-10/wisla-channel-contour.json).


## 2026-12-11 — Mazowsze, rdzenie drewna i liści V2

`region-mazowsze:BASE`: pełny odczyt 3 392 976 B mastera i SHA-256 zgodny z lokalnym hashlib. Ponownie obejrzano zdjęcie referencyjne i natywny master. Nowa metoda: ręczne lokalne obrysy pnia i pędów, osobne zaznaczenia liści, klasy tylko na nieprzezroczystych pikselach V2. V1 nie wybrano z powodu niepewnych prawych odcinków. V2: 71 289 px drewna, 1 137 px liści, 1 061 986 widocznych nierozstrzygniętych; 7 polilinii, 12 domen liści. Zero nakładania i zmian rekonstrukcji RGBA oraz kompozytów na dwóch tłach. Nie jest to pełna maska sezonowa ani TRUNKS. Dokładne kontury i reguły odtwarzania zapisane w raporcie; ZIP diagnostyczny 17 851 111 B, 15/15 plików SHA-256, 12 PNG bez różnic pikseli po ponownym kodowaniu. Bez nowej generacji, publikacji binarnej i końcowego QA. Nadal 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE i QA DONE, 0/4 aktywne handoffy; lease zwolniony. Następnie osobne przesłony korzeni i mieszane krawędzie liści lub niezależna scena (Żuławy / inny wykonalny materiał). [Raport](/docs/wallpapers/audit/2026-12-11/mazowsze-wood-leaf-ownership.json).


## 2026-12-11 — Mazowsze, kontakt korzeni i roślinności V2

`region-mazowsze:BASE`: rzeczywisty master i fotografia referencyjna ponownie obejrzane, pełny odczyt SHA-256 oryginału z main zgodny z lokalnym hashlib. Ręczne obrysy pięciu widocznych fragmentów korzeni dwóch najbliższych wierzb oraz 11 miejsc przedniej roślinności. V2: +4 124 px drewna i +2 399 px przesłon roślinnych; 0 zmian wcześniejszych etykiet, poza domeną i w rekonstrukcji RGBA/dwóch kompozytach. V1 szerszy, nie wybrany ze względu na mniej pewne zielone krawędzie. Tylko lokalne rdzenie, nie pełne DEPTH/TRUNKS; brak ukrytej geometrii. ZIP diagnostyczny 17 524 667 B, 18/18 SHA-256, 16 PNG bez różnic przy ponownym kodowaniu. Niezależnie ponownie odczytano pełne bajty Żuław (2 870 658 B, SHA-256 zgodny) i fotografię Palczewa: otwarty prosty ceglany portal, nie dekoracyjny szczyt z drzwiami; źródło nadal niezamontowane w lokalnym kompozytorze, edycja artystyczna nie została wykonana. Brak nowej generacji, handoffu, publikacji binarnej i produkcyjnego QA. Nadal 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE i QA DONE, 0/4 aktywne handoffy; lease zwolniony. [Raport](/docs/wallpapers/audit/2026-12-11/mazowsze-root-contact.json).

## 2026-12-11 — odzyskanie dokładnych foreground V2 Wisły i Mazowsza

Odtworzono brakujący lokalnie foreground i alfę Wisły V2 z rozłącznych partycji V4 i V6 (0 różnic RGBA; zgodność SHA-256 obu PNG z wcześniejszym raportem). Partycje korzeni/roślinności Mazowsza odtwarzają dokładnie V2 (0 różnic RGBA); zachowano oryginalne pliki foreground i alpha. Zweryfikowano 4 archiwa i 61 wpisów manifestów, 4/4 SHA-256 wyjść względem istniejących raportów. Nowy ZIP diagnostyczny, nie handoff: `QA-20261211-Wisla-Mazowsze-foreground-recovery.zip` (5 636 257 B). Usunięto zależność lokalnej kontroli od brakującego archiwum Wisla-skyline; oryginalny RGB nie został odzyskany do kompozytora. Bez nowej oceny artystycznej, generacji, publikacji binarnej i DONE. Zachowano wszystkie statusy i historię. Raport: `docs/wallpapers/audit/2026-12-11/wisla-mazowsze-foreground-recovery.json`.


## 2026-12-11 — Wisla, rozstrzygniecie konfliktu woda / mokry piasek V7a

`region-dolina-wisly:BASE`: rzeczywisty odzyskany foreground V2, SHA-256 1d8f08ff3b725b91561b9f5a059ccea53f1fc4e8e276b6631b3827392e276fb6; ponownie obejrzano kadr referencyjny. Z 282 kolizyjnych pikseli wszystkie mialy klase mokrego piasku. V7a: 136 lokalnie rozpoznanych pikseli wody (V7b: 128); zachowano 146 niepewnych. Woda 376485 -> 376621 px; mokry piasek 16744 -> 16608 px; 0 zmian poza konfliktem, 0 roznic RGBA i obu kompozytow. 7/7 PNG po ponownym odczycie, 13/13 plikow ZIP. Dokladne odwracalne zakresy w [raporcie](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-11/wisla-channel-contact-conflict-v7a.json). Wczesniejszy master zachowany, bez zamrozenia kamery, bez publikacji binarnej i bez nowego DONE. Kolejka 0/4, lease zwolniony. Dalsza praca: niezalezna korekta artystyczna / nowy dowod granic szerszej strefy, nie powtarzac tego samego progu. Brak natywnego RGB lokalnie i koncowego QA. Agent i runtime bez zmian.


## 2026-12-11 — Wisla / Mazowsze protected viewport pilot

Two exact recovered native foreground V2 sources; source archive 6/6, alpha equality 2/2; reopened actual reference photographs. 16 actual diagnostic composites (four viewport sizes, two scenes, two placements), PNG roundtrip 16/16, archive 20/20. Wisla 1920x720: horizon ROI 0->100%, island 79.38->100%, sandbar core 100->64.48%; 1600 horizon 51.18->100% without loss of measured island/sandbar cores. Mazowsze 1920 head 78.77->100%, roots preserved; 1024x768 head 82.93->100%, roots 77.7->100%, road ROI remains 100%. Provisional protected crop only; not final camera, no runtime or BASE promotion; no new generation, full audit, binary publication or QA. Keep prior masters and masks. Next independent art correction Zulawy/Hiellego on changed source or broader source-specific mask/geometry repair; do not repeat viewport diagnostic without new measured UI/source. [Report](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-11/regional-protected-viewport.json). 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO, BASE and full QA 0/49, handoffs 0/4, lease released.


## 2026-12-11 — Zulawy: portal registration and edit domain

`region-zulawy:BASE`: actual full RGB 2,870,658 B, SHA-256 matches Termux receipt, native connector PNG decode and real Pomorskie.eu photograph reopened. New exact registered 380x240 crop at (1040,630), 28,884 masonry / 4,733 arch interior / 1,968 door / 5,109 transition pixels; 40,694 total edit pixels (2.59% full canvas). Exact source crop and overlay visually inspected; zero overlay changes outside edit domain. Independent Python replay raw SHA-256 2/2; optimized mask PNG roundtrip 2/2. Keep exact original, no art edit; next bounded correction of simple open arch and mound contact, no repeat mask registration absent geometry change. [Report](docs/wallpapers/audit/2026-12-11/zulawy-portal-registration.json). No new generation/handoff/DONE, full QA not run. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; lease released, active handoffs 0/4. No runtime or agent changes.


## 2026-12-11 — Mazowsze, rdzenie materiału drogi V2

`region-mazowsze:BASE`: actual reference and exact recovered foreground viewed; V2 conservatively assigns 76,368 soil and 4,832 grass pixels, retains 27,883 opaque unclassified corridor pixels. Earlier wood/leaf/root/plant labels unchanged; exact RGBA reconstruction and two diagnostic composites; 15/15 repeat PNGs, 24 source manifest members, 17 archive members verified. [Report](docs/wallpapers/audit/2026-12-11/mazowsze-road-material.json). Local diagnostic archive only; no new generation, handoff, BASE DONE or final QA. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; lease released, active handoffs 0/4. No runtime or agent changes. Next: resolve mixed boundaries when actual source available; prioritize independent Zulawy/Hiellego art correction.


## 2026-12-11 — Wisla / Mazowsze, miekkie maski podatnosci na zamoczenie V2

Dwa rzeczywiste odzyskane foreground V2 i przypiete etykiety, ponownie obejrzane fotografie referencyjne. V2 (5 px wewnetrzny smoothstep) zamiast twardej V1: Wisla 97 813 px rdzeni piasku, Mazowsze 76 368 px rdzeni gruntu; maksymalny skok maski 163 -> 49 oraz 194 -> 58, skoki >80: 42 014 -> 0 i 4 594 -> 0. Zero zmian alfy i poza zatwierdzonymi rdzeniami; rzeczywiste suche/mokre kompozyty, 12/12 PNG powtarzalnych, 2/2 niezalezny replay masek bajtowo, 36/36 zrodlowych i 18/18 wyjsciowych wpisow ZIP. V2 diagnostyczna, nie pelna maska SURFACE; na Wisle widoczne niepelne pokrycie, na Mazowszu pozostaja nieprzypisane strefy drogi. Zachowano wszystkie oryginaly, statusy i zaleznosci. [Raport](docs/wallpapers/audit/2026-12-11/regional-soft-wetness.json) i `scripts/wallpapers/replay_regional_soft_wetness.py`. ZIP lokalny `QA-20261211-regional-soft-wetness.zip` (19 608 168 B); bez publikacji binarnej. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE/QA, 0/4 aktywne handoffy; lease zwolniony. Brak generacji i koncowego QA. Hiellego HOLD, Zulawy brak bezpiecznej izolowanej edycji z pelnym QA; nie powtarzac tego samego przygotowania masek. Agent, runtime i harmonogram bez zmian.


## 2026-12-11 — Mazowsze, dalszy zakret drogi V2

Na rzeczywistym odzyskanym foreground V2 (SHA-256 zgodny z rejestrem), po ponownym obejrzeniu referencji OKO.press, wyznaczono trzy domeny widocznego gruntu i jedna trawe. V1 +1150 px; konserwatywny V2 +841 px (284 grunt, 557 trawa), 105 konfliktow wczesniejszych klas zachowano, 309 nieprzypisanych w domenach. Zero zmian poprzednich etykiet, RGBA i kompozytow jasny/ciemny. 23/23 zrodlowe, 14/14 wyjsciowe wpisy archiwum. Dokladny odwracalny delta 115 zakresow w [raporcie](docs/wallpapers/audit/2026-12-11/mazowsze-track-continuity.json). ZIP lokalny `QA-20261211-Mazowsze-track-continuity.zip` (9 855 980 B), nie handoff. ACCEPT_FOR_REPAIR/REWORK/QUEUED, 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO, lease zwolniony. Brak nowej generacji, drugiej sceny, publikacji binarnej i koncowego QA. DNS nadal niedostepny, nie powtarzac identycznych masek; w pierwszej kolejnosci rzeczywista korekta Zulaw/Hiellego po dostepie do izolowanej edycji. Agent, runtime i harmonogram bez zmian.


## 2026-12-11 — Żuławy: miejscowa korekta cienia w portalu

`region-zulawy:BASE`: rzeczywisty master 2 870 658 B, pełny PNG RGB 1672×941, SHA-256 zgodny z rejestrem; porównano fotografię Pomorskie.eu z oryginałem i dwoma natywnymi wycinkami. V1: wykorzystano teksturę istniejącego cienia sklepienia w obrysie drzwi, 1966 zmienionych pikseli; deski znacznie mniej widoczne, brak zmian poza domeną. V2: 23 494 zmienione piksele; odrzucono z powodu rozciągniętej tekstury pola, szwów i pozostałości muru. Zachowano oryginał i odwracalny V1 [wycinek](../../assets/wallpapers/fixtures/zulawy-portal-local-donor/door-shadow-v1-crop.png), bez awansu BASE. Dalsza korekta łuku i skrzydeł wymaga nowego rzeczywiście zarejestrowanego materiału, nie kolejnego warpowania tego samego dawcy. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Raport: `docs/wallpapers/audit/2026-12-11/zulawy-portal-local-donor.json`. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE, 0/49 pełne QA, 0/4 handoff. Bez nowej generacji, zmian runtime i agenta. Dzierżawa zwolniona. Lokalny pełny master i kompozytor Python niedostępne; nie wykonano końcowego QA.


## 2026-12-11 — Żuławy, pełnokadrowy replay V1 (bez publikacji binarnej)

`region-zulawy:BASE`: rzeczywisty master i zaakceptowany crop V1 odczytane w całości, SHA-256 wejść zgodne. Niezależny pełnokadrowy replay 1672×941 RGB: 1966 zmienionych pikseli, 0 poza poligonem, pełny PNG roundtrip zgodny z hashem pikseli `e46accdb240bc86e160f67a9631695651515503148de8a51cb322037426affef`. Wariant PNG 3349475 B zweryfikowany wyłącznie w pamięci, upload zakończony błędem h2; nie ma nowego trwałego mastera. Zachowano oryginał i opublikowany crop V1, nie ponawiać tej samej drogi transferu bez zmiany możliwości. ACCEPT_FOR_REPAIR / REWORK; kolejny niezależny cel to nowy ograniczony art donor otwartego przejazdu. Brak nowej generacji, pełnego kompozytu, handoff i DONE. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE, 0/49 QA, aktywne handoffy 0. [Raport](docs/wallpapers/audit/2026-12-11/zulawy-full-v1-replay.json).

## 2026-12-11 — Mazowsze: weryfikacja styku drogi i trawy na oryginale

`region-mazowsze:BASE`: pełny master RGB 3 392 976 B z przypiętego commitu, SHA-256 zgodny z receipt. Niezależnie zdekodowany wycinek 31×26 zgodny pikselowo z odzyskanym foreground V2 (806 px). Po oględzinach referencji i powiększeń: 60 px z gruntu do trawy, 44 mieszane do nieprzypisanych, 1 grunt zachowany. 104 zmiany wyłącznie w 105 sporach, 0 różnic rekonstrukcji i dwóch kompozytów. Wariant V3 zachowany jako odwracalna mapa materiałowa, nie warstwa produkcyjna. Nie ponawiać tej lokalnej metody bez nowej geometrii; kolejny priorytet to rzeczywista naprawa artystyczna Żuław/Hiellego lub niezależna scena. Brak nowych generacji, handoff i DONE. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE, 0/49 QA, aktywne handoffy 0. Raport: `docs/wallpapers/audit/2026-12-11/mazowsze-source-contact-v3.json`.


## 2026-12-11 — Skierniewice: replacement master, matte V3

`skierniewice-palac-prymasowski:BASE` — full 2,444,747 B source SHA-256 agrees with Termux receipt. V3 on exact replacement source (not lost earlier original): 607,035 transparent / 4,565 partial / 961,752 opaque; 4,694 sparse RGB corrections, 0 alpha violations on lower ground. Selected-domain key excess reduced to 0; 59 pixels remain elsewhere, visibly in cupola. V3 preferred to V2 after actual shared day/night composite and enlarged edge review. Persisted lossless mask and exact replay RGB delta as candidate fixture only. No final BASE, QA, new generation, handoff, runtime change or geometry freeze. Next action: registered artistic corrections and enclosed aperture work. [Report](docs/wallpapers/audit/2026-12-11/skierniewice-replacement-matte-v3.json).


## 2026-12-12 — Gdynia: miejscowa korekta przebarwień olinowania

`gdynia-dar-pomorza:BASE`: rzeczywista warstwa architecture RGBA 1672×941, pełny SHA-256 zgodny z rejestrem. Obejrzano źródło, fotografię Wamesa i rzeczywiste wycinki przed/po na kanonicznym niebie dziennym/nocnym. Odwracalny V2: 4 339 zmienionych pikseli RGB (2 913 zielonych, 1 426 magenta), 0 zmian alfy i poza wybranymi rekordami; pełny replay delta 47 729 B zgodny z SHA-256. Zachowano oryginalną geometrię, osobną wodę i grunt. ACCEPT_FOR_REPAIR / REWORK / QUEUED; nie jest to finalny BASE. Pozostają przerwane liny, spill poza domeną oraz kadr i pełne kompozyty. Nie ponawiać tej samej metody. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE, 0/49 QA, 0 aktywnych handoffów. Brak nowej generacji, zmian runtime i agenta. Raport: `docs/wallpapers/audit/2026-12-12/gdynia-rigging-despill-v2.json`.


## 2026-12-12 — Gdynia: pełnokadrowa kontrola dzienna V2

`gdynia-dar-pomorza:BASE`: rzeczywiste 5/5 wejść z przypiętego commitu, SHA-256 zgodne. Po odtworzeniu istniejącej korekty RGB złożono w pamięci oba pełne kadry 1672×941 na kanonicznym niebie dziennym z gruntem i osobną wodą. 4 338 różniących się pikseli kompozytu (maks. 159 poziomów kanału), 0 zmian alfy. Obejrzano widoki 836×470: brak widocznej regresji kadłuba/nabrzeża/wody; nadal przerwane liny i przebarwienia platform masztów. Zachować V2, nie powtarzać tej kontroli bez zmiany wejść; następny cel to lokalna naprawa linii/alfa z rzeczywistym odniesieniem kadru. Pełny nocny i natywny QA jeszcze nieprzeprowadzone. REWORK / QUEUED; 0 nowych DONE, generacji i handoffów. Raport: `docs/wallpapers/audit/2026-12-12/gdynia-rigging-fullframe-day-review.json`.


## 2026-12-12 — Gdynia: pełnokadrowa kontrola na niebie nocnym V2

`gdynia-dar-pomorza:BASE`: rzeczywiste 5/5 wejść z przypiętego commitu, pełne SHA-256 zgodne. Po odtworzeniu istniejącej korekty RGB złożono oba pełne kadry 1672×941 na kanonicznym niebie nocnym, z gruntem i osobną wodą. 4 338 różniących się pikseli kompozytu, maks. 159 poziomów kanału, 0 zmian alfy. Obejrzano widoki 836×470: brak widocznej regresji kadłuba/nabrzeża/wody; pozostają słabo widoczne i przerwane liny oraz przebarwienia platform masztów. To diagnostyka kontrastu na nocnym tle, nie finalny render nocny: bez tint, emisji i pogody. Zachować V2 i nie powtarzać tych kontroli bez zmiany wejść. Następny cel: odrębna naprawa linii/alfa/rysunku na udokumentowanym kadrze. REWORK / QUEUED; natywne QA pozostaje otwarte. 0 nowych DONE, generacji i handoffów. Raport: `docs/wallpapers/audit/2026-12-12/gdynia-rigging-fullframe-night-review.json`.


## 2026-12-12 — Uzupełnienie fingerprintów scalonych potwierdzeń intake

PR #24–36: 13/13 pełnych receipt payloads (Base64) z aktualnego main i historycznych head PR identyczne; zgodne Git blob SHA. Obliczono 13 brakujących SHA-256 potwierdzeń i wpisano do HANDOFF (entries[].upload_evidence); 5/5 istniejących fingerprintów PR #37–41 potwierdzono ponownie. Metoda: pamięciowe SHA-256, testy wektorów i istniejące hashe PASS; nie lokalny hashlib. Raport: `docs/wallpapers/audit/2026-12-12/merged-intake-receipt-hash-reconciliation-pr24-36.json`. To wyłącznie weryfikacja metadanych przekazań, bez nowego art/BASE/QA, bez zmiany BACKLOG, CANDIDATES, roadmap, agenta, runtime lub harmonogramu. DNS i dostęp do natywnych plików nadal zablokowane.


## 2026-12-12 — Lublin, trwałe odtworzenie naprawy alfy V2

`lublin-brama-krakowska:BASE`: rzeczywisty master 1672×941, pełny PNG z repo (1 970 611 B, zgodny SHA-256) porównano z obejrzanym zdjęciem Szatera. Odtworzono techniczną naprawę krycia: 802 997 pikseli wnętrza do alpha=255 (667 → 803 664 nieprzezroczystych; 822 099 → 19 102 częściowych), bez zmiany obrysu. Pierwszą próbę RGB (2 047 zmian, maks. różnica kompozytu 141) odłożono z uwagi na ryzyko przyciemnienia autentycznej dachówki. V2 pozostawia 913 wyłącznie bardzo nisko kryjących czerwonych pikseli, przywraca oryginalne RGB 1 134 pozostałych. Pełny PNG V2 2 412 802 B, patch 21 703 B; kompletne SHA-256, PNG CRC/Adler, odtworzenie RGBA 0 różnic i odczyt przed publikacją. Rzeczywiste kompozyty dzienne/nocne w 1672×941, obejrzane panele 418×235; maks. różnica 20/28, brak widocznej regresji geometrii. Zmiana wizualna subtelna, krycie poprawione mierzalnie. Zwieńczenie nadal dotyka górnej krawędzi (13 pikseli), zachować V2 do celowanej naprawy kadru i ponownej rejestracji warstw. ACCEPT_FOR_REPAIR / REWORK / QUEUED, nie BASE DONE. Brak nowej generacji, handoffu, pełnego QA i produkcyjnego audytu/optimize; DNS nadal niedostępny, obróbka i kontrola w alternatywnym środowisku. Oryginał zachowany, runtime i harmonogram bez zmian. Raport: `docs/wallpapers/audit/2026-12-12/lublin-alpha-recovery-v2.json`, master: `assets/wallpapers/candidates/lublin-brama-krakowska-alpha-repair-20261212/repaired-master-v2.png`.


## 2026-12-12 — Bydgoszcz: trwała naprawa alfa V2

`bydgoszcz-spichrze:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Pełny master 2 945 237 B z oryginału 2 438 024 B, 978 995 odzyskanych pikseli krycia i 217 bardzo konserwatywnych korekt RGB, bez zmiany obrysu. Rzeczywiste kompozyty dzienne/nocne, oglądany detal dachu, zgodność 3/3 pełnych plików ze stagingu. Zachowano oryginał. Nadal potrzebna miejscowa korekta łukowego szczytu prawego spichlerza i rozdzielenie roślinności/wody. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-12/bydgoszcz-alpha-recovery-v2.json). Nie jest to BASE DONE; 62/610 DONE, 0/49 BASE, 0/49 QA; brak generacji/przekazań. Natywny audyt i optymalizacja pozostają niewykonane.


## 2026-12-12 — Rzeszów: trwałe odzyskanie maty chroma

`rzeszow-ratusz:BASE` — ACCEPT_FOR_REPAIR / REWORK / QUEUED. Zweryfikowany oryginalny RGB 2 199 922 B; odzyskany RGBA 2 418 323 B, 1672×941. Nowa implementacja wcześniejszej metody w alternatywnym środowisku: 710 914 pikseli przezroczystych, 11 128 częściowych (5 430 odzyskanych z twardego klucza), 851 310 nieprzezroczystych, 1 354 korekty RGB szkła. Błąd rekonstrukcji klucza 6,905 → 2,816 względem twardego klucza; 0 zmian nieobjętego wnętrza i 0 różnic odczytu zakodowanego RGBA. Obejrzano oryginał, odzyskany master, fotografię i panele na płaskim jasnym/ciemnym tle (836×470 każdy); pozostały przebarwienia metalowych elementów i dachu, błędna forma latarni wieży oraz wyposażenie/nasadzenia. Nie jest to identyczna kopia ani dowód przewagi nad wcześniejszą lokalną matą. Zachowano oryginał, wcześniejsze wyniki i statusy. Przed publikacją 2/2 pełne SHA-256 zgodne; brak natywnego audit_assets/optimize i właściwych kompozytów produkcyjnych. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-12/rzeszow-durable-matte-metrics.json). 62/610 DONE, 0/49 BASE, 0/49 QA, bez generacji i nowych handoffów.


## 2026-12-12T16:57Z — Branicki edit-domain pilot

- wallpapers-20261212T1657Z-branicki-edit-domain; input cb53a592f3d6ec075153244a1218dd2e0078e876; lease 909c369281872af637fa04a371519314ff775e36. Open PR 0, active handoffs 0. Exact source matched receipt SHA-256, native PNG 1672×941 RGB, viewed actual original and independent photo.
- Initial polygon overlap 80; corrected to 0. Four source-registered coarse domains, 34 162 guard exclusions, 1 332 484 protected pixels, 0 changes outside overlay, decoded mask SHA-256 equal JS/native Python. Binary staged readback 2/2. [Report](audit/2026-12-12/branicki-edit-domain.json).
- No new art or master change, no production alpha/QA. ACCEPT_FOR_REPAIR, REWORK/HOLD pending actual registered corrective donor. Keep original. No new generation/handoff/DONE. 62 DONE / 58 REWORK / 489 TODO / 1 REVIEW. Lease released; no agent/runtime/automation change.


## 2026-12-12 — Rzeszów: miejscowa korekta metalu latarni

`rzeszow-ratusz:BASE`: 456 lokalnych zmian RGB; alfa i geometria bez zmian; liczba pikseli spełniających kryterium fioletowego zafarbu 456 → 50. Obejrzano rzeczywiste kompozyty shared day/night i detal przed/po. Master, odwracalny patch i raport: docs/wallpapers/audit/2026-12-12/rzeszow-lamp-local.json. ACCEPT_FOR_REPAIR / REWORK / QUEUED; geometria zwieńczenia i drzewa nadal wymagają pracy. Brak nowego DONE, generacji i przekazania. Bez runtime i zmian agenta.


## 2026-12-13 — mgła daleka/bliska, korekta periodyczna zachowująca oryginalne piksele

`shared:FOG_FAR`, `shared:FOG_NEAR`: pełny odczyt 7 rzeczywistych PNG (w tym 3 warstwy Hiellego i nieba day/night), wszystkie SHA-256 zgodne z rejestrem. Wąska korekta brzegowa z przesuniętym oryginałem, zachowane rdzenie 552 960 / 460 800 pikseli, średnia przerwa przy łączeniu na aktywnych wierszach 261,31 → 20,02 px / 495,75 → 0 px. Maks. alfa bez zmian 39/37, różnica na przeciwnych krawędziach 1/255. Nowe PNG 52 727 i 79 324 B. Obejrzano faktyczne kompozyty przed/po na Hiellego oraz porównanie z wcześniejszym V2. V3 jako robocza alternatywa o małej gęstości, V2 nadal mocniejsza (i dokładna zgodność krawędzi). Mgła daleka słaba w dzień, bliska wymaga położenia w głębi, suma alfy rośnie. Nie odzyskano artystycznego archiwum. Cztery pliki w przypiętym commicie staging odczytane w całości, SHA-256 zgodne; JS dekoder/CRC/Adler i bezstratna kompresja nowego rastra, brak pełnego audytu Python/optimize_png_idat.py, brak zatwierdzonego BASE/DEPTH. Kandydaci, nie runtime. 62 DONE / 58 REWORK / 1 REVIEW / 489 TODO; 0/49 BASE, 0/49 QA, 0 aktywnych handoffów; brak generacji, lease zwolniony. Raport: docs/wallpapers/audit/2026-12-13/shared-fog-source-preserving.json.


## 2026-12-13 — odzyskana artystyczna mgła, pilot kontaktu z podłożem

`shared:FOG_FAR`, `shared:FOG_NEAR` — oryginalny master i V2 z archiwum `DriveDeck-P0-artistic-fog-QA.zip`, sześć rzeczywistych historycznych warstw kościoła w Żyrardowie i PKiN. Dwie wersje rozmieszczenia w pionie, bez regeneracji. V2: 4 mapy rozmieszczenia i 8 kompozytów 1672×941 przed/po; 12/12 PNG PASS w archiwalnym fragmencie audytora, 14/14 identycznych plików w ponownym przebiegu, 20/20 członów ZIP zweryfikowanych. Suma alfa odłączonych od gruntu obszarów mgły dalekiej 4 122 590→0 i 2 023 228→0; mgła bliska na górnej fasadzie 8 720 281→0 i 257 931→0 (obszary wyznaczone przez pas V2). Brak przecieków za nieprzezroczystą przesłoną; krawędzie poziome równe. Wizualnie V2 lepiej trzyma się podłoża, ale jest lekka; mgła daleka praktycznie znika za zabudową. FAR HOLD do nowego rzeczywistego wejścia, NEAR QUEUED do zatwierdzonego BASE+DEPTH i prawdziwego renderingu. Zachowano wszystkie poprzednie wersje shared. Diagnostyka lokalna, nie produkcyjne warstwy; brak natywnego transferu do GitHub i pełnego QA. Raport: [shared-fog-ground-contact.json](audit/2026-12-13/shared-fog-ground-contact.json). 62/610 DONE bez zmian, zero nowych BASE/QA/handoffów, lease zwolniony.


## 2026-12-13 — artystyczny deszcz, rozdzielenie skali smug

`shared:RAIN_FINE`, `shared:RAIN_HEAVY`: dwie iteracje na odzyskanym oryginale. V2 zachowuje wszystkie 560 drobnych smug bez zmiany pikseli i 405/780 położeń dużych smug; 375 krótszych zastąpiono rzeczywistymi fragmentami źródłowymi. Długość dużych smug 25–79 → 51–79 px, bez nakładania zakresów z drobnymi 19–50 px. Przy 418×235 na trzech historycznych scenach (kościół, PKiN, Hiellego v4), dzienne piksele zmienione o ≥3 poziomy kanału 16 952→18 295 dla silnego deszczu; noc 27 629→31 609; drobny deszcz bez zmian i nadal słaby w dzień. 60 kompozytów 1672×941, 68/68 PNG PASS w archiwalnym fragmencie audytora, 36/36 identycznych plików replay V2, 24/24 członów ZIP zweryfikowanych, zero przecieków za nieprzezroczystą przesłoną. V1 odłożono z powodu gorszej widoczności fine. Wybrany ciężki V2 ACCEPT_FOR_REPAIR, fine HOLD, heavy QUEUED do zatwierdzonej BASE+DEPTH i faktycznego viewportu. Brak pełnego audytu produkcyjnego i publikacji binarnej; archiwum QA lokalne, nie handoff BASE. 62/610 DONE, 0 nowych BASE/QA/handoffów, lease zwolniony. Raport: [shared-rain-streak-scale.json](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-13/shared-rain-streak-scale.json).


## 2026-12-13 — Spodek: lokalna korekta kopuły świetlika

`katowice-spodek:BASE`: odzyskano dokładne historyczne warstwy field-batch-v1 z archiwum P0 (4/4 zgodnych SHA-256). Na podstawie obejrzanego zdjęcia od strony MCK wykonano dwie ograniczone transformacje istniejącej kopuły. V2 zachowuje obręcz i całą resztę sceny: 13 366 zmienionych pikseli, 0 poza domeną, widoczne piksele kopuły 12 995 → 5 319. Sześć kompozytów 1672×941, dwa warianty powtarzalne, rzeczywista alfa, optymalizacja bezstratna 83 209 B; obejrzano dzień i ciemne tło. V2 ACCEPT_FOR_REPAIR / REWORK / QUEUED; zachowano oryginał. Nadal potrzebne rzeczywiste dopasowanie podpór/ramp, oszklenie kopuły, zatwierdzone BASE+DEPTH i pełny audyt. Wybrany PNG jest lokalny w archiwum diagnostycznym QA-20261213-spodek-skylight.zip; zapisano źródłowo związany skrypt odtwarzający dokładne RGBA, nie publikację pełnego pliku binarnego ani handoff. 62/610 DONE, 0/49 BASE, 0/49 QA, 0 nowych generacji/handoffów; lease zwolniony. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-13/spodek-skylight-repair.json).


## 2026-12-13 — Spodek: lokalna korekta obwódki dachu i świetlika

`katowice-spodek:BASE`: odczytano dokładny wcześniejszy V2 (11/11 plików manifestu archiwum zweryfikowanych) i ponownie obejrzano zdjęcie od MCK. V2 korekty RGB przyjęto do dalszej naprawy: 3 558 pikseli na zewnętrznym konturze, bez zmiany alfy i geometrii; średnia odchyłka chromatyczności względem lokalnego metalu 26,57 → 4,00, maksymalna różnica luminancji 0,554 poziomu kanału. Cztery kompozyty przed/po na zachowanych tłach kontrolnych, 7/7 kontroli archiwalnym check_file, 10/10 plików powtarzalnych i niezależny replay identyczny. Optymalizacja bezstratna 68 296 B. Zachowano oryginał. Kandydat lokalny, nie handoff; skrypt odtwarzający opublikowany, binarny readback i pełny audyt nadal nieprzeprowadzone. Do następnej pracy: rzeczywisty donor oszklenia i podpór/ramp, nie ponawiać tej korekty koloru. Hiellego: dodatkowy odzyskany donor z łukiem ceglanym i bez nawierzchni/poręczy nie pasuje do celu, HOLD bez zmian. 62/610 DONE, 0/49 BASE, 0/49 QA, 0 generacji/handoffów; lease zwolniony. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-13/spodek-roof-edge-repair.json).

## 2026-12-14 — Spodek, ograniczenie kadrowania: utrwalono wcześniejsze porównanie diagnostyczne (bez zmiany mastera) i sprawdzono kod w 38f401e. Przy 1920×720 zmiana początku kadru źródłowego 314→177 zachowuje świetlik; odpowiada przesunięciu ok. 157,3 px na ekranie. `placeInSky` i rysowanie foreground obecnie osobno wywołują `coverBottom`, więc przyszła korekta musi współdzielić transform, także dla obliczeń widoczności Słońca/Księżyca. Android Auto korzysta z tego samego `drawWallpaper`. Nie rozszerzać grafiki wyłącznie dla tej usterki. Brak nowego DONE, generacji, handoffu; pozostaje REWORK. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-14/spodek-viewport-anchor-contract.json).


## 2026-12-14 — Gliwice i Zabrze: usunięto nieaktualną blokadę oczekiwania na intake (wyłącznie metadane)
Pełny odczyt na przypiętym main a94497afabcc968b38a2c21bf96e5a779bcee0b1 potwierdził 6/6 plików z dwóch receiptów Termuxa, zgodne SHA-256 i rozmiary. Oryginały RGB 1672×941: Gliwice 1 777 164 B, Zabrze 2 055 802 B. Handoff REVIEWED; nie wymaga ponownego pobrania. Zachowano historię poprzednich failure_key i REWORK/QUEUED. Faktyczny warunek to nowa zarejestrowana korekta artystyczna i dostęp do natywnego kompozytora/eksportu; brak nowych grafik, DONE i QA. [Raport](audit/2026-12-14/industrial-intake-main-reconciliation.json).


## 2026-12-14 — Bielsko-Biała i Wałbrzych: aktualizacja dowodu intake i planu naprawy
Na przypiętym main f4e36fba6e4d3f3ff915506c0c592be981df98f8 niezależnie zweryfikowano pełne bajty 6/6 plików z receiptów (SHA-256 i rozmiar); oba mastery RGB 1672×941, odpowiednio 2 253 066 B i 2 774 799 B. Obejrzano zgodne z receiptami podglądy JPEG. Bielsko: uzupełniono niezależny dowód pełnego odczytu kandydata z main; Wałbrzych: usunięto przestarzałe oczekiwanie na handoff, wcześniejszy dowód zachowano. Oba REVIEWED, REWORK/QUEUED, bez ponownego transferu; nadal potrzebna odrębna korekta artystyczna i natywny kompozytor. Brak nowych DONE, generacji i QA. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-14/bielsko-walbrzych-intake-main-reconciliation.json).


## 2026-12-14 — Częstochowa i Beskidy: odczyt oryginałów i korekta nieaktualnego warunku intake
Na main `095896a` niezależnie zweryfikowano SHA-256 i rozmiar 6/6 plików z receiptów; mastery RGB 1672×941, odpowiednio 2 240 910 i 2 302 545 B. Obejrzano oba zgodne podglądy JPEG. Częstochowa: uzupełniono brakujący niezależny dowód pełnego odczytu oryginału; Beskidy: usunięto przestarzałe `Existing intake pending` (handoff REVIEWED od 10.12). Zachowano poprzednie decyzje ACCEPT_FOR_REPAIR oraz REWORK/QUEUED. Nie powtarzać transferu, nadal potrzebna nowa korekta artystyczna i rzeczywisty natywny dostęp. Bez nowego DONE, generacji, QA lub handoffu. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-14/czestochowa-beskidy-intake-main-reconciliation.json).


## 2026-12-14 — Mszczonów i Grodzisk Mazowiecki: weryfikacja oryginałów lokalnej kolejki
Na main `283121d` zweryfikowano pełne bajty 6/6 plików z receiptów (SHA-256 i rozmiar), oba mastery RGB 1672×941: 1 641 827 B i 1 900 511 B. REF/camera zgodne z przypiętym źródłem. Obejrzano podglądy JPEG; wcześniejsze ACCEPT_FOR_REPAIR zachowane. Usunięto przestarzały warunek oczekiwania na intake dla Grodziska; oba handoffy REVIEWED, BASE REWORK/QUEUED, bez ponownego transferu. Potrzebne nowe wejście artystyczne i natywny kompozytor; bez nowych grafik, korekt pikseli, DONE lub pełnego QA. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-14/local-churches-intake-main-reconciliation.json).


## 2026-12-14 — remaining regional repair routing

Three stale NEW_BASE routes corrected to REPAIR_EXISTING: region-zulawy, region-dolina-wisly, region-mazowsze. 18/18 immutable object IDs and lengths match prior verified main; prior SHA-256 evidence retained, fresh full hash attempt failed RPC. No pixel repair, no new handoff, no new DONE. 62/610 DONE, 0/49 BASE, 0/49 QA. [Audit](audit/2026-12-14/remaining-regional-repair-routing.json).


## 2026-12-15 — Wiskitki: nowa metoda naprawy szczytów wież

`wiskitki-kosciol:BASE`: odczytano pełne bajty istniejącego mastera przez konektor i wykonano lokalną rejestrację tekstury jego własnego szczytu na wieżach. Wybrany V2: 5131 zmienionych pikseli, 0 poza domeną, zachowany poprzedni oryginał. Pełny nowy RGB 1672×941 i 4 dowody wizualne zapisano jako kandydat/diagnostyka; 5/5 pełnych hashy zgodnych w przypiętej rewizji przed publikacją. ACCEPT_FOR_REPAIR / REWORK; poprawić spoiny szczytów i resztki okapu, wcześniej zarejestrowane żaluzje i nasadzenia. Brak finalnej alfy, natywnego audytu, nowych generacji, handoff i DONE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-source-gable-pilot.json).


## 2026-12-15 — Wiskitki: połączenie naprawy szczytów i żaluzji

`wiskitki-kosciol:BASE`: V3 zawiera wcześniejszą korektę geometrii V2 i zarejestrowaną poprawkę barwy żaluzji. Wszystkie 1253 piksele poprawki pasują dokładnie do V2; 0 kolizji z wcześniejszą zmianą i 0 zmian poza maską. Obejrzano porównanie wież oraz całą scenę; pełny RGB 1672×941 i dwie diagnostyki z pełnym odczytem SHA-256 w przypiętej rewizji. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Pozostają spoiny szczytów, okapy, nasadzenia i właściwa alfa/warstwy oraz natywny audyt. Bez nowych DONE, generacji lub handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-gable-louver-integration.json).


## 2026-12-15 — Wiskitki: lokalna korekta obrysu wież V4

`wiskitki-kosciol:BASE`: usunięto 75 pikseli oderwanych pozostałości okapu poza chronionymi krawędziami dwóch wież, zachowując 1 573 277 pikseli V3. Obejrzano porównanie i pełny master, SHA-256 obu plików po pełnym odczycie z rewizji pośredniej zgodne. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Nie usunięto połączonego fragmentu okapu po prawej ani wewnętrznych spoin. Pozostaje właściwa alfa, role, nasadzenia i kompozyty. Bez nowych DONE, generacji lub handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-gable-seam-pilot.json).


## 2026-12-15 — Wiskitki: maska nieba mastera V4 i kompozyty diagnostyczne

`wiskitki-kosciol:BASE`: rzeczywisty master V4 1672×941, 885372 piksele przezroczyste, 8574 częściowa alfa, 679326 chronionych pikseli bez zmian. Umiarkowana magenta 2011 (twardy klucz) → 76 (maska robocza); obejrzano pełny kompozyt jasny i ciemny. Zachowano RGB V4, dodano maskę/foreground i dwa kompozyty diagnostyczne; 4/4 pełne SHA-256 i rozmiary zgodne. Nadal zielone obwódki i drobny spill; nasadzenia wymagają wiarygodnej rejestracji za ogrodzeniem, role i natywny audit pozostają. ACCEPT_FOR_REPAIR / REWORK / QUEUED; bez nowych DONE, generacji lub handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-v4-matte-pilot.json).


## 2026-12-15 — Wiskitki: ograniczona korekta zielonych obwódek V4

`wiskitki-kosciol:BASE`: rzeczywisty RGBA 1672×941, 2945 zmienionych pikseli, 0 zmian alfa; lokalne domeny dachów, krzyży, lampy i ogrodzenia. Obejrzano porównanie i jasny/ciemny kompozyt diagnostyczny (połowa rozdzielczości), 4/4 pełne readback SHA-256 z `3067a22`. Zachowano RGB V4, wcześniejszą maskę i historię. ACCEPT_FOR_REPAIR / REWORK / QUEUED, nie BASE DONE. Pozostały obwódki cienkich elementów i magenta, brak zweryfikowanych punktów nasadzeń; natywny audit niedostępny. Brak nowej generacji, handoff i zmian runtime. Raport: [wiskitki-v4-edge-despill-pilot.json](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-v4-edge-despill-pilot.json).


## 2026-12-15 — Wiskitki: widoczne rdzenie gruntu V4

`wiskitki-kosciol:BASE`: rzeczywiste wydzielenie 90 331 pikseli z poprawionego RGBA (69 957 bruk, 20 374 odsłonięta ziemia). Zachowano oryginalne piksele i geometrię; odwracalny podział, 0 różnic kanałów przy rekonstrukcji, 0 nakładających się alf. Obejrzano warstwę i nakładkę; niewielki jasny fragment na końcu lewej rabaty oraz granice krawężników pozostają do weryfikacji. Nie ustalono korzeni, pełnej warstwy terenu ani DEPTH. Trzy pliki SHA-256 po pełnym odczycie ze staged 3fd99ae zgodne. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Bez nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-v4-ground-core-pilot.json).


## 2026-12-15 — Wiskitki: widoczny rdzeń latarni V4

`wiskitki-kosciol:BASE`: z zarejestrowanego RGBA wyodrębniono 3403 piksele (2122 górna część, 1281 dolny nieprzezroczysty rdzeń), w tym 546 z częściową alfą zachowaną ze źródła. Odwracalny podział wycinka 48×310 na położeniu [670,570,718,880], 0 różnic kanałów przy rekonstrukcji, 0 nakładających się alf. Obejrzano źródło i porównanie; dolny obrys i fragmenty kontaktu z ogrodzeniem pozostają niepełne, czerwono-brązowy brzeg do kontroli, brak rekonstrukcji tła. Trzy pełne staged readback SHA-256 zgodne. ACCEPT_FOR_REPAIR / REWORK / QUEUED; nie finalna warstwa ani LIGHT. Bez nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/wiskitki-v4-lamp-ownership-pilot.json).


## 2026-12-15 — Mszczonów: zarejestrowana maska korekty fasady

`mszczonow-kosciol:BASE`: rzeczywisty wycinek RGB 590×110, maska lokalnej edycji i podgląd nakładki. Obejrzano źródło oraz fotograficzny detal: w centralnym pasie sześć blend/otworów, środkowa para oszklona; master zawiera siedem jednakowych oszklonych łuków. Maska 28 620 pikseli (24 012 rdzeń i 4 608 strefa miękka), wycinek [540,550,1130,660], 3/3 pełne staged readback SHA-256. Master bez zmian; maska nie jest poprawioną architekturą ani finalną alfą. Zachowano prior fence/ground fixtures. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Następna czynność: rzeczywisty lokalny art edit, potem odbudowa podłoża za ogrodzeniem; brak nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/mszczonow-facade-domain-pilot.json).


## 2026-12-15 — Mszczonów: odwracalne poszerzenie górnej krawędzi kadru

`mszczonow-kosciol:BASE`: rzeczywisty wariant RGB 1672×973 z dodanymi 32 rzędami istniejącego chroma; 1 573 352 oryginalne piksele zachowane bez zmiany kanałów, krzyż y=8→40. Pełny staged readback SHA-256 2/2. Obejrzano źródło, natywny wariant i porównanie 16:9: górne kadrowanie 16:9 traci dolne schody i bruk, a runtime coverBottom usuwa dodany margines; nie wybrano wariantu jako finalnego kadru. Zachowano oryginał jako najlepszy master, nowy wariant jako opcjonalny zarejestrowany materiał techniczny. Bez korekty fasady i gruntu, finalnej alfy, natywnego audytu, nowych DONE, generacji lub handoff. ACCEPT_FOR_REPAIR / REWORK / QUEUED; następna praca: lokalny art donor fasady i ciągłego gruntu, bez powtarzania samego paddingu. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/mszczonow-upper-frame-pilot.json).


## 2026-12-15 — Mszczonów: rzeczywisty zarejestrowany patch sześciu blend

`mszczonow-kosciol:BASE` — sześć łuków zamiast siedmiu, środkowa para oszklona, cztery jasne blendy z materiału źródłowego. Zmieniono 21 015 pikseli wycinka 590×110, 0 poza lokalną domeną; pełny staged readback 2/2 SHA-256. Obejrzano źródło, fotografię i przed/po. Pozostają górne szwy blend, proporcje pionowe i boczne blendy, grunt za ogrodzeniem. Oryginał nadal najlepszym pełnym masterem; skrypt replay przygotowany, pełny replay i natywny audit niewykonane (DNS). ACCEPT_FOR_REPAIR / REWORK / QUEUED; bez nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/mszczonow-six-niches-pilot.json).


## 2026-12-15 — Mszczonów: pełny master RGB V2 po zarejestrowanej korekcie sześciu blend

`mszczonow-kosciol:BASE` — pełny replay wcześniejszego patcha na dokładnym oryginale 1672×941, 21 015 zmienionych pikseli, 0 poza domeną, pełne dekodowanie i zgodność pikseli po kodowaniu, pełny staged readback SHA-256. V2 wybrany jako najlepszy roboczy master; oryginał zachowany. Dwa środkowe okna i cztery blendy widoczne w pełnym kadrze. Nadal brak ciągłego gruntu za ogrodzeniem, finalnej alfy, natywnego audytu i kompozytów produkcyjnych. ACCEPT_FOR_REPAIR / REWORK / QUEUED; bez nowych DONE, generacji i handoff. Następna czynność: zarejestrowany donor gruntu lub niezależna scena, bez powtarzania replay. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/mszczonow-full-replay-v2.json).


## 2026-12-15 — Grodzisk Mazowiecki: zarejestrowany rdzeń żaluzji wieży

`grodzisk-mazowiecki-kosciol:BASE` — oryginał 1672×941, SHA-256 zgodny; trzy górne rdzenie żaluzji (6169 pikseli) oddzielone od dolnego łuku (2501 pikseli), 0 nakładających się obszarów, zachowane RGB rdzeni, 3/3 pełny staged readback. Obejrzano źródło, fotografie oraz porównanie maski i wycięcia. To materiał do lokalnej korekty prostokątnych górnych otworów, nie naprawa geometrii ani gotowe LIGHT/DEPTH. Brzegi i część bocznej wnęki nieprzypisane; oryginał nadal najlepszy. ACCEPT_FOR_REPAIR / REWORK / QUEUED; 0 nowych DONE, generacji i handoff. DNS/natywny audit nadal niedostępne. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/grodzisk-louver-ownership-pilot.json).


## 2026-12-15 — Grodzisk Mazowiecki: miejscowa korekta nadproży

`grodzisk-mazowiecki-kosciol:BASE`: rzeczywista poprawka RGB w zarejestrowanym fragmencie 182×397; 3499 zmienionych pikseli (1464/1471/564), dolny łuk bez zmian. Dwa otwory frontowe prostokątne; boczny ma nadal pozostałość łuku. Oryginał pełny zachowany, poprawka do dalszej naprawy. Dwa pliki pełny SHA-256 readback z rewizji pośredniej. ACCEPT_FOR_REPAIR / REWORK / QUEUED. Bez nowych DONE, generacji lub handoff; DNS nadal blokuje natywny audyt. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/grodzisk-rectangular-lintels-pilot.json).


## 2026-12-15 — Grodzisk Mazowiecki: pełny master nadproży V2

`grodzisk-mazowiecki-kosciol:BASE`: zintegrowano poprzednią poprawkę z pełnym RGB 1672×941 i skorygowano boczne nadproże w perspektywie. 3662 zmienione piksele względem oryginału, 608 względem poprzedniej poprawki bocznej, zero poza zakresem i na dolnym łuku. Obejrzano pełny master oraz porównanie; nowy najlepszy master roboczy, ACCEPT_FOR_REPAIR / REWORK / QUEUED. Pełny SHA-256 staged 2/2; brak natywnego audytu, alfy i kompozytów. Brak nowych DONE, generacji i handoff. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/grodzisk-rectangular-lintels-full-v2.json).


## 2026-12-15 — Skierniewice: miejscowa naprawa alfy prześwitów kopułki

`skierniewice-palac-prymasowski:BASE`: rzeczywisty master i V3 alpha/delta odczytane w całości i zgodne SHA-256. Poprawiono 69 pikseli w dwóch lokalnych prześwitach (42×37 RGBA crop, pozycja 637,269); wybrany nadmiar magenty >25: 69→0. Obejrzano porównanie na jasnym/ciemnym jednolitym tle, zachowano oryginał. Dwa pełne readbacki SHA-256 na main. Pozostałe obwódki, geometria fasady/pawilonu, położenie kopułki i rzeczywiste kompozyty nadal do naprawy. ACCEPT_FOR_REPAIR / REWORK / QUEUED, nie BASE DONE. DNS niedostępny, replay Python jeszcze niewykonany. Bez nowej generacji, handoffu i zmiany runtime. Assets-v1 62/610 DONE, z rozszerzeniem 66/658; BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-15/skierniewice-cupola-aperture.json).


## 2026-12-16 — Skierniewice: pełny replay kopułki i rzeczywiste niebo

`skierniewice-palac-prymasowski:BASE`: sześć pełnych wejść SHA-256 zgodnych. Dokładny replay V3 + crop na 1672×941, 69 zmienionych pikseli, 1 573 283 bez zmian; rzeczywiste shared sky day/night, 69 zmienionych pikseli w każdym kompozycie. Obejrzano całe kadry i prześwity: silna magenta usunięta, drobne resztkowe obwódki; geometria fasady nadal do poprawy. Dwa zapisane panele z pełnym readback SHA-256. Pełny RGBA PNG 4 025 579 B poprawnie odtworzony w pamięci, ale upload h2 nieudany; nie zapisano pełnego mastera. Zachowano oryginalny RGB i odtwarzalny przepis; ACCEPT_FOR_REPAIR / REWORK / QUEUED. DNS nadal niedostępny, brak natywnego audytu i finalnej alfy. Bez generacji, handoffu, zmian runtime i DONE. Assets-v1 62/610, ze scenami lokalnymi 66/658; BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-16/skierniewice-cupola-fullframe-v4.json).


## 2026-12-16 — Grodzisk Mazowiecki: krzyż na szczycie fasady, pełny V3

`grodzisk-mazowiecki-kosciol:BASE`: rzeczywisty master V2 i dwie fotografie porównawcze obejrzane; brakujący krzyż szczytu przywrócono z zarejestrowanego dawcy z tej samej ilustracji, bez kopiowania fotografii. V2 lokalnej poprawki przesunięta o 2 px, ochrona 8 pikseli poza niebem. Pełny V3 RGB 1672×941: 254 zmienione piksele, 1 573 098 bez zmian, zero zmian poza domeną. Bezstratne kodowanie 2 112 819 B; odczyt etapowy 3/3 SHA-256, pełny roundtrip bez różnic. Obejrzano powiększenie i cały V3; drobny styk krzyża z dachem pozostaje do sprawdzenia przy alfach, dawca przybliża ornament. ACCEPT_FOR_REPAIR / REWORK / QUEUED; natywny DNS niedostępny, brak końcowej alfy, natywnego audytu i kompozytu. Pozostały kruchta, hełm, zaplecze żywopłotu i warstwy. Bez nowych generacji, handoffów, runtime i DONE; 62/610, ze scenami lokalnymi 66/658; BASE 0/49, QA 0/49. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-16/grodzisk-gable-cross-full-v3.json).


## 2026-12-22 — Skierniewice: BASE V5 DONE, pierwsza zamknięta BASE

`skierniewice-palac-prymasowski:BASE`: błędny trójkątny szczyt zastąpiono płaską attyką z ciągłym dachem, dodano brakującą oś okienną po obu stronach okna środkowego (19 654 piksele w obszarze [370,315,653,540], reszta mastera bez zmian). Materiał pochodzi z tej samej ilustracji, bez nowej generacji i bez pikseli fotografii. Wyeksportowano `terrain_far`, `architecture` i `terrain_near` z prawdziwą alfą; złożenie równe `base_reference.png` co do piksela. Obejrzano krawędzie na jasnym i ciemnym tle oraz kompozyty z `sky_day`, `sky_night` i `stars`. Pełny odczyt SHA-256 12/12 z rewizji 3bb586d, audyt zadania 0 błędów, kadr 1672×941 zamrożony. Tolerowane: trzy osie ryzalitu zamiast pięciu, brak pilastrów, szerszy balkon. Audyt wszystkich DONE wykazał wcześniejsze niezgodne hashe 6 plików REF (Elbląg, Kalisz, Gorzów), nienaprawiane tutaj. Assets-v1 62/610, lokalne 5/48; BASE 0/49 i 1/4. Następny etap: DEPTH. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/skierniewice-base-v5.json).


## 2026-12-22 — Grodzisk Mazowiecki: BASE V5 i DEPTH V1 DONE

`grodzisk-mazowiecki-kosciol:BASE`: fałszywe prześwity latarni hełmu zamieniono na pełne ślepe arkady, dodano złoconą kulę i krzyż na kruchcie, usunięto wmalowany żywopłot i dwa krzewy, a za nimi odtworzono mur, trzeci słup i domy (37 969 pikseli). Materiał pochodzi z tej samej ilustracji, bez nowej generacji i pikseli fotografii. Wycięty żywopłot zapisano osobno dla TRUNKS i sezonów. Warstwy `terrain_far`, `architecture`, `terrain_near` składają się w `base_reference.png` bez różnic. `grodzisk-mazowiecki-kosciol:DEPTH`: maski trzech planów fizycznych (domy, kościół, mur z placem), suma równa alfie BASE; mgła i cząstki testowe przechodzą za właściwymi planami. Obejrzano krawędzie na jasnym i ciemnym tle oraz kompozyty dzień/noc. Pełny odczyt SHA-256 21/21 z rewizji 66a4dda, kadr 1672×941 zamrożony. Assets-v1 62/610, lokalne 7/48. Następny etap: TRUNKS. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/grodzisk-base-v5-depth-v1.json).


## 2026-12-22 — Wiskitki: BASE V5 i DEPTH V1 DONE

`wiskitki-kosciol:BASE`: postrzępiony pas szczytów na obu wieżach zastąpiono czystym trójkątnym szczytem nad każdą ścianą, z ciemnym okapem i ciągłym hełmem; żaluzje mają jeden rdzawy kolor. Usunięto barwne resztki klucza w blankach i dzwonnicy, plamy na jej dachu oraz prostokątną dziurę w pasie drzew za płotem (13 805 pikseli). Materiał pochodzi z tej samej ilustracji, bez nowej generacji i pikseli fotografii. Warstwy `terrain_far`, `architecture`, `terrain_near` składają się w `base_reference.png` bez różnic. `wiskitki-kosciol:DEPTH`: maski trzech planów (domy i tło, kościół z dzwonnicą, płot z placem), suma równa alfie BASE; mgła i cząstki testowe przechodzą za właściwymi planami i widać je przez pręty. Obejrzano krawędzie na jasnym i ciemnym tle oraz kompozyty dzień/noc. Pełny odczyt SHA-256 19/19 z rewizji db5922b, kadr 1672×941 zamrożony. Największe tolerowane odstępstwo: dzwonnica jest ośmioboczna zamiast czworobocznej z białymi szczytami. Assets-v1 62/610, lokalne 9/48. Następny etap: TRUNKS. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/wiskitki-base-v5-depth-v1.json).


## 2026-12-22 — Mszczonów: BASE V3 i DEPTH V1 DONE

`mszczonow-kosciol:BASE`: puste miejsce za płotem wypełniono dziedzińcem z żywopłotem, trawnikiem i brukiem przy kościele. Krzywe i podwójne pręty zastąpiono równym rytmem z prawdziwą alfą, a urny na narożach fasady smukłymi tralkowymi pinaklami, jak na fotografiach. Usunięto smugi na białych budynkach i cokole. Żywopłot i trawnik pochodzą z ilustracji Grodziska i Skierniewic, bez nowej generacji i pikseli fotografii. Warstwy `terrain_far`, `architecture`, `terrain_near` składają się w `base_reference.png`. `mszczonow-kosciol:DEPTH`: maski trzech planów (dziedziniec, kościół, płot z ulicą), suma równa alfie BASE; mgła i cząstki testowe przechodzą za właściwymi planami i widać je przez pręty. Obejrzano krawędzie na jasnym i ciemnym tle oraz kompozyty dzień/noc. Pełny odczyt SHA-256 22/22 z rewizji 235b665, kadr 1672×941 zamrożony. Największe tolerowane odstępstwo: uproszczona fasada (szeroki szczyt, brak bocznych wnęk, krzyży i rozet). Wszystkie cztery lokalne BASE są DONE. Assets-v1 62/610, lokalne 11/48. Następny etap: DEPTH Skierniewic, potem TRUNKS. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/mszczonow-base-v3-depth-v1.json).


## 2026-12-22 — Skierniewice: DEPTH V1 i LIGHT V1 DONE

`skierniewice-palac-prymasowski:DEPTH`: maski trzech planów (trawnik parku, pałac, rabaty z podjazdem i trawnikiem), suma równa alfie BASE; mgła i cząstki testowe przechodzą za właściwymi planami. `skierniewice-palac-prymasowski:LIGHT`: maska szyb 25 okien bez szprosów i ram, maska dwóch latarni przy wejściu, światło na ścianie ryzalitu, konsolach, schodkach i bruku oraz osobna poświata. Światła nie padają na niebo, a wyłączenie warstw usuwa całą emisję. Reflektorów elewacji nie dodano, bo nic ich nie potwierdza; zdjęcia nocnego z Commons nie udało się obejrzeć (429 dwa razy). Obejrzano kompozyt nocny, powiększenia i warstwy na jasnym i ciemnym tle. Bez nowej generacji i pikseli fotografii. Pełny odczyt SHA-256 17/17 z rewizji 19725ec. Pierwsza zamknięta warstwa LIGHT i DEPTH 4/4 scen lokalnych. Assets-v1 62/610, lokalne 13/48. Następny etap: LIGHT Wiskitek, Mszczonowa i Grodziska oraz TRUNKS. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/skierniewice-depth-v1-light-v1.json).


## 2026-12-22 — Wiskitki i Grodzisk Mazowiecki: LIGHT V1 DONE

`wiskitki-kosciol:LIGHT` i `grodzisk-mazowiecki-kosciol:LIGHT`: maski szyb (Wiskitki 10 okien, Grodzisk 12) bez ram, maswerków i prętów, maska latarni na placu, światło latarni na powierzchniach oraz osobna poświata. Natężenie liczy przybliżony model odległości: bruk pod lampą jest najjaśniejszy, płot lub mur słabszy, dalsza fasada dostaje resztkę. Światło powierzchni i okien nie pada na niebo, a wyłączenie warstw usuwa całą emisję. Reflektorów elewacji nie dodano, bo nie znaleziono zdjęcia nocnego, które by je potwierdzało. Obejrzano kompozyty nocne, powiększenia i warstwy na jasnym i ciemnym tle. Bez nowej generacji i pikseli fotografii. Pełny odczyt SHA-256 15/15 z rewizji c5a9940. LIGHT 3/4 scen lokalnych. Assets-v1 62/610, lokalne 15/48. Następny etap: LIGHT Mszczonowa, potem SURFACE i TRUNKS. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/wiskitki-grodzisk-light-v1.json).


## 2026-12-22 — Mszczonów: LIGHT V1 i TRUNKS V1 DONE

`mszczonow-kosciol:LIGHT`: maska szyb dwóch okien i naświetla drzwi, światło na glifach, łuku portalu i bruku dziedzińca oraz słaba poświata. W kadrze nie ma latarni, więc `lamps_mask.png` ma udokumentowane wyłączenie; reflektorów nie dodano. `mszczonow-kosciol:TRUNKS`: cztery bezlistne duże drzewa za żywopłotem i kościołem oraz niskie drzewo o kulistej koronie między fasadą i płotem, w strefach potwierdzonych zdjęciem P. Jahra (domena publiczna). Duże drzewa powstały ze zdjęcia lipy Horsta Bechtela (Wikimedia Commons, CC BY-SA 4.0), dlatego `trunks_back.png` ma tę samą licencję i wymaga podania autora. Niskie drzewo to własny materiał projektu. Obejrzano krawędzie na białym i czarnym tle oraz kompozyty dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 15/15 z rewizji 97dea37. LIGHT 4/4 i TRUNKS 1/4 scen lokalnych. Assets-v1 62/610, lokalne 17/48. Następny etap: TRUNKS Wiskitek, Grodziska i Skierniewic, potem WINTER i SPRING Mszczonowa. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/mszczonow-light-v1-trunks-v1.json).


## 2026-12-22 — Wiskitki: TRUNKS V1 DONE

`wiskitki-kosciol:TRUNKS`: stary bezlistny jesion między dzwonnicą i wieżą z zegarem oraz pięć drzew tła za dzwonnicą i kościołem, na trawniku za płotem, w grupach potwierdzonych dwoma zdjęciami. Jesion powstał ze zdjęcia użytkownika PanRedaktor, drzewa tła ze zdjęcia lipy Horsta Bechtela (Wikimedia Commons, oba CC BY-SA 4.0), dlatego obie warstwy mają tę samą licencję i wymagają podania autorów. Kolumnowe iglaki przed fasadą mają zapisane strefy i wejdą z koronami. Nowy `preview_scene_planes.py` składa scenę według masek głębi. Obejrzano krawędzie na białym i czarnym tle oraz kompozyty dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 8/8 z rewizji 8657bd5. TRUNKS 2/4 scen lokalnych. Assets-v1 62/610, lokalne 18/48. Następny etap: TRUNKS Grodziska i Skierniewic, potem korony sezonowe. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/wiskitki-trunks-v1.json).


## 2026-12-22 — Grodzisk Mazowiecki i Skierniewice: TRUNKS V1 DONE

`grodzisk-mazowiecki-kosciol:TRUNKS`: cztery bezlistne drzewa na dziedzińcu za murem: dwie lipy po stronie wieży, lipa za prezbiterium i jesion przy prawej krawędzi. `skierniewice-palac-prymasowski:TRUNKS`: pięć drzew parku za pałacem, w tym jedno widoczne nad łącznikiem; `trunks_front.png` ma udokumentowane wyłączenie, bo przed fasadą rosną tylko iglaki i krzewy z ulistnieniem do ziemi. Grupy drzew potwierdzają zdjęcia referencyjne. Lipa pochodzi ze zdjęcia Horsta Bechtela, jesion ze zdjęcia użytkownika PanRedaktor (Wikimedia Commons, oba CC BY-SA 4.0), dlatego warstwy mają tę samą licencję i wymagają podania autorów. Obejrzano krawędzie na białym i czarnym tle oraz kompozyty dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 10/10 z rewizji 62bdb95. TRUNKS 4/4 scen lokalnych. Assets-v1 62/610, lokalne 20/48. Następny etap: korony sezonowe i SURFACE scen lokalnych. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/grodzisk-skierniewice-trunks-v1.json).


## 2026-12-22 — Grodzisk Mazowiecki: SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`grodzisk-mazowiecki-kosciol`, cztery sezony: rzadkie świeże liście wiosną, pełne korony latem, żółte i rdzawe jesienią z opadłymi liśćmi pod murem, bezlistne drzewa zimą. Żywopłot iglasty ma osobny ton w każdym sezonie. Zimowe warstwy koron mają udokumentowane wyłączenie, bo wszystkie drzewa są liściaste, a gałęzie są już w warstwach pni. Liście pochodzą ze zdjęcia lipy użytkownika ImreKiss (Wikimedia Commons, CC BY 3.0); warstwy koron są na CC BY-SA 4.0 i wymagają podania autorów. Korony nie zmieniają żadnego piksela kościoła. Obejrzano krawędzie na białym i czarnym tle, cztery kompozyty dzienne i nocny jesienny. Bez nowej generacji. Pełny odczyt SHA-256 22/22 z rewizji 9e24b03. Assets-v1 62/610, lokalne 24/48. Następny etap: SURFACE Grodziska, potem sezony Skierniewic, Mszczonowa i Wiskitek tą samą metodą. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/grodzisk-seasons-v1.json).


## 2026-12-22 — Skierniewice: SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`skierniewice-palac-prymasowski`, cztery sezony: korony pięciu drzew parku za pałacem (świeże wiosną, pełne latem, żółte i rdzawe jesienią, bezlistne zimą) oraz rośliny przy fasadzie: dwa strzyżone krzewy przy wejściu, wysoki iglak, cis, jałowiec i żywopłot na prawej rabacie. Rośliny przy fasadzie wycięto ze zdjęcia tego pałacu (Piotr Kożurno, Wikimedia Commons, CC BY-SA 3.0), a liście drzew ze zdjęcia lipy (ImreKiss, CC BY 3.0); warstwy są na CC BY-SA 4.0 i wymagają podania autorów. Trawnik ma osobny wygląd wiosną, jesienią i zimą. `crowns_*_front.png` ma udokumentowane wyłączenie, bo te rośliny rosną na rabatach i są w `ground_*.png`; zimą wyłączona jest też tylna warstwa koron. Korony nie zmieniają żadnego piksela pałacu. Obejrzano krawędzie na białym i czarnym tle, cztery kompozyty dzienne i nocny jesienny. Bez nowej generacji. Pełny odczyt SHA-256 18/18 z rewizji b204134. Assets-v1 62/610, lokalne 28/48. Następny etap: sezony Mszczonowa i Wiskitek, potem SURFACE Grodziska i Skierniewic. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/skierniewice-seasons-v1.json).


## 2026-12-22 — Mszczonów: SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`mszczonow-kosciol`, cztery sezony: korony czterech lip za kościołem i niskiego drzewa przy prawym narożniku (świeże wiosną, pełne latem, żółte i rdzawe jesienią, bezlistne zimą), zimozielony iglak na prawo od wejścia oraz sezonowy żywopłot i trawnik widoczne przez płot. Jesienią leżą opadłe liście pod drzewami i przy murze. Liście pochodzą ze zdjęcia lipy (ImreKiss, CC BY 3.0), iglak ze zdjęcia Piotra Kożurno (CC BY-SA 3.0); warstwy koron są na CC BY-SA 4.0 i wymagają podania autorów. Zdjęć kościoła nie pobrano ponownie (429 z Wikimedia), więc położenie roślin oparto na zapisanych strefach nasadzeń. `crowns_winter_back.png` ma udokumentowane wyłączenie, bo lipy są zimą bezlistne. Obejrzano krawędzie na białym i czarnym tle, cztery kompozyty dzienne i nocny jesienny. Bez nowej generacji. Pełny odczyt SHA-256 22/22 z rewizji 67c4666. Assets-v1 62/610, lokalne 32/48. Następny etap: sezony Wiskitek, potem SURFACE scen lokalnych. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/mszczonow-seasons-v1.json).


## 2026-12-22 — Wiskitki: SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`wiskitki-kosciol`, cztery sezony: korona starego jesionu przy dzwonnicy i pięciu lip w tle (świeże wiosną, pełne latem, żółte i rdzawe jesienią, bezlistne zimą), sześć kolumnowych iglaków przed fasadą po obu stronach wejścia, dwie rabaty na placu z krzewami i sezonowymi kwiatami oraz trawnik za płotem. Jesienią na placu leżą liście. Liście drzew pochodzą ze zdjęcia lipy (ImreKiss, CC BY 3.0), iglaki i krzewy ze zdjęcia Piotra Kożurno (CC BY-SA 3.0); warstwy są na CC BY-SA 4.0 i wymagają podania autorów. Zdjęć kościoła nie pobrano (429 z Wikimedia), więc rośliny oparto na zapisanych strefach nasadzeń. `crowns_winter_back.png` ma udokumentowane wyłączenie, bo drzewa w tle są zimą bezlistne. Obejrzano krawędzie na białym i czarnym tle, cztery kompozyty dzienne i nocny jesienny. Bez nowej generacji. Pełny odczyt SHA-256 21/21 z rewizji e77ecdf. Assets-v1 62/610, lokalne 36/48. Wszystkie cztery sceny lokalne mają już komplet sezonów; następny etap to SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/wiskitki-seasons-v1.json).


## 2026-12-22 — Wiskitki: SURFACE V1 DONE

`wiskitki-kosciol:SURFACE`: śnieg zalegający w dwóch warstwach (dachy, gzymsy, blanki, gałęzie, iglaki, daszki słupów, murek, ławki, latarnia, plac z wydeptaną ścieżką od furty i rabaty) oraz maska mokrości z dziesięcioma klasami materiałów. Śnieg nie leży na ścianach, oknach ani drzwiach. `water_mask.png` ma udokumentowane wyłączenie, bo w kadrze nie ma wody. Materiał śniegu jest własny, bez obcych pikseli; zdjęcia śniegu z Wikimedia nie pobrano (429). Kształt śniegu na roślinach wynika z warstw na CC BY-SA, więc warstwy śniegu mają tę samą licencję. Obejrzano krawędzie na czarnym i kontrastowym tle oraz kompozyty: śnieg dzień/noc, mokro dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 11/11 z rewizji 0d4798f. Assets-v1 62/610, lokalne 37/48. Następny etap: SURFACE Mszczonowa, potem Grodziska i Skierniewic tą samą metodą. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/wiskitki-surface-v1.json).


## 2026-12-22 — Mszczonów: SURFACE V1 DONE

`mszczonow-kosciol:SURFACE`: śnieg zalegający w dwóch warstwach (szczyty, gzymsy i kopuła kościoła, sterczyny, dachy budynków bocznych, gałęzie, iglak, żywopłot, filary z wazami, murek, schody z wydeptanym przejściem i ulica) oraz maska mokrości z dziewięcioma klasami materiałów. Śnieg nie leży na ścianach, drzwiach ani czołach stopni; na dolnej krawędzi szyb nad gzymsem zajmuje 100 px. `water_mask.png` ma udokumentowane wyłączenie, bo w kadrze nie ma wody. Materiał śniegu jest własny, bez obcych pikseli i bez pobierania z sieci; kształt śniegu na roślinach wynika z warstw na CC BY-SA, więc warstwy śniegu mają tę samą licencję. Obejrzano krawędzie na czarnym i kontrastowym tle oraz kompozyty: śnieg dzień/noc, mokro dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 10/10 z rewizji de4a786. Assets-v1 62/610, lokalne 38/48. Następny etap: SURFACE Grodziska, potem Skierniewic. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/mszczonow-surface-v1.json).


## 2026-12-22 — Grodzisk Mazowiecki: SURFACE V1 DONE

`grodzisk-mazowiecki-kosciol:SURFACE`: śnieg zalegający w dwóch warstwach (hełm wieży, dachy kościoła, kruchty i domów, gzymsy, parapety, gałęzie, mur ze słupami, latarnia, żywopłot, granitowe stopnie i plac z dwoma wydeptanymi przejściami) oraz maska mokrości z dziewięcioma klasami materiałów. Śnieg nie leży na ścianach, drzwiach ani czołach stopni; na dolnych krawędziach szyb zajmuje 145 px. `water_mask.png` ma udokumentowane wyłączenie, bo w kadrze nie ma wody. Materiał śniegu jest własny, bez obcych pikseli i bez pobierania z sieci; kształt śniegu na drzewach wynika z warstw na CC BY-SA, więc warstwy śniegu mają tę samą licencję. Obejrzano krawędzie na czarnym i kontrastowym tle oraz kompozyty: śnieg dzień/noc, mokro dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 10/10 z rewizji 178e44c. Assets-v1 62/610, lokalne 39/48. Następny etap: SURFACE Skierniewic. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/grodzisk-surface-v1.json).


## 2026-12-22 — Skierniewice: SURFACE V1 DONE

`skierniewice-palac-prymasowski:SURFACE`: śnieg zalegający w dwóch warstwach (dachy, kominy, sygnaturka, attyka, gzymsy, parapety, balkon, latarnie, stopnie, gałęzie drzew parku, iglaki, krzewy, żywopłot, rabaty, trawnik i podjazd z dwiema koleinami) oraz maska mokrości z ośmioma klasami materiałów. Śnieg nie leży na ścianach, drzwiach ani czołach stopni i krawężników. `water_mask.png` ma udokumentowane wyłączenie, bo w kadrze nie ma wody. Materiał śniegu jest własny, bez obcych pikseli i bez pobierania z sieci; kształt śniegu na roślinach wynika z warstw na CC BY-SA, więc warstwy śniegu mają tę samą licencję. Obejrzano krawędzie na czarnym i kontrastowym tle oraz kompozyty: śnieg dzień/noc, mokro dzień/noc. Bez nowej generacji. Pełny odczyt SHA-256 9/9 z rewizji 6ad74c5. Assets-v1 62/610, lokalne 40/48. Wszystkie cztery sceny lokalne mają komplet warstw; ich PREVIEW czeka na `shared:QA`, więc następny etap to naprawa materiałów wspólnych (mgła, deszcz, śnieg, grad, liście). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/skierniewice-surface-v1.json).


## 2026-12-22 — Materiały wspólne: mgła, deszcz, śnieg i grad V3 DONE

`shared:FOG_FAR`, `FOG_NEAR`, `RAIN_FINE`, `RAIN_HEAVY`, `SNOW_FALL` i `HAIL`: dwie mgły powtarzalne w poziomie i dwa deszcze powtarzalne w obu osiach z odzyskanych masterów projektu, atlas 64 płatków ze zdjęć kryształów Wilsona A. Bentleya (Wikimedia Commons, domena publiczna) oraz atlas 64 bryłek gradu (render własny). Naprawa ruszyła, bo sceny lokalne mają już zaakceptowane BASE i DEPTH. Obejrzano brzegi na białym, czarnym i czerwonym tle, powtórzenia 2×2 oraz kompozyty dzień/noc na Grodzisku i Mszczonowie. Bez nowej generacji. Pełny odczyt SHA-256 28/28 z rewizji 0dafcf4. `shared:LEAF_PARTICLES` zostaje w REWORK: obecne liście są płaskie, a zdjęcia liści nie udało się pobrać (429 z Wikimedia). Assets-v1 68/610, lokalne 40/48. Następny etap: atlas liści, potem `shared:PREVIEW` i `shared:QA`, które odblokują PREVIEW scen lokalnych. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/shared-weather-v3.json).


## 2026-12-22 — Materiały wspólne zamknięte, Wiskitki i Mszczonów gotowe

`shared:LEAF_PARTICLES`, `shared:PREVIEW` i `shared:QA` mają DONE, więc komplet 22 zadań wspólnych jest zamknięty. Nowy atlas ma 64 liście lipy i klonu ze skanów Dmitrija Makeeva (Wikimedia Commons, CC BY-SA 4.0). Przegląd wykrył dwie wady w materiałach, które miały już DONE: rozbryzgi były kropkowanymi elipsami, a poświata Słońca miała widoczny rant. Oba wykonano od nowa. `wiskitki-kosciol` i `mszczonow-kosciol` dostały PREVIEW i QA: po sześć złożeń (wiosna, lato, pogodna noc, deszcz, zima, mgła), arkusz alfy, manifest i paczkę ZIP. To pierwsze dwie sceny z kompletem 12 etapów. Animacji i aplikacji nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 56/56 z rewizji fa164c4. Assets-v1 71/610, lokalne 44/48. Następny etap: PREVIEW i QA Grodziska i Skierniewic tym samym skryptem `export_scene_preview.py`, potem Hiellego. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/shared-qa-wiskitki-mszczonow-qa.json).


## 2026-12-22 — Grodzisk i Skierniewice gotowe, komplet scen lokalnych 48/48

`grodzisk-mazowiecki-kosciol` i `skierniewice-palac-prymasowski` dostały PREVIEW i QA: po sześć złożeń, arkusz alfy, manifest i paczkę ZIP. Wszystkie cztery sceny lokalne mają komplet 12 etapów. Przegląd wykrył wady, które poprawiono: w Grodzisku odłamek blachy nad szczytem (pięć warstw), w Skierniewicach smugi światła okien na krzewach i poziomą linię na mokrym żywopłocie (kolejność i reguła w kompozytorze, `surfaces.json`). Obie sceny porównano ze zdjęciami z Commons; Grodzisk ma dodany mur i ceglany cokół oraz nie ma bocznej przybudówki, co zapisano jako tolerowane różnice. Złożenia Wiskitek i Mszczonowa nie zmieniły się. Animacji i aplikacji nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 92/92 z rewizji 6617a9e. Assets-v1 71/610, lokalne 48/48. Następny etap: BASE Hiellego. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/grodzisk-skierniewice-qa.json).


## 2026-12-22 — Hiellego: BASE V8 i DEPTH V1 DONE

`zyrardow-hiellego:BASE` i `zyrardow-hiellego:DEPTH`: pierwsza scena miejska z assets-v1 z gotową bazą i planami głębi. Najlepszy master (endpoint-v2, bez donic po lewej) naprawiono jego własnymi pikselami: rozmyty chodnik ze stopą słupka, poszarpany cokół, barierkę i chodnik za filarem kładki oraz stopiony bruk w średniej odległości. Usunięto lewitującą ramę za kładką. Kadr porównano ze zdjęciem Onet i odwrotnym ujęciem MWFC (tylko referencje, bez kopiowania pikseli); pliku z Commons nie pobrano (429). Zapisane tolerowane różnice: brak rdzawego daszku i jasnego budynku na końcu ulicy, ceglany cokół za barierką, przeszklona kładka, czerwona skrzynka zamiast budki. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki za kładką. Bez nowej generacji. Pełny odczyt SHA-256 20/20 z rewizji b67ea00. Assets-v1 73/610, lokalne 48/48. Następny etap: TRUNKS Hiellego od nowa (rząd małych klonów w kratach prawego chodnika), bo dawne pnie pasują do starej geometrii. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/hiellego-base-v8-depth-v1.json).


## 2026-12-22 — Hiellego: TRUNKS, SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`zyrardow-hiellego`: dawne pnie z geometrii V7 zastąpiono rzędem pięciu małych klonów z palikami w kratach prawego chodnika, według układu ze zdjęcia MWFC (tylko referencja, bez kopiowania pikseli). Pień i konary to własne drzewo projektu, liście pochodzą ze zdjęcia ImreKiss (CC BY 3.0). Półkuliste donice dostały niską zieleń ze zdjęcia Piotra Kożurno (CC BY-SA 3.0), a jesienią na chodniku leżą liście; warstwy gruntu, koron i kompozyty mają licencję CC BY-SA 4.0. Po pierwszym złożeniu poprawiono przepały na koronach, proste krawędzie kępek i liście na palikach. Tylne pnie i korony oraz przednia korona zimowa mają udokumentowane wyłączenia, bo w kadrze ich nie ma. Tolerowane: liście lipy zamiast klonu, nierówne odstępy drzew wynikające z krat w BASE. Obejrzano cztery kompozyty dzienne, nocny bez świateł i krawędzie na białym i czarnym tle. Bez nowej generacji. Pełny odczyt SHA-256 22/22 z rewizji 61989cf. Assets-v1 78/610, lokalne 48/48. Następny etap: LIGHT Hiellego, potem SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/hiellego-trunks-v1-seasons-v1.json).


## 2026-12-22 — Hiellego: LIGHT i SURFACE V1 DONE

`zyrardow-hiellego:LIGHT` i `zyrardow-hiellego:SURFACE`: świeci 66 okien i przeszkleń oraz jedenaście walcowych kinkietów, które są w BASE; ich światło kładzie się stożkami na cegle i kamieniu. Każde okno ma w `lighting.json` sugerowany poziom, więc nie wszystkie palą się jednakowo. Śnieg leży na dachach, gzymsach, parapetach, kładce, murku, pachołkach i gałęziach, a na jezdni są cztery koleiny. Maska mokrości ma pięć klas materiałów. `water_mask.png` ma udokumentowane wyłączenie, bo w kadrze nie ma wody. Materiał jest własny, bez obcych pikseli i pobierania z sieci. Obejrzano maski, krawędzie na czarnym i kontrastowym tle oraz kompozyty: śnieg i mokro, dzień i noc. Bez nowej generacji. Pełny odczyt SHA-256 18/18 z rewizji 4baad1f. Assets-v1 80/610, lokalne 48/48. Następny etap: PREVIEW i QA Hiellego. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/hiellego-light-v1-surface-v1.json).


## 2026-12-22 — Hiellego gotowe: PREVIEW i QA DONE, pierwsza kompletna scena assets-v1

`zyrardow-hiellego` ma komplet 12 etapów: sześć złożeń (wiosna, lato, pogodna noc, deszcz, zima, mgła), arkusz alfy, manifest i paczkę ZIP. Przegląd wykrył jedną wadę złożenia: mgła wisiała pasem na ścianach zamiast gęstnieć w głębi ulicy; poprawiono to w kompozytorze. Gotowe sceny lokalne nie zmieniły się. Animacji i aplikacji nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 14/14 z rewizji b4fab1f. Assets-v1 82/610, lokalne 48/48. Następny etap: `zyrardow-kosciol:BASE` (naprawa najlepszego mastera i warstwy). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/hiellego-preview-v1-qa.json).


## 2026-12-22 — Żyrardów, kościół: BASE V3 i DEPTH V1 DONE

`zyrardow-kosciol:BASE` i `zyrardow-kosciol:DEPTH`: najlepszy master V1 naprawiono bez nowej generacji. Krzyże wież mają margines (górna część kościoła ścieśniona w pionie o 5,2%), z nieba zniknęła mgiełka, mury mają pełne krycie, a kolorowe krzewy wmalowane za płotem zastąpiły pręty z prawdziwą alfą i podwórze z żywopłotem i trawnikiem (własna warstwa projektu z Mszczonowa). Fontanna, latarnie i słupki są na planie przednim. Kadr porównano ze zdjęciem National Geographic Traveler (tylko referencja); pliku z Commons nie pobrano (429), fasadę porównał z nim przebieg z 2.12.2026. Tolerowane: niskie symetryczne domy po bokach, jasna fontanna i symetryczne rabaty. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 20/20 z rewizji 7997f60. Assets-v1 84/610, lokalne 48/48. Następny etap: TRUNKS kościoła (drzewa za płotem), potem sezony. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/kosciol-base-v3-depth-v1.json).


## 2026-12-22 — Żyrardów, kościół: TRUNKS, SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`zyrardow-kosciol`: za płotem i bocznymi domami stoi sześć drzew i sześć wysokich krzewów, a cztery ceglane rabaty dostały strzyżone żywopłoty, krzewy zielone i bordowe oraz dwa stożkowe iglaki. Układ pochodzi ze zdjęcia placu z 2024 r. (Madryczlawiek, tylko referencja, bez kopiowania pikseli). Jesienią na placu leżą liście, zimą żywopłoty i krzewy są bezlistne. Materiał: Horst Bechtel, PanRedaktor i Dmitry Makeev (CC BY-SA 4.0), ImreKiss (CC BY 3.0), Piotr Kożurno (CC BY-SA 3.0); warstwy są na CC BY-SA 4.0. Po pierwszym złożeniu dodano krzewy pod koronami, poprawiono zimowe krzewy i zbyt jaskrawą czerwień. Przednie pnie i korony oraz tylna korona zimowa mają udokumentowane wyłączenia. Obejrzano cztery kompozyty dzienne, nocny bez świateł i krawędzie na białym i czarnym tle. Bez nowej generacji. Pełny odczyt SHA-256 21/21 z rewizji ed8a555. Assets-v1 89/610, lokalne 48/48. Do poprawy: jesienne metadane Hiellego nie podają autora zdjęć liści (Dmitry Makeev). Następny etap: LIGHT kościoła, potem SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-22/kosciol-trunks-v1-seasons-v1.json).


## 2026-12-23 — Żyrardów, kościół: LIGHT i SURFACE V1 DONE

`zyrardow-kosciol:LIGHT` i `zyrardow-kosciol:SURFACE`: świeci rozeta, cztery okna kościoła i okna bocznych domów oraz dwanaście kloszy czterech latarni, które są w BASE; ich światło pada na bruk, rabaty i fontannę. Fasada nie ma dodanych reflektorów. Śnieg leży na dachach, gzymsach, schodach, drzewach, żywopłotach, fontannie i placu z wydeptanymi ścieżkami. Maska mokrości ma dziewięć klas materiałów, a mokry bruk odbija to, co stoi bezpośrednio nad nim. `water_mask.png` ma udokumentowane wyłączenie, bo fontanna w BASE jest sucha. Materiał światła i śniegu jest własny. Obejrzano maski, krawędzie na czarnym i kontrastowym tle oraz kompozyty: śnieg i mokro, dzień i noc. Bez nowej generacji. Pełny odczyt SHA-256 19/19 z rewizji 0439a7e. Assets-v1 91/610, lokalne 48/48. Nadal do poprawy: jesienne metadane Hiellego bez autora zdjęć liści (Dmitry Makeev). Następny etap: PREVIEW i QA kościoła. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/kosciol-light-v1-surface-v1.json).


## 2026-12-23 — Żyrardów, kościół gotowy: PREVIEW i QA DONE, druga kompletna scena assets-v1

`zyrardow-kosciol` ma komplet 12 etapów: sześć złożeń (wiosna, lato, pogodna noc, deszcz, zima, mgła), arkusz alfy, manifest i paczkę ZIP. Przegląd wykrył wadę złożenia: we mgle żywopłot za płotem i stopnie były ostre. Poprawiono to w kompozytorze; pozostałe 35 złożeń sześciu gotowych scen nie zmieniło się. W Hiellego uzupełniono autora zdjęć opadłych liści (Dmitry Makeev, CC BY-SA 4.0) w metadanych i paczce, grafika bez zmian. Zdjęcia z Commons nie pobrano (429), więc kościoła nie porównano z nim ponownie. Animacji i aplikacji nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 18/18 z rewizji decc133. Assets-v1 93/610, lokalne 48/48. Następny etap: `warszawa-pkin:BASE` (naprawa najlepszego mastera i warstwy). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/kosciol-preview-v1-qa.json).


## 2026-12-23 — Warszawa, PKiN: BASE V2 i DEPTH V1 DONE

`warszawa-pkin:BASE` i `warszawa-pkin:DEPTH`: najlepszy master naprawiono bez nowej generacji. Iglica ma margines 36 px zamiast 13 (wieża ścieśniona w pionie o 5,5%), zniknął zielony i różowy nalot z iglicy, attyk i szkła, a dwie dalekie latarnie dostały brakujące głowice. Warstwy podzielono od nowa: panorama miasta, pałac z latarniami, grunt. Zmieniono opis kadru: master pokazuje pałac od strony centrum, więc basen Parku Świętokrzyskiego nie należy do sceny, a w kadrze nie ma wody. Porównano z dwoma zdjęciami Cybularnego z Commons (CC0 i CC BY 4.0, tylko referencja, bez kopiowania pikseli). Tolerowane: uproszczony układ skrzydeł, umowne wieżowce między Złotą 44 a pałacem, plac z trawnikami zamiast ulicy. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji 2cc039b. Assets-v1 95/610, lokalne 48/48. Nadal otwarte: pełne wypełnienie ekranu 1600×720 i 1920×720 przycina wieżę, co musi rozwiązać kadrowanie w aplikacji. Następny etap: TRUNKS PKiN, potem sezony. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/pkin-base-v2-depth-v1.json).


## 2026-12-23 — Warszawa, PKiN: TRUNKS, SPRING, SUMMER, AUTUMN i WINTER V1 DONE

`warszawa-pkin`: na trawnikach placu stoi trzynaście drzew w grupach, osiem dalszych rośnie przed zabudową miasta, a pusta rabata po lewej dostała zwarty blok niskich krzewów. Układ jest umowny, wzorowany na trzech zdjęciach Cybularnego z 2018 i 2025 r. (tylko referencja, bez kopiowania pikseli). Trawniki zmieniają kolor z porą roku, jesienią pod drzewami i na alejce leżą liście. Materiał: Horst Bechtel, PanRedaktor i Dmitry Makeev (CC BY-SA 4.0), ImreKiss (CC BY 3.0), Piotr Kożurno (CC BY-SA 3.0); warstwy są na CC BY-SA 4.0. Po pierwszych złożeniach poprawiono rozstaw drzew, prześwity letnich koron, podstawę dużego jesionu i zimowe krzewy. Zimowe korony mają udokumentowane wyłączenia, bo drzewa są bezlistne. Obejrzano cztery kompozyty dzienne, nocny bez świateł i krawędzie na białym i czarnym tle. Bez nowej generacji. Pełny odczyt SHA-256 25/25 z rewizji f599678. Assets-v1 100/610, lokalne 48/48. Następny etap: LIGHT PKiN, potem SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/pkin-trunks-v1-seasons-v1.json).


## 2026-12-23 — Warszawa, PKiN: LIGHT i SURFACE V1 DONE

`warszawa-pkin:LIGHT` i `warszawa-pkin:SURFACE`: w nocy świeci iluminowana wieża z białym zegarem i bursztynową iglicą, 151 okien pałacu ma osobne poziomy światła, świecą też okna miasta i siedem latarni z BASE. Niskie skrzydła nie mają reflektorów. Układ iluminacji porównano z nocnym zdjęciem NosyLens z Commons (CC BY-SA 4.0, tylko referencja, bez kopiowania pikseli); prawdziwa iluminacja zmienia kolory, warstwa ma stałą ciepłą biel. Śnieg leży na dachach, gzymsach, attykach, parapetach, drzewach, krzewach, trawnikach i placu ze śladami. Maska mokrości ma dziewięć klas materiałów. `water_mask.png` ma udokumentowane wyłączenie, bo w kadrze nie ma wody. Tolerowane: cienki lub przerwany śnieg na części gzymsów, uproszczone odbicia latarni. Obejrzano maskę mokrości, krawędzie śniegu na czarnym i kontrastowym tle oraz kompozyty: noc, śnieg i mokro. Bez nowej generacji. Pełny odczyt SHA-256 17/17 z rewizji faa7968. Assets-v1 102/610, lokalne 48/48. Następny etap: PREVIEW i QA PKiN. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/pkin-light-v1-surface-v1.json).


## 2026-12-23 — Warszawa, PKiN gotowy: PREVIEW i QA DONE, trzecia kompletna scena assets-v1

`warszawa-pkin` ma komplet 12 etapów: sześć złożeń (wiosna, lato, pogodna noc, deszcz, zima, mgła), arkusz alfy, manifest i paczkę ZIP z listą autorów. Przegląd wykrył wadę złożenia: we mgle wieża stojąca za korpusem była od niego ostrzejsza. Mgłę podwyższono; pozostałe pięć złożeń się nie zmieniło. Animacji, aplikacji i ekranu samochodu nie sprawdzano, a ze zdjęciami nie porównywano ponownie. Nadal otwarte: ekrany 1600×720 i 1920×720 przycinają wieżę przy pełnym wypełnieniu, co musi rozwiązać kadrowanie w aplikacji. Bez nowej generacji. Pełny odczyt SHA-256 12/12 z rewizji d279525. Assets-v1 104/610, lokalne 48/48. Następny etap: `krakow-sukiennice:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/pkin-preview-v1-qa.json).


## 2026-12-23 — Kraków, Sukiennice: BASE V2 i DEPTH V1 DONE

`krakow-sukiennice:BASE` i `krakow-sukiennice:DEPTH`: najlepszy master naprawiono bez nowej generacji. Budynek dostał brakujące narożne wieżyczki z ciemnymi kopułkami, złożone z jego własnego kamienia i kopułki z naszego mastera zamku Książ. Zniknął zielony i różowy nalot ze sterczyn, attyki i gzymsów, a w szczelinach po bokach stoją dalekie kamienice z naszego mastera Opola. Warstwy podzielono od nowa: kamienice, Sukiennice, bruk. Porównano ze zdjęciem VisitMałopolska i archiwalnym zdjęciem CAF (tylko referencja, bez kopiowania pikseli); zdjęcia z Commons wybranego w REF nie pobrano (429). Tolerowane: mniejsze wieżyczki, górna hala w jednej płaszczyźnie z podcieniami, uproszczony środkowy szczyt i bramy. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji a4bf359. Assets-v1 106/610, lokalne 48/48. Następny etap: TRUNKS i sezony Sukiennic (na placu nie ma drzew, więc prawdopodobne wyłączenia), potem LIGHT. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/sukiennice-base-v2-depth-v1.json).


## 2026-12-23 — Kraków, Sukiennice: LIGHT i SURFACE V1 DONE, TRUNKS i pory roku N_A

`krakow-sukiennice:LIGHT` i `krakow-sukiennice:SURFACE`: nocą podcienia świecą bursztynowo od dwunastu latarni, attyka i środkowy ryzalit są oświetlone od dołu, a światło z arkad pada smugami na bruk. Układ iluminacji porównano z dwoma nocnymi zdjęciami z Commons (Mark Woolford, Michel Zacharz; tylko referencja, bez kopiowania pikseli). Śnieg leży na attyce, gzymsach, balustradach, dachach wieżyczek i bruku ze śladami; pod dachem podcieni jest sucho i bez śniegu. `water_mask.png` ma udokumentowane wyłączenie. TRUNKS, SPRING, SUMMER, AUTUMN i WINTER mają N_A: na zdjęciach całej elewacji z 2019 i 2022 r. nie ma drzew, trawy ani rabat, więc pory roku pokażą niebo, pogoda i śnieg. Tolerowane: umowny podział świecących okien piętra i nieregularne najwęższe szprosy bram. Obejrzano maski, krawędzie śniegu na czarnym i kontrastowym tle oraz pięć kompozytów. Bez nowej generacji. Pełny odczyt SHA-256 17/17 z rewizji 6ebdc1c. Assets-v1 108/610 DONE i 5 N_A, lokalne 48/48. Następny etap: PREVIEW i QA Sukiennic. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/sukiennice-light-v1-surface-v1.json).


## 2026-12-23 — Kraków, Sukiennice gotowe: PREVIEW i QA DONE, czwarta kompletna scena assets-v1

`krakow-sukiennice` ma zamknięte wszystkie 12 etapów (7 DONE, 5 N_A, bo na placu nie ma roślinności): sześć złożeń, arkusz alfy, manifest i paczka ZIP. Przegląd wykrył wadę złożenia: mgła urywała się nad podcieniami, a piętro pozostawało całkiem ostre. Mgłę podwyższono; pozostałe pięć złożeń się nie zmieniło. Wiosna i lato różnią się tylko chmurami. Animacji, aplikacji i ekranu samochodu nie sprawdzano, a ze zdjęciami nie porównywano ponownie. Bez nowej generacji. Pełny odczyt SHA-256 14/14 z rewizji 92a3208. Assets-v1 110/610 DONE i 5 N_A, lokalne 48/48. Następny etap: `gdansk-zuraw:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/sukiennice-preview-v1-qa.json).


## 2026-12-23 — Gdańsk, Żuraw: BASE V2 i DEPTH V1 DONE

`gdansk-zuraw:BASE` i `gdansk-zuraw:DEPTH`: najlepszy master naprawiono bez nowej generacji. Prawie czarne drewno ma teraz brąz odnowionego Żurawia, uszkodzoną chorągiewkę zastąpił złoty żuraw, a biała kamienica po prawej, której tam nie ma, ustąpiła ceglanemu segmentowi z dużymi oknami z sąsiedniej fasady. Zniknął zielony i różowy nalot z dachów, kominów i szczytów. Warstwy podzielono od nowa: zabudowa, promenada z nabrzeżem, woda; plany głębi to kamienice, Żuraw, nabrzeże z Motławą. Porównano ze zdjęciami Narodowego Muzeum Morskiego i panoramą Długiego Pobrzeża (tylko referencja, bez kopiowania pikseli); zdjęcia z Commons wybranego w REF nie pobrano (429). Tolerowane: widok niemal na wprost, węższy dźwig, umowne kamienice i uproszczony Ośrodek Kultury Morskiej. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 18/18 z rewizji 21f528d. Assets-v1 112/610 DONE i 5 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Żurawia (tylko trzy donice), potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/zuraw-base-v2-depth-v1.json).


## 2026-12-23 — Gdańsk, Żuraw: pory roku, LIGHT i SURFACE V1 DONE, TRUNKS N_A

`gdansk-zuraw:LIGHT`, `SURFACE` i cztery pory roku: nocą ceglane baszty są oświetlone ciepło od dołu, pod okapami i na narożach dachów świeci rząd lampek, a nadwieszenia drewnianego dźwigu mają chłodne światło. Okna, witryny i pięć latarni odbijają się na Motławie. Układ porównano z dwoma nocnymi zdjęciami z Commons (Wolskaola, Grażyna Adamczyk; tylko referencja, bez kopiowania pikseli). Śnieg leży na dachach, szczytach, parapetach, donicach i promenadzie, woda pozostaje bez śniegu i ma pełną `water_mask.png`. Trzy donice zielenią się wiosną i latem, żółkną jesienią (liście ze zdjęcia ImreKiss, CC BY 3.0), zimą zostają gałązki z BASE. TRUNKS ma N_A, bo w kadrze nie ma drzew. Tolerowane: niewidoczne oprawy iluminacji, umowny podział świecących okien, regularna siatka spoin w śniegu na dachówce, nierówna stopa latarni x 1466. Obejrzano maski, krawędzie śniegu na czarnym i kontrastowym tle oraz siedem kompozytów. Bez nowej generacji. Pełny odczyt SHA-256 24/24 z rewizji 90d2b69. Assets-v1 118/610 DONE i 6 N_A, lokalne 48/48. Następny etap: PREVIEW i QA Żurawia. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/zuraw-seasons-v1-light-v1-surface-v1.json).


## 2026-12-23 — Gdańsk, Żuraw gotowy: PREVIEW i QA DONE, piąta kompletna scena assets-v1

`gdansk-zuraw:PREVIEW` i `gdansk-zuraw:QA`: sześć złożeń, arkusz alfy, manifest i `scene.zip`. Przegląd wykrył błąd w DEPTH V1: skośny pasek krawędzi dachu lewej baszty należał do planu tylnego, więc bielał we mgle i zimą był bez śniegu. Poprawiono maski i przeliczono światło, śnieg oraz mokrość. Mgła sięga teraz nad wodę. Bez nowej generacji. Pełny odczyt SHA-256 33/33 z osobnego klonu, rewizja e13b46c. Assets-v1 120/610 DONE i 6 N_A, lokalne 48/48. Następny krok: BASE Wrocławia (`wroclaw-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/zuraw-preview-v1-qa.json).


## 2026-12-23 — Poznań, Ratusz: BASE V2 i DEPTH V1 DONE

`poznan-ratusz:BASE` i `poznan-ratusz:DEPTH`: najlepszy master naprawiono bez nowej generacji. Loggia ma rytm prawdziwej elewacji: 5 arkad na środkowej kondygnacji i 10 na górnej (wcześniej po 6). Wieżyczka koziołków dostała brakującą kondygnację z arkadą, chorągiewkę na iglicy zastąpił biały orzeł, a pilastry zewnętrzne mają bladą zieleń. Margines nad wieżą ma 26 px zamiast 11, zniknął zielony i różowy nalot z attyki, wieżyczek i dachów. Warstwy podzielono od nowa: kamienice, ratusz z latarniami, bruk; latarnie należą do przedniego planu głębi. Porównano ze zdjęciem A. Savina z Commons (CC BY-SA 3.0 / FAL, tylko referencja, bez kopiowania pikseli). Tolerowane: widok na wprost, szersza arkada portalu, trzech zamiast czterech władców po każdej stronie zegara, umowne kamienice. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji ef02528. Assets-v1 122/610 DONE i 6 N_A, lokalne 48/48. Wrocław pominięto, bo miał ważny lease innego przebiegu. Następny etap: TRUNKS i pory roku Ratusza (brak roślinności, prawdopodobne wyłączenia), potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/poznan-base-v2-depth-v1.json).


## 2026-12-23 — Poznań, Ratusz gotowy: LIGHT, SURFACE, PREVIEW i QA DONE, szósta kompletna scena assets-v1

`poznan-ratusz` ma zamknięte wszystkie 12 etapów (7 DONE, 5 N_A, bo w kadrze nie ma roślinności). Nocą loggie i portal świecą ciepło, elewacja, zegar i wieża mają jaśniejszą iluminację, a cztery latarnie oświetlają rynek. Śnieg leży na dachach, kopułkach, gzymsach, schodach i bruku; w loggiach i podcieniach jest sucho. `water_mask.png` ma udokumentowane wyłączenie. Poprawiono okna zlewające się ze ścianą loggii, szprosy parteru, śnieg na okapach wieżyczek i przy kominach. Układ iluminacji jest własny: nocnego zdjęcia z Commons nie dało się pobrać (429), więc go nie porównano. Tolerowane: umowny podział świecących okien, siatka spoin na zaśnieżonej dachówce, wiosna i lato różnią się tylko chmurami. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 28/28 z osobnego klonu, rewizja e932af2. Assets-v1 126/610 DONE i 11 N_A, lokalne 48/48. Następny etap: BASE Wrocławia (`wroclaw-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/poznan-light-v1-surface-v1-preview-v1-qa.json).


## 2026-12-23 — Wrocław, Stary Ratusz: BASE V2 i DEPTH V1 DONE

`wroclaw-ratusz:BASE` i `wroclaw-ratusz:DEPTH`: najlepszy master naprawiono bez nowej generacji. Wschodnia elewacja, wcześniej cała z piaskowca, jest teraz ceglana; cegła pochodzi z południowego skrzydła tego samego mastera. Szczyt ma kremowe tynki i ciemny maswerk, a główny dach szkliwione dachówki w ukośnych pasach. Zniknął zielony i różowy nalot z hełmu, sterczyn i kamienic, a chorągiewka jest złocona. Warstwy podzielono od nowa: kamienice, ratusz z latarniami, bruk; latarnie należą do przedniego planu głębi. Porównano ze zdjęciem Freda Romero z Commons (CC BY 2.0, tylko referencja, bez kopiowania pikseli). Tolerowane: brak dwóch schodkowych szczytów po bokach, umowny portal i figury, uproszczone skrzydło południowe, kwadratowy trzon wieży i niebieska tarcza zegara. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji 2f1d78d. Assets-v1 128/610 DONE i 11 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Wrocławia (prawdopodobne wyłączenia), potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/wroclaw-base-v2-depth-v1.json).


## 2026-12-23 — Wrocław, Stary Ratusz gotowy: LIGHT, SURFACE, PREVIEW i QA DONE, siódma kompletna scena assets-v1

`wroclaw-ratusz` ma zamknięte wszystkie 12 etapów (7 DONE, 5 N_A, bo w kadrze nie ma roślinności). Nocą ciepłe światło biegnie od bruku w górę ceglanych ścian, najjaśniejsze są narożny wykusz i szczyt z zegarem, słabiej świeci wieża; cztery latarnie oświetlają rynek. Śnieg leży na dachach, hełmach, gzymsach, sterczynach, parapetach, schodach i bruku; drzwi i szyby są wolne od śniegu. `water_mask.png` ma udokumentowane wyłączenie. Poprawiono okna zlewające się z oświetloną ścianą, witryny kamienic, granicę światła na dachu oraz śnieg zakrywający szpice sterczyn. Układ iluminacji jest własny: Commons odmówiło pobrania (429), więc nie porównano go z nocnym zdjęciem. Tolerowane: umowny podział świecących okien, siatka spoin na zaśnieżonej dachówce, wiosna i lato różnią się tylko chmurami. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 28/28 z osobnego klonu, rewizja 47cf793. Assets-v1 132/610 DONE i 16 N_A, lokalne 48/48. Następny etap: BASE Łodzi (`lodz-manufaktura`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/wroclaw-light-v1-surface-v1-preview-v1-qa.json).


## 2026-12-23 — Łódź, Manufaktura: BASE V2 i DEPTH V1 DONE

`lodz-manufaktura:BASE` i `lodz-manufaktura:DEPTH`: najlepszy master naprawiono bez nowej generacji. Na placu jest kanał wodny, którego brakowało: trzy baseny w ceglanym obramowaniu wzdłuż budynku. Zniknął zielony i różowy nalot z dachów i wieży, a krawędzie dachów są gładkie. Bezlistne krzewy zdjęto z donic, wrócą jako TRUNKS i pory roku. Warstwy podzielono od nowa: skrzydło w głębi, wykańczalnia z latarniami i donicami, bruk z kanałem. Porównano ze zdjęciem Michała Węzowskiego z Commons (CC BY-SA 4.0, tylko referencja, bez kopiowania pikseli). Tolerowane: dwie kondygnacje okien zamiast trzech, umowny szklany portal, dwuramienne latarnie, brak ceglanego budynku po prawej i balustrad. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 21/21 z rewizji 847fc6e. Assets-v1 134/610 DONE i 16 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Łodzi, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/lodz-base-v2-depth-v1.json).


## 2026-12-23 — Łódź, Manufaktura gotowa: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, ósma kompletna scena assets-v1

`lodz-manufaktura` ma zamknięte wszystkie 12 etapów. W czterech donicach rosną krzewy: wiosną jasnozielone, latem gęste, jesienią żółte, zimą bezlistne (liście ze zdjęcia ImreKiss, CC BY 3.0; gałęzie z własnej grafiki). Nocą światło pnie się po ceglanych filarach i wieży, wejście świeci od środka, w głębi palą się kinkiety, a okna odbijają się w kanale. Śnieg leży na dachach, gzymsach, parapetach, daszku, latarniach, murkach i bruku; pod daszkiem jest go mało, a woda pozostaje bez śniegu i ma własną `water_mask.png`. Poprawiono maskę krzewów z resztkami cegły, zbyt równą iluminację, płaskie światło okien, kratę w odbiciach i pas śniegu na krawędzi kadru. Układ iluminacji jest własny: znalezione nocne zdjęcie z Commons pokazuje wnętrze galerii, więc nie było z czym porównać elewacji. Tolerowane: umowny podział świecących okien, miejscami przerywane szprosy, wyraźny obrys dachu w odbiciu nieba na mokrym bruku, woda w basenach zimą. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 38/38 z osobnego klonu, rewizja 5700c4f. Assets-v1 143/610 DONE i 16 N_A, lokalne 48/48. Następny etap: BASE Katowic (`katowice-spodek`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/lodz-trunks-seasons-light-surface-preview-v1-qa.json).


## 2026-12-23 — Katowice, Spodek: BASE V2 i DEPTH V1 DONE

`katowice-spodek:BASE` i `katowice-spodek:DEPTH`: najlepszy master naprawiono bez nowej generacji. Płaski walec na dachu zastąpił świetlik o prawdziwym kształcie: szklany pas i ciemna, zaokrąglona kopuła. Zniknął zielony i różowy nalot oraz resztki kwiatów na lewym tarasie, krawędź dachu jest gładka, a balustrady na tle nieba są odtworzone. Warstwy podzielono od nowa: Centrum Kongresowe w głębi, hala z rampami, schodami, latarniami i donicami, płyta placu. Kształt świetlika porównano z oficjalnym schematem ze strony Spodka (tylko referencja, bez kopiowania pikseli). Zdjęcia z Commons nie dało się pobrać (429), więc ramp i podpór nie porównano ze zdjęciem frontu. Tolerowane: umowny układ ramp, tarasów i podpór, świetlik widoczny nieco wyżej niż z bliska, wypoziomowany dach, umowne latarnie i donice. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji b700323. Assets-v1 145/610 DONE i 16 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Spodka, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/spodek-base-v2-depth-v1.json)


## 2026-12-23 — Katowice, Spodek gotowy: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, dziewiąta kompletna scena assets-v1

`katowice-spodek` ma zamknięte wszystkie 12 etapów. W trzech donicach rosną niskie krzewy: wiosną jasnozielone, latem gęste, jesienią żółte i rdzawe, zimą bezlistne (liście ze zdjęcia ImreKiss, CC BY 3.0; gałęzie z własnej grafiki). Nocą białe smugi pną się po łuskach misy, pierścień dachu jest równo oświetlony, a świetlik, parter i Centrum Kongresowe świecą od środka. Śnieg leży na świetliku, krawędzi dachu, tarasie, rampach, schodach, latarniach, donicach i placu; przewieszona misa zostaje czysta. Poprawiono poszarpane szyby drzwi, płaskie światło okien, uskoki odbicia w mokrym placu, ziarno kamienia w śniegu i osadzenie krzewów. Układ światła pochodzi z opisu koncepcji Philips z 2015 r.; nocnego zdjęcia z Commons nie dało się pobrać (429), więc go nie porównano. Tolerowane: ciepły kolor szyb świetlika, umowne wnętrza, liczba smug i gatunek krzewów, wyraźny obrys okapu w odbiciu. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 29/29 z osobnego klonu, rewizja 00b9943. Assets-v1 154/610 DONE i 16 N_A, lokalne 48/48. Następny etap: BASE Gdyni (`gdynia-dar-pomorza`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/spodek-trunks-seasons-light-surface-preview-v1-qa.json).


## 2026-12-23 — Gdynia, Dar Pomorza: BASE V2 i DEPTH V1 DONE

`gdynia-dar-pomorza:BASE` i `gdynia-dar-pomorza:DEPTH`: najlepszy master naprawiono bez nowej generacji. Poszarpane olinowanie narysowano od nowa jako ciągłe liny, które łączą się z zachowanymi przed budynkami; doszedł gafel. Z masztów, żagli, bukszprytu i dachów zniknął fioletowy i zielony nalot. Kadr odbito, więc dziób jest po lewej, w stronę morza, jak przy obecnym nabrzeżu. Donice są puste, krzewy wrócą jako TRUNKS i pory roku. Warstwy podzielono od nowa: budynki i nabrzeże, statek z takielunkiem, woda. Z Commons udało się obejrzeć tylko jedną miniaturę statku; zdjęcie z REF zwróciło 429, więc szczegółów takielunku nie porównano. Tolerowane: umowne budynki w tle, uproszczone prowadzenie lin, drobne jasne obwódki przy linach przed budynkami, brak nazwy na rufie, cienkie liny słabo widoczne nocą. Obejrzano krawędzie na jasnym i ciemnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 17/17 z rewizji 970d101. Assets-v1 156/610 DONE i 16 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Gdyni, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/gdynia-base-v2-depth-v1.json)


## 2026-12-23 — Gdynia, Dar Pomorza gotowa: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, dziesiąta kompletna scena assets-v1

`gdynia-dar-pomorza` ma zamknięte wszystkie 12 etapów. W dwóch donicach na nabrzeżu rosną niskie krzewy: wiosną jasnozielone, latem gęste, jesienią żółte i rdzawe, zimą bezlistne (liście ze zdjęcia ImreKiss, CC BY 3.0; gałęzie z własnej grafiki). Nocą światło z pokładu pnie się po masztach i zwiniętych żaglach, świecą bulaje, sterówka i budynki, a całość odbija się w wodzie. Śnieg leży na żaglach, bukszprycie, dachach, parapetach, donicach i nabrzeżu; woda zostaje bez śniegu i ma własną `water_mask.png`. Poprawiono jasne kropki w wantach, zbyt ostre fale w odbiciu, fałszywy bulaj na rufie, uskok światła na donicach i zbędne obrysy śniegu. Układ iluminacji jest własny: nocnego zdjęcia statku nie znaleziono, więc go nie porównano. W kadrze nie ma lamp, dlatego `lamps_mask.png` jest wyłączona z uzasadnieniem. Tolerowane: umowne wnętrza i wybór świecących okien, przerywane fragmenty lin przed oknami i ośnieżonymi dachami, słabo widoczny śnieg na białych łodziach, umowny gatunek krzewów. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 28/28 z osobnego klonu, rewizja cfd6465. Assets-v1 165/610 DONE i 16 N_A, lokalne 48/48. Następny etap: BASE Szczecina (`szczecin-waly-chrobrego`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/gdynia-trunks-seasons-light-surface-preview-v1-qa.json).


## 2026-12-23 — Szczecin, Wały Chrobrego: BASE V2 i DEPTH V1 DONE

`szczecin-waly-chrobrego:BASE` i `szczecin-waly-chrobrego:DEPTH`: najlepszy master naprawiono bez nowej generacji. Fontanna ma teraz pustą niszę z gładkiego kamienia i lustro wody zamiast wymyślonej muszli i stworów, a po bokach stoją dwie figury w małych niszach. Kolumny z żeliwnymi lampami stały się kamiennymi wieżami-latarniami. Prześwity pawilonów są czyste, zniknął fioletowy i zielony nalot, a środek dachu muzeum ma kolor łupkowy. Warstwy podzielono od nowa: muzeum w głębi, tarasy z pawilonami, wieżami, schodami i fontanną, plac. Porównano z oficjalnym zdjęciem z REF i zdjęciem z drona (tylko referencja, bez kopiowania pikseli); zdjęć z Commons nie dało się pobrać (429). Tolerowane: kadr z dolnego placu, więc bez Odry, figury z własnego mastera Częstochowy, które nie są portretami Jana z Kolna i Wyszaka, balustrada tralkowa zamiast parapetu z herbami, muzeum bliżej tarasu niż w rzeczywistości, umowna liczba lamp. Obejrzano krawędzie na białym i czarnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 17/17 z rewizji 0dced9e. Assets-v1 167/610 DONE i 16 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Szczecina, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/szczecin-base-v2-depth-v1.json)


## 2026-12-23 — Szczecin, Wały Chrobrego gotowe: LIGHT, SURFACE, PREVIEW i QA DONE, jedenasta kompletna scena assets-v1

`szczecin-waly-chrobrego` ma zamknięte wszystkie etapy. W kadrze nie ma roślin, więc TRUNKS i cztery pory roku są N_A z uzasadnieniem. Nocą świeci front muzeum z wielkim oknem, kule i szczyty wież-latarni, pawilony od środka, nisza fontanny odbita w wodzie i dwie figury. Śnieg leży na dachach, gzymsach, balustradach, poręczach, stopniach i placu; woda w basenie zostaje odkryta i ma własną `water_mask.png`. Poprawiono okna zlewające się z elewacją, uskoki światła na pawilonach, podwójne pasy śniegu na schodach i okna przebijające przez śnieg na balustradzie. Opis miejski potwierdza, co jest oświetlone, ale siła, barwa i kierunki światła są własne: nocnego zdjęcia nie dało się pobrać (429). Tolerowane: umowne światło we wnętrzach pawilonów i wybór świecących okien, śnieg tylko na części górnych stopni, woda w fontannie także zimą. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 21/21 z osobnego klonu, rewizja bce2777. Assets-v1 171/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Bydgoszczy (`bydgoszcz-spichrze`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-23/szczecin-light-v1-surface-v1-preview-v1-qa.json)


## 2026-12-24 — Bydgoszcz, spichrze: BASE V2 i DEPTH V1 DONE

`bydgoszcz-spichrze:BASE` i `bydgoszcz-spichrze:DEPTH`: najlepszy master naprawiono bez nowej generacji. Prawy spichrz ma teraz ostrołukowy szczyt i wygięty dach, jak w rzeczywistości. Wymyślone kominy zastąpiły lukarny. Drzewa, żywopłot i krzewy usunięto, a elewacje i promenadę za nimi odtworzono; rośliny wrócą jako TRUNKS i pory roku. Brda jest neutralna: zostały fale i słabe odbicie budynków. Balustrada jest jednolita, a latarnia ma głowicę. Warstwy podzielono od nowa: kamienice w głębi, trzy spichrze, promenada z nabrzeżem i wodą. Porównano ze zdjęciem z REF (Mariusz Guć, CC BY-SA 4.0, tylko referencja, bez kopiowania pikseli). Tolerowane: umowne kamienice po lewej, bez Poczty Głównej, banku i rzeźby nad rzeką; szerszy prawy łuk; ściana boczna zamiast kremowego budynku po prawej; umowny układ belek, okien i lukarn; szachulec na parterze. Obejrzano krawędzie na jasnym i ciemnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji 24c7884. Assets-v1 173/610 DONE i 21 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Bydgoszczy, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/bydgoszcz-base-v2-depth-v1.json)


## 2026-12-24 — Bydgoszcz, spichrze gotowe: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, dwunasta kompletna scena assets-v1

`bydgoszcz-spichrze` ma zamknięte wszystkie 12 etapów. Za balustradą rosną dwie lipy, żywopłot na trawniku i krzewy przy spichrzach: wiosną jasnozielone, latem gęste, jesienią żółte i rdzawe, zimą bezlistne (zdjęcia Horsta Bechtela, ImreKiss, Piotra Kożurny i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą ciepłe światło pnie się po trzech szachulcowych szczytach, świecą okna, lukarny i latarnia, a całość odbija się w Brdzie. Śnieg leży na dachach, parapetach, żywopłocie, gałęziach, balustradzie i promenadzie; stromy dół wygiętego dachu i woda zostają odkryte, a woda ma własną `water_mask.png`. Poprawiono plamy w trawniku, krzew urwany przy krawędzi kadru, zbyt równe światło na szczytach, poszarpane szyby kamienic i twardy wzór spoin na ośnieżonych dachach. Układ iluminacji jest własny: nocnego zdjęcia nie udało się otworzyć (429). Tolerowane: gatunki roślin, wnętrza i wybór świecących okien umowne; żywopłot, trawnik i młodsze drzewo pochodzą z pierwszego mastera, nie ze zdjęcia; zimą w wodzie zostaje odbicie bez bieli dachów. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 34/34 z osobnego klonu, rewizja b3ce3b0. Assets-v1 182/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Torunia (`torun-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/bydgoszcz-trunks-seasons-light-surface-preview-v1-qa.json)


## 2026-12-24 — Toruń, ratusz: BASE V2 i DEPTH V1 DONE

`torun-ratusz:BASE` i `torun-ratusz:DEPTH`: dwa własne mastery połączono i naprawiono bez nowej generacji. Wieża z zegarami stoi teraz za narożną wieżyczką, a nie na lewym skraju. Zniknęło twarde słońce z prawej elewacji: ściana i bliższa połać to odbita lewa strona mastera, a szczyt, portal i dalszy dach są własne. Rynek domykają kamienice i latarnie z naszych warstw Wrocławia i Poznania, bruk sięga krawędzi kadru, a fioletowe tło zastąpiła prawdziwa alfa. Warstwy: kamienice, ratusz z wieżą, płyta rynku. Zdjęcia z REF nie dało się pobrać (429), więc porównano z inną fotografią tego narożnika (Zygmunt Borowski, Flickr, wszelkie prawa zastrzeżone, tylko referencja, bez kopiowania pikseli). Tolerowane: obie elewacje i obie ściany wieży mają podobny układ przez odbicie; kamienice są umowne, nie toruńskie; brak pomnika Kopernika i drzew; ciemniejsze pasy przy cokole widoczne w powiększeniu. Obejrzano krawędzie na jasnym i ciemnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji 6d6461c. Assets-v1 184/610 DONE i 21 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Torunia, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/torun-base-v2-depth-v1.json)


## 2026-12-24 — Toruń, ratusz gotowy: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, trzynasta kompletna scena assets-v1

`torun-ratusz` ma zamknięte wszystkie 12 etapów. Na bruku przed prawym frontem stoją dwie lipy: wiosną jasnozielone, latem gęste, jesienią żółte z opadłymi liśćmi, zimą bezlistne (zdjęcia Horsta Bechtela, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocne zdjęcie tego narożnika pokazuje tam drzewa, dlatego etapów roślin nie oznaczono jako N_A. Nocą bursztynowe światło pnie się po wieży i obu szczytach, narożna wieżyczka świeci od środka, ściany są ciemniejsze, a dachy ciemne, jak na zdjęciu Artura Bogackiego (wszelkie prawa zastrzeżone, tylko referencja, bez kopiowania pikseli). Śnieg leży na dachach, gzymsach, parapetach, wieży, gałęziach i rynku. Poprawiono poszarpane szyby, zielony nalot na oświetlonym kamieniu, skok jasności na wieży i gołe pasy dachówki przy rynnie. Tolerowane: gatunek, liczba i miejsce drzew umowne; część okien ratusza świeci, choć na zdjęciu są ciemne; rozkład kałuż światła własny. Wody w kadrze nie ma. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 33/33 z osobnego klonu, rewizja f5cff7f. Assets-v1 193/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Lublina (`lublin-brama-krakowska`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/torun-trunks-seasons-light-surface-preview-v1-qa.json)


## 2026-12-24 — Lublin, Brama Krakowska: BASE V2 i DEPTH V1 DONE

`lublin-brama-krakowska:BASE` i `lublin-brama-krakowska:DEPTH`: najlepszy master naprawiono bez nowej generacji. Wieża ma teraz białą kondygnację z balkonem pod zegarem, brązowy hełm zamiast zielonego i pełną złoconą iglicę, która wcześniej była ucięta. Z ceglanego trzonu zniknęły wymyślone jasne łaty, są cztery okna, a łuk przejazdu jest okrągły. Cała brama mieści się w kadrze z zapasem u góry; kamienicę po lewej i bruk przedłużono. Warstwy: wieża trynitarska z daleką ulicą, brama z kamienicami, plac ze słupkami. Zdjęcia z REF nie dało się pobrać (429), więc porównano ze zdjęciem PAP z tego samego placu i ze zdjęciem z drona (tylko referencja, bez kopiowania pikseli). Tolerowane: uproszczony ornament na iglicy, zbyt szeroka lewa półbaszta, umowny układ żółtego skrzydła po prawej, brak donic i latarni, drobne uskoki dachu po lewej. Obejrzano krawędzie na jasnym i ciemnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji 8bb4990. Assets-v1 195/610 DONE i 21 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Lublina, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/lublin-base-v2-depth-v1.json)


## 2026-12-24 — Lublin, Brama Krakowska gotowa: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, czternasta kompletna scena assets-v1

`lublin-brama-krakowska` ma zamknięte wszystkie 12 etapów. Na placu stoją cztery duże, okrągłe donice z małymi drzewkami o kulistych koronach, bo takie widać na zdjęciu z drona (In Your Pocket, tylko referencja): wiosną jasnozielone, latem gęste, jesienią żółte i rdzawe z liśćmi na bruku, zimą bezlistne (zdjęcia ImreKiss, Piotra Kożurny i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świeci wieża z białymi kondygnacjami, tarcza zegara, latarnia hełmu, przejazd i część okien; kamienice są ciemniejsze. Śnieg leży na hełmie, dachach, blankach, gzymsach, słupkach, donicach i placu. Poprawiono zielonkawe przesterowanie w przejeździe, uskoki światła na narożniku wieży, dziury w świecących szybach, za długie pnie i ciemną krawędź donic na śniegu. Układ iluminacji jest własny i z niczym go nie porównano: nocne zdjęcie z Commons (Szater, domena publiczna) dwa razy zwróciło 429. Tolerowane: liczba i miejsca donic umowne (na zdjęciu jest pięć), gatunki umowne, wybór świecących okien umowny, donice nie łapią ciepłego światła placu, sucha posadzka przejazdu z wyraźną granicą mokrego bruku. Latarni i wody w kadrze nie ma, więc `lamps_mask.png` i `water_mask.png` są wyłączone z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 32/32 z osobnego klonu, rewizja bf25ae5. Assets-v1 204/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Rzeszowa (`rzeszow-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/lublin-trunks-seasons-light-surface-preview-v1-qa.json)


## 2026-12-24 — Rzeszów, ratusz: BASE V2 i DEPTH V1 DONE

`rzeszow-ratusz:BASE` i `rzeszow-ratusz:DEPTH`: najlepszy master naprawiono bez nowej generacji. Na szczycie stoi teraz kwadratowa, płaska dzwonnica z arkadkami, dwiema kulami i złotym orłem na pręcie; wcześniej była tam latarnia z kopułką, której ratusz nie ma. Doszły obeliski na ramionach szczytu, mały balkon z drzwiami pod zegarem i fryz arkadkowy z cegłą. Ściany są bielsze, filary podcienia z brązowego piaskowca, dach ciemny, kominy ceglane. Alfę policzono od nowa, bez różowych obwódek i fioletowego nalotu na latarni; orzeł ma 40 px zapasu u góry. Warstwy: daleka ulica z narożną kamienicą, ratusz z północną pierzeją, plac z latarnią i osłoną drzewka. Porównano ze zdjęciem z REF (Agawa288) i zdjęciami Lowdown, Aktrona i Igor123121 z Commons (CC BY i CC BY-SA, tylko referencja, bez kopiowania pikseli). Tolerowane: ciaśniejszy plac, małe pinakle zamiast rzeźbionych głów, tralki zamiast ażurowych balustrad, fryz tylko od frontu, umowne kolory sąsiednich kamienic. Obejrzano krawędzie na jasnym i ciemnym tle, kompozyty dzień/noc oraz mgłę i cząstki między planami. Pełny odczyt SHA-256 19/19 z rewizji 5e830dc. Assets-v1 206/610 DONE i 21 N_A, lokalne 48/48. Następny etap: TRUNKS i pory roku Rzeszowa, potem LIGHT i SURFACE. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/rzeszow-base-v2-depth-v1.json)


## 2026-12-24 — Rzeszów, ratusz gotowy: TRUNKS, pory roku, LIGHT, SURFACE, PREVIEW i QA DONE, piętnasta kompletna scena assets-v1

`rzeszow-ratusz` ma zamknięte wszystkie 12 etapów. W osłonie obok latarni stoi jedno młode drzewo o owalnej koronie, bo takie widać na zdjęciu z rynku (Agawa288, Commons, tylko referencja): wiosną jasnozielone, latem gęste, jesienią żółte i rdzawe z liśćmi na bruku, zimą bezlistne (zdjęcia Horsta Bechtela, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świeci podwójna latarnia, dół ratusza, podcień, zegar i część okien; szczyt i dachy są ciemniejsze, jak na nocnym zdjęciu Aktrona. Śnieg leży na dachach, stopniach szczytów, kominach, gzymsach, balustradzie, latarni, osłonie i placu. Poprawiono okna w podcieniu bez szprosów, ciemne drzewo obok zapalonej latarni, obwódki bez śniegu przy latarni i goły dach przy kominach. Tolerowane: gatunek drzewa umowny, latarni przy ratuszu nie ma w kadrze, tarcza zegara świeci słabo (na zdjęciu nie świeci), wybór okien umowny, sucha posadzka podcienia z wyraźną granicą. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączone z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 35/35 z osobnego klonu, rewizja bdcf821. Assets-v1 215/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Białegostoku (`bialystok-palac-branickich`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/rzeszow-trunks-seasons-light-surface-preview-v1-qa.json)


## 2026-12-24 — Białystok, Pałac Branickich: BASE V2 i DEPTH V1 gotowe, czekają na porównanie ze zdjęciem (REVIEW)

`bialystok-palac-branickich:BASE` i `bialystok-palac-branickich:DEPTH`: najlepszy master naprawiono bez nowej generacji. Arkady ciągnące się przez cały kadr skrócono do krótkich portyków przy pałacu, basen zmniejszono do x 53–91% kadru i osadzono na trawniku, a z wody zniknęły odbicia elewacji. Nagie drzewa wyjęto z BASE; wrócą jako TRUNKS i pory roku. Alfę policzono od nowa, bez różowego i zielonego nalotu na rzeźbach i hełmach. Warstwy: ściana żywopłotu, pałac z portykami, ogród z basenem i rzeźbami. **Nie ma DONE, bo w tym przebiegu nie obejrzano zdjęcia pałacu:** Wikimedia zwróciła 429, jedno ponowienie wysłano omyłkowo przed upływem Retry-After, a limit 20 połączeń się skończył. Proporcje wzięto z zapisanego opisu zdjęcia szlaku miejskiego. Tolerowane: korpus pałacu szerszy niż w opisie, umowny żywopłot w tle i owalny trawnik. Obejrzano krawędzie na jasnym i ciemnym tle, kompozyty dzień/noc oraz mgłę za pałacem i przed nim. Pełny odczyt SHA-256 18/18 z rewizji 0d21f71. Assets-v1 215/610 DONE i 21 N_A, lokalne 48/48. Następny krok: porównanie ze zdjęciem ze szlaki.bialystok.pl, potem TRUNKS i pory roku. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/bialystok-base-v2-depth-v1.json)


## 2026-12-24 — Białystok, Pałac Branickich gotowy: wszystkie etapy DONE, szesnasta kompletna scena assets-v1

`bialystok-palac-branickich` ma zamknięte wszystkie 12 etapów. BASE porównano ze zdjęciem szlaku miejskiego z tej samej strony ogrodu (tylko referencja): bryła, hełmy, portyki i basen się zgadzają, a zielone dachy przebarwiono na grafitowe. Za żywopłotem stoi 20 parkowych drzew, niższych ku pałacowi i wysokich po prawej, przy bukszpanach są pasy kwiatów (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świeci elewacja, podcienia, hełmy i część okien, a w basenie jest ich odbicie. Śnieg leży na dachach, gzymsach, rzeźbach, żwirze i wierzchach bukszpanów; basen ma własną maskę wody, a kałuże na żwirze odbijają otoczenie. Układ iluminacji jest własny: nocne zdjęcie z Commons dwa razy zwróciło 429. Tolerowane: dwie osie okien w skrzydłach zamiast trzech, arkady zamiast kolumn w portykach, wazon na szczycie, owalny trawnik, umowne drzewa i kwiaty, basen bez fontanny. **Błąd w tym przebiegu:** commit 0712e3b opublikował pusty `BACKLOG.json`; przywrócono go w całości następnym commitem cac15df, bez force i bez utraty rekordów. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Bez nowej generacji. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja 1a1bca8. Assets-v1 226/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Olsztyna (`olsztyn-zamek`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/bialystok-base-v3-scene-v1-qa.json)


## 2026-12-24 — Olsztyn, zamek gotowy: wszystkie etapy DONE, siedemnasta kompletna scena assets-v1

`olsztyn-zamek` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciem z parku Podzamcze z tej samej strony Łyny (tylko referencja). Według zdjęcia szczyt jest gładki, bez pinakli, wieża ma dwie białe opaski, a niebieska balustrada jest grafitowa. Zniknęły sadzonki z palikami i ceglane odbicia w wodzie, alfę policzono od nowa. Po bokach i przed murem stoi 13 drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świecą mury, wieża, okno kaplicy i część okien, a w rzece jest ich odbicie. Śnieg leży na dachach, murze, skarpach, moście i gałęziach; Łyna z progiem ma własną maskę wody. Układ iluminacji jest własny: nocnego zdjęcia zamku od rzeki nie udało się otworzyć. Tolerowane: most szerszy i lżejszy niż prawdziwy, próg niski i pod mostem, ostrołukowe blendy, inny układ okien, brak schodkowych szczytów z tyłu i płaczącej wierzby, gatunki drzew umowne. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 48/48 z osobnego klonu, rewizja 19acdff. Assets-v1 237/610 DONE i 21 N_A, lokalne 48/48. Następny etap: BASE Opola (`opole-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/olsztyn-base-v2-scene-v1-qa.json)


## 2026-12-24 — Opole, ratusz gotowy: wszystkie etapy zamknięte, osiemnasta kompletna scena assets-v1

`opole-ratusz` ma zamknięte wszystkie 12 etapów: 11 DONE i TRUNKS jako N_A, bo na rynku w tym kadrze nie ma drzew. Najlepszy master naprawiono bez nowej generacji i porównano z trzema zdjęciami ze strony miasta (Jarosław Małkowski, tylko referencja). Według zdjęć skrzydła mają gładki okap zamiast blanków, niższe ma trzy rzędy okien nad podcieniami, a wyższy blok cztery; na wieży są dwa zegary i szara iglica. Alfę policzono od nowa. W dwóch kwietnikach przy pomniku kwiaty zmieniają się z porami roku. Nocą świeci wieża, podcienia i część okien. Śnieg leży na okapach, blankach wieży, gzymsach, pomniku, ławkach i bruku. W scenie nie ma pikseli cudzych zdjęć; układ iluminacji jest własny, bo nocnego zdjęcia nie znaleziono. Tolerowane: koń stoi spokojnie zamiast się wspinać, wyższy blok jest dłuższy i ma jednakowe okna, pas ślepych arkadek na dole wieży, brak schodów przed podcieniami, umowne kamienice i kwiaty. Wody i latarni w kadrze nie ma, więc `water_mask.png` i `lamps_mask.png` są wyłączone z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 38/38 z osobnego klonu, rewizja 770f3ca. Assets-v1 247/610 DONE i 22 N_A, lokalne 48/48. Następny etap: BASE Kielc (`kielce-palac-biskupow`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/opole-base-v2-scene-v1-qa.json)


## 2026-12-24 — Kielce, Pałac Biskupów Krakowskich gotowy: wszystkie etapy zamknięte, dziewiętnasta kompletna scena assets-v1

`kielce-palac-biskupow` ma zamknięte wszystkie 12 etapów: 11 DONE i TRUNKS jako N_A, bo na dziedzińcu w tym kadrze nie ma drzew. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciem dziedzińca Marcina Karpińskiego (tylko referencja). Według zdjęcia elewacja ma dziewięć osi okien z przerwanymi szczytami, loggia jest z ciemnego marmuru z balustradami i kartuszami, pod gzymsami biegnie sgraffito, wieże mają smuklejsze latarnie, a mur obok pałacu portal i obelisk. Alfę policzono od nowa. Trawniki, strzyżone bukszpany i róże zmieniają się z porami roku. Nocą świeci loggia, podcienia, wieże i część okien. Śnieg leży na dachach, gzymsach, szczytach okien, bukszpanach i bruku. W scenie nie ma pikseli cudzych zdjęć; układ iluminacji jest własny, bo nocnego zdjęcia nie znaleziono. Tolerowane: prawa wieża większa przez kadr z lewej, jednostopniowe hełmy zamiast dwustopniowych, inne lukarny, brak posągów na murach, uproszczone sgraffito i kartusze, dłuższe skrzydła. Wody i latarni w kadrze nie ma, więc `water_mask.png` i `lamps_mask.png` są wyłączone z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 37/37 z osobnego klonu, rewizja 88901ae. Assets-v1 257/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Radomia (`radom-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/kielce-base-v2-scene-v1-qa.json)


## 2026-12-24 — Radom, dawny ratusz gotowy: wszystkie etapy DONE, dwudziesta kompletna scena assets-v1

`radom-ratusz` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciami CIT Radom i PAP (tylko referencja). Według zdjęć korpus, wieża i skrzydło mają pas blanków, prawy koniec to wyższy ryzalit, ściana piętra jest gładka, pod zegarem jest mały kamienny herb, a nad balkonem orzeł; ramy okien są białe. Alfę policzono od nowa. Przed ratuszem stoją dwa kuliste drzewa (liście ze zdjęcia ImreKiss, CC BY; opadłe liście Dmitrija Makeeva, CC BY-SA) i trzy latarnie. Nocą świeci elewacja, zegar, latarnie i część okien. Śnieg leży na blankach, gzymsach, oknach, schodach, trawnikach i bruku. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono, a Commons zwracało 429. Tolerowane: kadr frontalny zamiast ukośnego, wyższe skrzydło po lewej, jaśniejsze drzwi i większe schody, brak balkonu na narożniku, umowne kamienice i gatunek drzew. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja 045d64b. Assets-v1 268/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Częstochowy (`czestochowa-jasna-gora`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/radom-base-v2-scene-v1-qa.json)


## 2026-12-24 — Częstochowa, Jasna Góra gotowa: wszystkie etapy DONE, dwudziesta pierwsza kompletna scena assets-v1

`czestochowa-jasna-gora` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciami Bramy Lubomirskich i wieży (tylko referencja). Wieża stoi niżej, więc krzyż ma 42 px zapasu zamiast 18; krzyż i kula są ciemne, archanioł trzyma miecz prawie poziomo, piaskowiec jest szarobeżowy zamiast ochry, a tło mozaiki turkusowe. Alfę policzono od nowa, także w prześwicie bramy i między prętami ogrodzenia. Za murem i ogrodzeniem stoi sześć drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA), a w kwaterze niskie zimozielone krzewy. Nocą świeci brama, wieża, dziedziniec i część okien. Śnieg leży na dachach, gzymsach, figurach, krzewach i bruku. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono, a pliki z Commons zwracały 429. Tolerowane: brama i wieża w jednym frontalnym kadrze, akantowe wici zamiast panopliów w szczycie, uproszczone skrzydła klasztoru, ciemny zegar na jednej ścianie, czerwone pasy w bruku, brak pachołków z łańcuchem, umowne gatunki drzew. Wody i latarni w kadrze nie ma, więc `water_mask.png` i `lamps_mask.png` są wyłączone z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 42/42 z osobnego klonu, rewizja 0d95bba. Assets-v1 279/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Bielska-Białej (`bielsko-biala-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/czestochowa-base-v2-scene-v1-qa.json)


## 2026-12-24 — Bielsko-Biała, ratusz gotowy: wszystkie etapy DONE, dwudziesta druga kompletna scena assets-v1

`bielsko-biala-ratusz` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciami z visiton.pl, slaskie.travel i whitemad.pl (tylko referencja). Według zdjęć dodano drugie piętro z płycinami, środek fasady ma pięć osi z okrągłymi oknami zamiast trzech, a zamiast łukowego szczytu jest attyka z obeliskami i edykuła z posągiem. Pod balkonem stoją boniowane filary, drzwi są jasne, tynk biały, kamień szarooliwkowy, a galeria i dolny hełm wieży ciemne. Zapas u góry wzrósł z 25 do 48 px. Alfę policzono od nowa. Krzewy z mastera są teraz w warstwach pór roku, latem na parapetach są pelargonie, a za ratuszem stoją cztery drzewa (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świeci ratusz, wieża z zegarami, trzy latarnie i część okien. Śnieg leży na dachach, gzymsach, krzewach i bruku. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono, a Commons zwracało 429. Tolerowane: dłuższe skrzydło boczne i trzy osie frontu zamiast pięciu, brak balustrady na narożnym pawilonie, inne proporcje hełmu, uproszczona edykuła, umowny relief, umowna kamienica, słaba barwna smuga w szprosach kilku okien. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja f5b733f. Assets-v1 290/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Gliwic (`gliwice-radiostacja`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/bielsko-base-v2-scene-v1-qa.json)


## 2026-12-24 — Gliwice, maszt radiostacji gotowy: wszystkie etapy DONE, dwudziesta trzecia kompletna scena assets-v1

`gliwice-radiostacja` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano z sześcioma zdjęciami miasta Gliwice (tylko referencja). Według zdjęć wieża jest smukła i wklęsła, w górnej połowie ma gęstszą kratownicę, a na szczycie mały pomost i cztery ukośne pręty anteny zamiast galerii z iglicą. Drewno jest ciemnobrązowe zamiast pomarańczowego. Zapas u góry wzrósł z 15 do 51 px. Alfę policzono od nowa, także między belkami. Za żywopłotem stoi dwadzieścia drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA), a trawnik zmienia się z porami roku. Nocą świeci wieża z czerwonymi światłami przeszkodowymi, sześć latarni i część okien budynku. Śnieg leży na belkach, stopach wieży, dachach, żywopłocie i trawniku. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono, a plik z Commons zwrócił 429. Tolerowane: umowna liczba przęseł, jeden krzyż w dolnym przęśle, brak anten telefonii, umowny budynek i domy, brak ławek, urządzeń pokazowych i ogrodzenia, umowne gatunki drzew. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja 5b85bd2. Assets-v1 301/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Zabrza (`zabrze-wieza-cisnien`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/gliwice-base-v2-scene-v1-qa.json)


## 2026-12-24 — Zabrze, wieża ciśnień gotowa: wszystkie etapy DONE, dwudziesta czwarta kompletna scena assets-v1

`zabrze-wieza-cisnien` ma zamknięte wszystkie 12 etapów. Wygenerowany master miał złą bryłę (dwa rzędy okien zamiast trzech, zbyt szeroki dach, za niski pion windy), więc wieżę wycięto ze zdjęcia Gabriela Wilka z Wikimedia Commons na licencji CC BY-SA 4.0. **Architektura i złożenia tej sceny są więc na CC BY-SA 4.0 i wymagają podania autora.** Usunięto niebo, młode drzewko, latarnię, ludzi i tabliczki, odtworzono zasłoniętą cegłę, stonowano odbicia w szkle i policzono alfę, także w prześwitach pod zbiornikiem. Zapas u góry wynosi 55 px. Grunt, alejki, żywopłot, domy i pięć latarni są własne. U stóp wieży rosną trawy ozdobne z tego samego zdjęcia, a za żywopłotem szesnaście drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świecą okna, schody za szkłem windy, filary i latarnie. Śnieg leży na dachu, gzymsach, pomoście, trawach i ziemi. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono. Tolerowane: stałe słoneczne cienie na cegle, odtworzony dół ścian, uproszczona boczna ściana windy, umowne domy i gatunki drzew, brak ogrodzenia i niskiego budynku po lewej, śnieg na 6 pikselach skrajnych szyb. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja 56a3013. Assets-v1 312/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Sopotu (`sopot-molo`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/zabrze-base-v2-scene-v1-qa.json)


## 2026-12-24 — Sopot, molo gotowe: wszystkie etapy DONE, dwudziesta piąta kompletna scena assets-v1

`sopot-molo` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciami z locationscout.net, gwcoin.com, worldtravelimages.net i pomorskie.travel (tylko referencja). Zmyśloną gotycką iglicę kościoła zastąpiła ceglana wieża ze szczytami i małą sygnaturką, a kopułę Domu Zdrojowego ostrosłupowy czerwony dach na przeszklonym pasie. Dodano latarnie z kulistymi kloszami: jedną wysoką na molo i siedem na promenadzie. Osiem dużych drzew usunięto z BASE, a ściany za nimi odtworzono z czystych części mastera. Alfę policzono od nowa; morze i molo są osobno. W parku i na skwerze stoi dziewiętnaście drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świecą okna, klosze i latarnia morska, a na wodzie leżą smugi światła. Śnieg leży na dachach, piasku i molo i rzednie przy linii fali. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono. Tolerowane: umowny Dom Zdrojowy, pawilon i wille, schody mola w lewo, stała fala z pianą, brak ludzi i koszy plażowych. Wybrane zdjęcie z Commons zwróciło 429, więc kadr porównano z wcześniejszym opisem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 49/49 z osobnego klonu, rewizja 3140ee1. Assets-v1 323/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Elbląga (`elblag-brama-targowa`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/sopot-base-v2-scene-v1-qa.json)


## 2026-12-24 — Elbląg, Brama Targowa gotowa: wszystkie etapy DONE, dwudziesta szósta kompletna scena assets-v1

`elblag-brama-targowa` ma zamknięte wszystkie 12 etapów. Najlepszy master naprawiono bez nowej generacji i porównano ze zdjęciem Łukasza Witowskiego oraz widokiem z przewodnika miejskiego (tylko referencja). Wieżę zbudowano od nowa z części mastera: jest smukła, z bardziej stromym dachem, ośmiokątnym zegarem, wnęką do ziemi i ceglaną bazą. Zapas u góry wzrósł z 12 do 60 px. Alfę policzono od nowa, także w prześwitach kraty. Za bramą stoi osiem drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świecą okna kamienic i pięć kloszy, a brama jest podświetlona. Śnieg leży na dachach, parapetach, schodach i ulicy. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono, a Commons zwracało 429. Tolerowane: umowne kamienice i długi ceglany budynek po prawej, rzymskie cyfry zegara, uproszczona iglica, szersza jezdnia przy bramie, brak ludzi i pomnika Piekarczyka, umowne gatunki drzew. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 44/44 z osobnego klonu, rewizja 7a03294. Assets-v1 334/610 DONE i 23 N_A, lokalne 48/48. Następny etap: BASE Kalisza (`kalisz-ratusz`). [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/elblag-base-v2-scene-v1-qa.json)


## 2026-12-24 — Kalisz, ratusz gotowy: wszystkie etapy DONE, dwudziesta siódma kompletna scena assets-v1

`kalisz-ratusz` ma zamknięte wszystkie 12 etapów. Wygenerowana bryła była zła (za krótka wieża, brak attyki, kolumny zamiast pilastrów), więc ratusz wycięto ze zdjęcia Peżota z 2018 r. (CC BY-SA 4.0). **BASE i wszystkie złożenia tej sceny są więc na CC BY-SA 4.0 i wymagają podania autora.** Usunięto niebo, ludzi, flagę, kwiaty, ławki, barierki, drzewo i parasole, a zasłonięte ściany odtworzono w płaszczyźnie każdej elewacji. Alfę policzono od nowa, także w prześwitach hełmu i galerii. Zapas u góry wynosi 52 px. Sześć kamienic i wieżyczka kościoła pochodzą ze zdjęć tego samego autora; posadzka, rabaty, ławki i latarnie z własnego mastera. Stoi tu sześć młodych drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA), latem na parapetach są geranie. Nocą świecą okna, cztery klosze i dwa kinkiety, a wieża jest podświetlona. Śnieg leży na dachach, gzymsach, krzewach i posadzce. Układ iluminacji jest własny: nocnego zdjęcia nie znaleziono. Tolerowane: stałe południowe cienie na fasadzie, odtworzone doły ścian, umowne pierzeje z powtórzonymi skrajnymi kamienicami, posadzka i latarnie z mastera, nieruchome zegary, umowne gatunki drzew. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja b2be67b. Assets-v1 345/610 DONE i 23 N_A, lokalne 48/48. Następny etap: `gorzow-katedra:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/kalisz-base-v2-scene-v1-qa.json)


## 2026-12-24 — Gorzów Wielkopolski, katedra gotowa: wszystkie etapy DONE, dwudziesta ósma kompletna scena assets-v1

`gorzow-katedra` ma zamknięte wszystkie 12 etapów. Wygenerowana wieża była zła (za niska nadbudowa zegarowa, bulwiasty hełm, równe rzędy ostrołuków), więc katedrę wycięto ze zdjęcia MOs810 z 2022 r. (CC BY-SA 4.0). **BASE i wszystkie złożenia tej sceny są więc na CC BY-SA 4.0 i wymagają podania autora.** Usunięto niebo, przewody trakcyjne, słupy, znaki, ludzi, drzewa i kiosk, a zasłonięte ściany odtworzono z cegły tego samego zdjęcia. Alfę policzono od nowa. Zapas u góry wzrósł z 13 do 65 px. Ulica z torami, narożna kamienica, krzewy, dwa słupy i sygnalizacja pochodzą z własnego mastera; domy po obu stronach zbudowano z jednego czystego pola tego mastera, a przewody i trzy latarnie dorysowano. Stoi tu jedenaście drzew (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA). Nocą świecą okna i pięć kloszy, a wieża jest podświetlona. Śnieg leży na dachach, hełmie, gzymsach, krzewach i jezdni, z koleinami i odsłoniętymi szynami. Układ iluminacji jest własny: nocne zdjęcie z Commons zwróciło 429. Tolerowane: stałe popołudniowe światło na wieży, odtworzone doły ścian i portal, umowne kamienice zamiast niższej zabudowy, mniej przewodów niż w rzeczywistości, nieruchomy zegar bez widocznych wskazówek (tak jak na zdjęciu), umowne gatunki drzew. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja 24c0e94. Assets-v1 356/610 DONE i 23 N_A, lokalne 48/48. Następny etap: `zielona-gora-ratusz:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/gorzow-base-v2-scene-v1-qa.json)


## 2026-12-24 — Zielona Góra, ratusz gotowy: wszystkie etapy DONE, dwudziesta dziewiąta kompletna scena assets-v1

`zielona-gora-ratusz` ma zamknięte wszystkie 12 etapów. Wygenerowany ratusz był zły (dwie kondygnacje zamiast trzech, inny narożnik i hełm), więc budynek wycięto ze zdjęcia SuperGlob z 2016 r. (CC BY 4.0). **BASE wymaga podania autora zdjęcia, a cała paczka i złożenia są na CC BY-SA 4.0 ze względu na zdjęcia drzew.** Usunięto niebo, stragany, ludzi, parasole, flagi, drzewa, pnącza i kwiaty, a zasłonięte ściany i dachy odtworzono w płaszczyźnie każdej elewacji. Alfę policzono od nowa. Zapas u góry wzrósł z 8 do 55 px. Posadzka i kamienice pochodzą z własnych masterów Zielonej Góry, Kalisza i Gorzowa. Stoją tu cztery duże drzewa i dwa w skrzyniach (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA), latem na parapetach są pelargonie. Nocą świecą okna, sześć kloszy i zegar, a parter i gzymsy są podświetlone według nocnego zdjęcia ratusza. Śnieg leży na dachach, kopułach wieży, gzymsach i posadzce. Tolerowane: odtworzony parter i portal, prawa połowa skrzydła jako odbicie lewej, umowne kamienice i posadzka z płyt, dorysowana chorągiewka, nieruchomy zegar, umowne gatunki drzew. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja baf3689. Assets-v1 367/610 DONE i 23 N_A, lokalne 48/48. Następny etap: `plock-wzgorze-tumskie:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-24/zielona-gora-base-v2-scene-v1-qa.json)

## 2026-12-25 — Płock, Wzgórze Tumskie gotowe: wszystkie etapy DONE, trzydziesta kompletna scena assets-v1

`plock-wzgorze-tumskie` ma zamknięte wszystkie 12 etapów. Wygenerowany master miał zmyślony kościół, domy i przystań, więc sylwetkę wzgórza zbudowano od nowa według zdjęcia widoku ze skarpy: wieża Zegarowa z baniastym hełmem, kopuła i dwie wieże katedry, zamek z białym szczytem, wieża Szlachecka. **BASE nie zawiera pikseli zdjęć**: cegła i dachówka pochodzą z własnego mastera Olsztyna, blacha z Płocka, latarnia hełmu z Kielc. Licencji zdjęcia wzorcowego nie potwierdzono (strona pliku zwracała 429), dlatego było tylko referencją. Kadr odwrócono, rzeka jest po prawej. Zostały molo, ulica i umocniony brzeg z mastera; doszedł most kratowy, a wmalowane drzewa usunięto. Na skarpie i za dachami stoi 59 drzew i krzewów (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA; złożenia są więc na CC BY-SA 4.0). Nocą świecą okna i siedem latarni z odbiciami w Wiśle. Śnieg leży na dachach, zboczu, ulicy i molo, a woda ma własną maskę. Tolerowane: umowne dolne części murów i okna, uproszczone detale wież, umowne zbocze, most i iluminacja, przybliżone położenie mola, brak świerków, umowne gatunki drzew. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 48/48 z osobnego klonu, rewizja 3cc133f. Assets-v1 378/610 DONE i 23 N_A, lokalne 48/48. Następny etap: `legnica-kramy-sledziowe:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/plock-base-v2-scene-v1-qa.json)

## 2026-12-25 — Legnica, Kramy Śledziowe gotowe: wszystkie etapy zamknięte, trzydziesta pierwsza kompletna scena assets-v1

`legnica-kramy-sledziowe` ma zamknięte wszystkie 12 etapów: 7 DONE i 5 N_A, bo na tym placu nie ma drzew ani trawy. Wygenerowany master miał zły kadr, zbyt szerokie domy, zmyślone szczyty i teatr. Rząd zbudowano od nowa, frontalnie, według zdjęcia Kasa Fue z kwietnia 2025 (CC BY-SA 4.0). **BASE nie zawiera pikseli zdjęć**: Wikimedia oddała tylko wersję 500 px, a większe zwróciła z kodem 429, więc zdjęcie posłużyło do odczytania proporcji. Ziarno tynku, skrzydła okien, sgraffito i sklepienia podcieni pochodzą z własnego mastera Legnicy, bruk z Krakowa; szczyty, gzymsy, rury, teatr i latarnię narysowano. Nocą świecą okna, podcienia i dwa klosze latarni. Śnieg leży na dachach, szczytach, gzymsach, parapetach i bruku. Tolerowane: sgraffito z postaciami zamiast medalionów, umowne wnętrza podcieni i iluminacja, uproszczony teatr, bruk w rzędach zamiast łuków, brak rzeźby-makiety przed pierwszym domem, styl gładszy niż w scenach wyciętych ze zdjęć. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 31/31 z osobnego klonu, rewizja 22a63aa. Assets-v1 384/610 DONE i 28 N_A, lokalne 48/48. Następny etap: `tarnow-ratusz:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/legnica-base-v2-scene-v1-qa.json)

## 2026-12-25 — Tarnów, ratusz gotowy: wszystkie etapy DONE, trzydziesta druga kompletna scena assets-v1

`tarnow-ratusz` ma zamknięte wszystkie 12 etapów. Wygenerowany ratusz był zły (zmyślony portal w wieży, za duże woluty, inna galeria), więc budynek wzięto ze zdjęcia MOs810 z listopada 2023 (CC BY 4.0). **BASE wymaga podania autora zdjęcia, a cała paczka i złożenia są na CC BY-SA 4.0 ze względu na zdjęcie drzewa.** Z tego samego zdjęcia pochodzą cztery sąsiednie kamienice, ławki, donica, bruk i większość posadzki. Perspektywę wyprostowano, niebo wycięto, a niskie słońce i długie cienie zamieniono na równe światło. Usunięto flagę, szyldy, plakaty, drzewa, samochód i człowieka. Zapas u góry wzrósł z około 15 do 49 px. Domy przy brzegach kadru są z własnego mastera, a brzegi posadzki dobudowano na zmierzonej siatce płyt. W trzech betonowych donicach stoją małe drzewa o czerwonych liściach, tak jak na zdjęciu (Horst Bechtel, ImreKiss, Dmitry Makeev; CC BY i CC BY-SA). Nocą świecą okna i trzy kinkiety, a ściany i wieża są podświetlone; układ iluminacji jest własny. Śnieg leży na dachach, attyce, gzymsach, ławkach i posadzce. Tolerowane: umowne domy przy brzegach kadru, uproszczone partery bez szyldów, ta sama donica w trzech skalach, ślad bocznego światła na wieży, cienka linia po cieniu na tynku, lustrzany fragment galerii w miejscu flagi, umowny gatunek drzew, nieruchomy zegar. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 44/44 z osobnego klonu, rewizja fcc6549. Assets-v1 395/610 DONE i 28 N_A, lokalne 48/48. Następny etap: `koszalin-katedra:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/tarnow-base-v2-scene-v1-qa.json)


## 2026-12-25 — Koszalin, katedra gotowa: wszystkie etapy DONE, trzydziesta trzecia kompletna scena assets-v1

`koszalin-katedra` ma zamknięte wszystkie 12 etapów. Naprawiono własny master z 7.12.2026, bez nowej generacji i bez pikseli cudzych zdjęć w BASE. Niskie dachy naw bocznych zastąpiono czterema kaplicami ze stromymi miedzianymi dachami i szczytami z jasnymi blendami. Pomnik ma teraz gołą głowę z piuską zamiast mitry, mały pastorał z krucyfiksem i tablicę na cokole. Wieżę obniżono o 8%, więc zapas nad krzyżem wzrósł z 7 do 47 px, i dodano drugi zegar. Bezlistne drzewa usunięto z BASE, a mury, domy, trawnik i posadzkę za nimi odtworzono. Alfę policzono od nowa. Stoją tu trzy świerki, żywopłoty i cztery drzewa liściaste (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA; **warstwy roślin i wszystkie złożenia są na CC BY-SA 4.0**). Nocą świecą okna i trzy latarnie, a mury i pomnik są podświetlone. Śnieg leży na dachach, gzymsach, świerkach, żywopłotach, pomniku i placu. Wygląd sprawdzono na ośmiu miniaturach z Wikimedia Commons; pełny plik zwrócił 429. Tolerowane: za szeroki cokół, uproszczona twarz i tablica bez czytelnego tekstu, równe szczyty kaplic, umowne domy, latarnie i gatunki drzew, szary dach wieży, nieruchome zegary. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 44/44 z osobnego klonu, rewizja 2e33f8f. Assets-v1 406/610 DONE i 28 N_A, lokalne 48/48. Następny etap: `slupsk-ratusz:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/koszalin-base-v2-scene-v1-qa.json)


## 2026-12-25 — Słupsk, ratusz gotowy: wszystkie etapy DONE, trzydziesta czwarta kompletna scena assets-v1

`slupsk-ratusz` ma zamknięte wszystkie 12 etapów. Wygenerowany master pokazywał inny budynek (niski prawy szczyt, otwartą galerię, boczne bramy), więc ratusz narysowano od nowa, na wprost, według podglądu zdjęcia. Ma teraz wąskie lewe skrzydło ze szczytem, trzy jasne pola z parami okien, dach z lukarnami, wieżę z zielonym zegarem i miedzianą latarnią, portal z przedsionkiem i duży schodkowy szczyt z rozetami, przez które widać niebo. **BASE nie zawiera pikseli zdjęć**: Wikimedia zwracała 429, a obejrzany podgląd miał tylko 335 × 500 px. Cegła, dachówka, szyby i latarnia wieży pochodzą z własnego mastera, domy i posadzka z własnych materiałów Zielonej Góry i Lublina. Zapas nad iglicą wzrósł z 3 do 46 px. W dwóch kwaterach murawy stoją cztery drzewa (zdjęcia Horsta Bechtela, PanRedaktora, ImreKiss i Dmitrija Makeeva, CC BY i CC BY-SA; **warstwy roślin i wszystkie złożenia są na CC BY-SA 4.0**). Nocą świecą okna, dwa kandelabry i latarenki portalu, a mury są podświetlone. Śnieg leży na dachach, szczytach, gzymsach, parapetach i placu. Tolerowane: przybliżone detale szczytów i portalu, uproszczony herb, niższa iglica i inna kopułka latarni, umowne domy, lampy i gatunki drzew, nieruchomy zegar, styl gładszy niż w scenach wyciętych ze zdjęć. Wody w kadrze nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 44/44 z osobnego klonu, rewizja abaff37. Assets-v1 417/610 DONE i 28 N_A, lokalne 48/48. Następny etap: `walbrzych-ksiaz:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/slupsk-base-v2-scene-v1-qa.json)


## 2026-12-25 — Wałbrzych, zamek Książ gotowy: wszystkie etapy DONE, trzydziesta piąta kompletna scena assets-v1

`walbrzych-ksiaz` ma zamknięte wszystkie 12 etapów. Naprawiono własny master z 7.12.2026, bez nowej generacji i **bez pikseli cudzych zdjęć w BASE**. Zamek zajmuje teraz połowę szerokości kadru zamiast 61%, a las po bokach i na dole przedłużono fragmentami tego samego mastera. Główna wieża ma wyższą kamienną kondygnację i zielony miedziany hełm, okrągła wieża jest węższa, a mur pruski zastąpił kamienny fryz arkadkowy. Zapas nad krzyżem to 44 px. Las ma 261 koron w trzech porach roku (układ gałęzi: Horst Bechtel i PanRedaktor, CC BY-SA 4.0; liście: ImreKiss, CC BY 3.0; **warstwy koron i wszystkie złożenia są na CC BY-SA 4.0**), a zimą widać bezlistny las z mastera. Nocą świeci 45 z 64 okien, a mury i wieże są podświetlone. Śnieg leży na dachach, gzymsach, tarasie, konarach i świerkach. Wygląd sprawdzono tylko na trzech miniaturach 250 px z Wikimedia Commons; pełny plik dwa razy zwrócił 429. Tolerowane: skrzydło barokowe prawie na wprost, mur pruski w lukarnach, ceglaste dachy (na starszych zdjęciach zielone lub szare), umowne tarasy po prawej, iluminacja i gatunki drzew, powtórzone fragmenty lasu, uproszczony śnieg na lesie. Wody i opraw lamp w kadrze nie widać, więc `water_mask.png` i `lamps_mask.png` są wyłączone z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 45/45 z osobnego klonu, rewizja ee7e3c1. Assets-v1 428/610 DONE i 28 N_A, lokalne 48/48. Następny etap: `region-tatry:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/walbrzych-base-v2-scene-v1-qa.json)


## 2026-12-25 — Tatry, Morskie Oko gotowe: wszystkie etapy zamknięte, trzydziesta szósta kompletna scena assets-v1 i pierwszy region

`region-tatry` ma 11 etapów DONE, a LIGHT ma N_A, bo w kadrze nie ma lamp ani okien. Wygenerowany master z 24.11.2026 pokazywał obcą grań i prosty brzeg, więc zastąpiono go prawdziwym widokiem z północnego brzegu, bez nowej generacji. Jezioro, las, głazy, Mnich i ściany pochodzą ze zdjęcia Erika Crossa (CC BY 3.0). Szczyty, które zasłaniała tam chmura, odtworzono ze zdjęcia Małgorzaty Gajeckiej (CC BY-SA 3.0), dopasowanego do pierwszego na wspólnych fragmentach skał; majowy śnieg zamieniono na piarg i murawę. **Cała scena jest na CC BY-SA 4.0 i wymaga podania obojga autorów.** Usunięto niebo, ludzi z odbiciami i płaty starego śniegu. Pory roku zmieniają barwy muraw, kosodrzewiny i krzewów na brzegu; żadnej rośliny nie dodano. Śnieg na ścianach leży tam, gdzie na majowym zdjęciu, i jest uzupełniony do pełnej zimy. Zapas nad najwyższym szczytem to 83 px. Tolerowane: gładsza i jaśniejsza skała ponad dawną chmurą, umowny prawy koniec Cubryny, lekko miękki wierzchołek Mnicha, ciche odbicia ścian w wodzie o każdej porze roku, jezioro bez lodu zimą i bez kręgów deszczu. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 44/44 z osobnego klonu, rewizja 95122f6. Assets-v1 438/610 DONE i 29 N_A, lokalne 48/48. Następny etap: `region-beskidy:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/tatry-base-v2-scene-v1-qa.json)


## 2026-12-25 — Beskidy, Babia Góra gotowe: wszystkie etapy zamknięte, trzydziesta siódma kompletna scena assets-v1

`region-beskidy` ma 10 etapów DONE, a TRUNKS i LIGHT mają N_A, bo na grzbiecie nie ma drzew, a w kadrze lamp ani okien. Naprawiono własny master z 9.12.2026, bez nowej generacji i **bez pikseli cudzych zdjęć**. Góra była zalesiona po sam szczyt, więc podniesiono ją do 1,34× i dodano piętra: las, kosodrzewina, murawy i mały kamienisty wierzchołek, tak jak na zdjęciach Babiej Góry (Kamillaess, Anna Pikuła; tylko jako wzór wyglądu). Tło klucza zamieniono na prawdziwą alfę, a trawiasty grzbiet wycięto razem ze źdźbłami. Pory roku zmieniają barwy lasu, polan, kosodrzewiny i traw; żadnej rośliny nie dodano. Zimą śnieg leży na kopule i lesie, a na wywianym grzbiecie wystają kępy traw i kamienie. Zapas nad szczytem to 344 px. Tolerowane: umowny kadr (układ dolin i bocznego wzgórza z mastera), zbyt symetryczna kopuła, źdźbła krawędzi obecne także w dalekiej warstwie, uproszczony śnieg na lesie, umowne gatunki drzew. Zdjęcie kanoniczne zwróciło 429. Wody nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 37/37 z osobnego klonu, rewizja 3ee3c8a. Assets-v1 447/610 DONE i 31 N_A, lokalne 48/48. Następny etap: `region-bieszczady:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/beskidy-base-v2-scene-v1-qa.json)


## 2026-12-25 — Bieszczady, Połonina Caryńska gotowe: wszystkie etapy zamknięte, trzydziesta ósma kompletna scena assets-v1

`region-bieszczady` ma 10 etapów DONE (z REF), a TRUNKS i LIGHT mają N_A, bo na grzbietach nie ma drzew, a w kadrze lamp ani okien. Wygenerowany master z 24.11.2026 pokazywał prosty stok zamiast wypukłego grzbietu, więc zastąpiono go prawdziwym widokiem ze zdjęcia Pudelka, bez nowej generacji. **Cała scena jest na CC BY-SA 4.0 i wymaga podania autora.** Usunięto niebo i dwoje turystów, a wieczorne światło i zamglenie sprowadzono do neutralnego dnia. Łan szerokolistnych bylin leży w warstwach wiosny, lata i jesieni; pod nim jest ciągła sucha darń z własnej sceny Beskidów. Las na zamglonym stoku ma fakturę z własnego mastera. Zimą śnieg leży na szczytach, lesie i grzbietach, a bliżej wystają trawy. Zapas nad najwyższym szczytem to 166 px. Tolerowane: przybliżona linia najdalszych pasm, ciemniejszy bok środkowego grzbietu, pojedyncze zielone liście na krawędzi łanu w BASE, wiosenne byliny o letnim kształcie, dość równomierne przetarcia śniegu, uproszczony śnieg na lesie, podobna darń zimą jak w Beskidach. Wody nie ma, więc `water_mask.png` jest wyłączona z uzasadnieniem. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 36/36 z osobnego klonu, rewizja 8a0ac2a. Assets-v1 456/610 DONE i 33 N_A, lokalne 48/48. Następny etap: `region-karkonosze:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/bieszczady-base-v2-scene-v1-qa.json)


## 2026-12-25 — Karkonosze, Śnieżne Kotły gotowe: wszystkie etapy DONE, trzydziesta dziewiąta kompletna scena assets-v1

`region-karkonosze` ma zamknięte wszystkie 12 etapów. Naprawiono własny master z 9.12.2026, bez nowej generacji i **bez pikseli cudzych zdjęć**. Różowe tło zamieniono na prawdziwą alfę i usunięto drobny wzór ze skał. Stację na krawędzi kotła narysowano od nowa według zdjęcia referencyjnego (Semper_lupus), z wieżą po lewej za długim dachem. Młode drzewo, krzew, paproć i siewki leżą w warstwach pór roku, a grunt za nimi uzupełniono z tego samego mastera. Kosodrzewina i świerki są zimozielone i zostają w BASE. Nocą świeci 11 z 16 okien stacji. Śnieg leży na półkach skał, piargach, dnie kotła, kosodrzewinie i głazach. Zapas nad najwyższą skałą to 118 px. Tolerowane: widać jeden kocioł, bez drugiego i grzędy dzielącej; szerszy kadr niż na zdjęciu; schematyczna stacja; powtórzone fragmenty gruntu za drzewem; gładko wycięta krawędź kosodrzewiny; dość równomierny drobny śnieg na skałach; umowne gatunki roślin. Oryginał zdjęcia dwa razy zwrócił 429, więc wygląd sprawdzono na jego kopii 1280 × 720. Wody i opraw lamp w kadrze nie widać, więc `water_mask.png` i `lamps_mask.png` są wyłączone z uzasadnieniem, podobnie `trunks_back.png` i `crowns_winter_front.png`. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 54/54 z osobnego klonu, rewizja 8863c4d. Assets-v1 467/610 DONE i 33 N_A, lokalne 48/48. Następny etap: `region-baltyk:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/karkonosze-base-v2-scene-v1-qa.json)


## 2026-12-25 — Bałtyk, plaża i wydmy gotowe: wszystkie etapy zamknięte, czterdziesta kompletna scena assets-v1

`region-baltyk` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w kadrze nie ma lamp ani okien. Naprawiono własny master z 24.11.2026, bez nowej generacji i **bez pikseli cudzych zdjęć**. Magentowe tło zamieniono na prawdziwą alfę, a granicę morza wyznaczono od nowa, bez schodków. Trawę wydmową zdjęto z piasku i przeniesiono do warstw pór roku; pod nią leży ciągły piasek ze zmarszczkami. Pnie sosen, korony i podszyt mają osobne warstwy. Zimą śnieg leży na wydmach i sosnach, pas przy falach zostaje odsłonięty, a morze nie zamarza. Zapas nad najwyższą sosną to 356 px. Tolerowane: widok z wydmy, niższy niż na zdjęciu lotniczym, więc bez jeziora Łebsko; nieruchoma piana i fale; drobne ciemne smugi po trawie na odległych wydmach; umowna granica bliskiej wydmy; kępy traw skrócone zimą; uproszczony śnieg na lesie; deszcz bez kręgów na wodzie. Zdjęcie kanoniczne obejrzano; zdjęcie MiVica z Commons dwa razy zwróciło 429, więc niższe ujęcie potwierdza tylko opis z 3.12.2026. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 39/39 z osobnego klonu, rewizja b57795a. Assets-v1 477/610 DONE i 34 N_A, lokalne 48/48. Następny etap: `region-mazury:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/baltyk-base-v2-scene-v1-qa.json)


## 2026-12-25 — Mazury, jezioro Śniardwy gotowe: wszystkie etapy zamknięte, czterdziesta pierwsza kompletna scena assets-v1

`region-mazury` ma 10 etapów DONE (z REF), a TRUNKS i LIGHT mają N_A, bo pojedynczych pni z tej odległości nie widać, a w kadrze nie ma lamp ani okien. Naprawiono własny master, bez nowej generacji i **bez pikseli cudzych zdjęć**. Bliski prosty las z pasem plaży zastąpił niski daleki brzeg z dwoma zalesionymi cyplami. Trzciny zdjęto do warstw pór roku, a pod nimi leży ciągła woda i piasek. Prostą plażę przez cały kadr zastąpiły dwa niskie brzegi, między którymi jezioro sięga dolnej krawędzi; na płyciznach stoją trzcinowiska. Zimą śnieg leży na brzegach i lasach, a jezioro nie zamarza. **Zdjęć referencyjnych nie obejrzano w tym przebiegu**: oryginał dwa razy zwrócił 429, więc układ oparto na opisach czterech zdjęć Mat86 (CC BY 3.0) z 5.12.2026. Tolerowane: umowne położenie cypli i trzcinowisk; dwa piaszczyste skrawki tam, gdzie na zdjęciach brzeg jest podmokły; nieruchome fale; powtórzone młode trzciny oraz fragmenty wody i piasku; wiosenne trzciny o letnim kształcie; pełny kształt drzew liściastych zimą; uproszczony śnieg na lesie; deszcz bez kręgów na wodzie. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 38/38 z osobnego klonu, rewizja 46a176d. Assets-v1 486/610 DONE i 36 N_A, lokalne 48/48. Następny etap: `region-kaszuby:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/mazury-base-v2-scene-v1-qa.json)


## 2026-12-25 — Kaszuby, Jezioro Ostrzyckie gotowe: wszystkie etapy zamknięte, czterdziesta druga kompletna scena assets-v1

`region-kaszuby` ma 10 etapów DONE (z REF), a TRUNKS i LIGHT mają N_A, bo pojedynczych pni z tej odległości nie da się wydzielić, a w kadrze nie ma lamp ani okien. Przebudowano własny master z 24.11.2026, bez nowej generacji i **bez pikseli cudzych zdjęć**. Niski widok znad wody zastąpił wysoki widok z Jastrzębiej Góry, ułożony według obejrzanego zdjęcia: kręte jezioro między dwoma zalesionymi cyplami, niski półwysep, prawie płaska wysoczyzna z polami i krzywe zbocze. Łubiny leżą tylko w warstwach pór roku: młode liście wiosną, kwiaty latem, suche strąki jesienią, pojedyncze łodygi zimą. **Łubiny są modelowane skryptem**, a nie malowane. Zimą śnieg leży na zboczu, polach i lasach, a jezioro nie zamarza. Zapas nad horyzontem to 327 px. Tolerowane: proporcje odczytane na oko z małego zdjęcia (640 × 427); szerszy kadr; brak młodego drzewa z prawej strony zdjęcia; powtórzone drzewa i wzory kwiatów; gładkie pola; nieruchome fale; pełny kształt drzew liściastych zimą; uproszczony śnieg na lesie; deszcz bez kręgów na wodzie. Drugie zdjęcie z tego punktu (Gdaniec, CC BY-SA 3.0) dwa razy zwróciło 429. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 38/38 z osobnego klonu, rewizja 9340c6f. Assets-v1 495/610 DONE i 38 N_A, lokalne 48/48. Następny etap: `region-jura:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/kaszuby-base-v2-scene-v1-qa.json)


## 2026-12-25 — Jura, ruiny Ogrodzieńca gotowe: wszystkie etapy zamknięte, czterdziesta trzecia kompletna scena assets-v1

`region-jura` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w kadrze nie widać lamp, a otwory ruin nie mają szyb. Wygenerowany master z 24.11.2026 pokazywał inny zamek w zbliżeniu, więc zastąpiono go prawdziwą panoramą od wschodu ze zdjęcia Łukasza Śmigasiewicza, bez nowej generacji. **Cała scena jest na CC BY-SA 4.0 i wymaga podania autorów** (zdjęcie: CC BY-SA 3.0 PL; gałęzie drzewa: PanRedaktor, CC BY-SA 4.0). Usunięto niebo, także z prześwitów okien, oraz flagę, ławki, kosze, drogowskaz i barierę; cienie chmur wyrównano. Mur oddzielono od wapienia wzdłuż rzeczywistej granicy. Drzewo na łące leży w warstwach pór roku. Zimą śnieg leży na łące, koronach murów, półkach skał i rampie. Zapas nad wieżą to 146 px. Tolerowane: powielona lub odbita murawa pod usuniętymi przedmiotami; mała ciemna plama przy czubku drzewa, widoczna we mgle; konary z innego drzewa; pełny kształt koron lasu zimą; uproszczony śnieg na lesie i skałach; stały światłocień słonecznego dnia; fragment współczesnej wsi po prawej. Oryginał zdjęcia dwa razy zwrócił 429, więc użyto kopii 1920 px. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 42/42 z osobnego klonu, rewizja 0c39034. Assets-v1 505/610 DONE i 39 N_A, lokalne 48/48. Następny etap: `region-bialowieza:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/jura-base-v2-scene-v1-qa.json)


## 2026-12-25 — Puszcza Białowieska gotowa: wszystkie etapy zamknięte, czterdziesta czwarta kompletna scena assets-v1

`region-bialowieza` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w puszczy nie ma lamp ani okien. Rozdzielono własny master z 9.12.2026, bez nowej generacji i **bez pikseli cudzych zdjęć**. Runo zdjęto ze ściółki, a liście z pni i kłód; pod nimi leży ciągła ściółka i kora z tego samego obrazu. Zieloną ścianę liści za polaną zastąpił w BASE bezlistny las otwarty na niebo, a liście wróciły w warstwach pór roku. Pnie i korzenie mają osobne warstwy, mech zostaje na drewnie przez cały rok. Nad polaną jest prześwit, w którym widać Słońce i Księżyc. Zimą śnieg leży na ściółce i kłodach. Tolerowane: umowny układ dalekich pni i gałęzi; kora sąsiada na jedenastu dalekich pniach; wiosenne liście o letnim kształcie; trochę gołych gałęzi w letnim prześwicie; suche zimowe liście bez widocznych gałązek; dość równomierne przetarcia śniegu; drzewa sięgające górnej krawędzi kadru. Wody i lamp nie ma, więc `water_mask.png` i warstwy LIGHT są wyłączone z uzasadnieniem, podobnie `architecture.png` i `crowns_winter_front.png`. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja 5119ff4. Assets-v1 515/610 DONE i 40 N_A, lokalne 48/48. Następny etap: `region-roztocze:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/bialowieza-base-v2-scene-v1-qa.json)


## 2026-12-25 — Roztocze, Stawy Echo gotowe: wszystkie etapy zamknięte, czterdziesta piąta kompletna scena assets-v1

`region-roztocze` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w kadrze nie ma lamp ani okien. Scenę złożono z własnych masterów projektu, bez nowej generacji i **bez pikseli cudzych zdjęć**. Pomost z mastera z 24.11.2026 dostał prawdziwe prześwity i schodzi teraz w dół do plaży, jak na obejrzanym zdjęciu. Bliską ścianę lasu zastąpiły skośny brzeg stawu, szeroka łąka trzcinowa z krzewami i niski las na horyzoncie. Po lewej stoi drzewo z osobnym pniem i liśćmi w warstwach pór roku. Zimą śnieg leży na plaży, pokładzie i balustradach, a staw nie zamarza. Zapas nad lasem to 176 px. Tolerowane: proporcje odczytane na oko z małego zdjęcia (600 × 600); prosty pomost bez drugiej barierki; powtórzone rzędy trzcin i fragmenty piasku; umowny gatunek drzewa i kora ze sceny białowieskiej; gałązki bez widocznych konarów; pełny kształt dalekich drzew zimą; uproszczony śnieg na lesie i trzcinach; nieruchome fale; deszcz bez kręgów na wodzie. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja c678965. Assets-v1 525/610 DONE i 41 N_A, lokalne 48/48. Następny etap: `region-pojezierze-pomorskie:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/roztocze-base-v2-scene-v1-qa.json)


## 2026-12-25 — Pojezierze Pomorskie, jezioro Drawsko gotowe: wszystkie etapy zamknięte, czterdziesta szósta kompletna scena assets-v1

`region-pojezierze-pomorskie` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w kadrze nie ma lamp ani okien. Rozdzielono własny master z 10.12.2026, bez nowej generacji. Namalowane niebo zamieniono na prawdziwą alfę. Pas drzew poniżej punktu widokowego ma osobne warstwy, a pod nim leżą ciągła woda, szuwar i stok; ich brak blokował scenę od 10.12.2026. **Bezlistne drzewa pochodzą ze zdjęć CC BY-SA 4.0 (Horst Bechtel, PanRedaktor) i wymagają podania autorów**; reszta krajobrazu to materiał projektu. Zimą śnieg leży na wzgórzach, cyplach i wzniesieniu, a jezioro nie zamarza. Zapas nad najwyższym lądem to 240 px. Tolerowane: umowny kształt cypli i gatunki drzew; dopowiedziana woda i stok pod drzewami; dwie brzozy z przemalowanych lip; lekko przystrzyżone czubki gałęzi; pełny kształt dalekich lasów zimą i wiosną; uproszczony śnieg na lasach; nieruchome fale; deszcz bez kręgów na wodzie. Zdjęcia kanonicznego nie udało się ponownie pobrać, więc układ sprawdzono z opisem z 23.11.2026. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja eca30dc. Assets-v1 535/610 DONE i 42 N_A, lokalne 48/48. Następny etap: `region-zulawy:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/pomorskie-base-v2-scene-v1-qa.json)


## 2026-12-25 — Żuławy, wiatrak w Palczewie gotowe: wszystkie etapy zamknięte, czterdziesta siódma kompletna scena assets-v1

`region-zulawy` ma 12 etapów DONE (z REF). Rozdzielono własny master z 10.12.2026, bez nowej generacji. Namalowane niebo zamieniono na prawdziwą alfę, a ozdobny gzyms przejazdu na prosty łuk ceglany, jak na obejrzanym zdjęciu z 2022 roku. Drzewa i krzewy leżą w osobnych warstwach; pod nimi biegną pola, murawa i ściany. **Bezlistne drzewa pochodzą ze zdjęć CC BY-SA 4.0 (Horst Bechtel, PanRedaktor) i wymagają podania autorów**; reszta to materiał projektu. Nocą świecą trzy okna ceglanego domu, wiatrak zostaje ciemny. Zimą śnieg leży na polach, dachach, nasypie i hełmie. Zapas nad resztką śmigi to 157 px. Tolerowane: niższy punkt widzenia niż na zdjęciu z drona; dwa prostsze budynki; dopowiedziany szczyt domu z oknem; powtórzone fragmenty pól; umowne gatunki drzew i umowne światło w oknach; pełny kształt dalekich zadrzewień zimą; cienki ślad obrysu ścian ukryty pod architekturą. Wody i lamp nie ma, więc `water_mask.png` i `lamps_mask.png` są wyłączone z uzasadnieniem, podobnie `crowns_winter_front.png`. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 48/48 z osobnego klonu, rewizja 447c076. Assets-v1 546/610 DONE i 42 N_A, lokalne 48/48. Następny etap: `region-dolina-wisly:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/zulawy-base-v2-scene-v1-qa.json)


## 2026-12-25 — Dolina Wisły, łachy i ramiona środkowej Wisły gotowe: wszystkie etapy zamknięte, czterdziesta ósma kompletna scena assets-v1

`region-dolina-wisly` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w kadrze nie ma lamp ani okien. Rozdzielono własny master z 10.12.2026, bez nowej generacji. Namalowane niebo zamieniono na prawdziwą alfę. Drzewa wyspy i obu brzegów mają osobne warstwy, a pod nimi leży ciągła łąka, piasek, pola i woda; z rzeki usunięto zielone odbicia drzew. **Bezlistne drzewa pochodzą ze zdjęć CC BY-SA 4.0 (Horst Bechtel, PanRedaktor) i wymagają podania autorów**; reszta to materiał projektu. Zimą śnieg leży na polach, wyspie i suchym piasku, mokre krawędzie łach są odkryte, a rzeka nie zamarza. Zapas nad horyzontem to 176 px. Zdjęcie kanoniczne obejrzano ponownie. Tolerowane: własny układ zamiast punktu widzenia ze zdjęcia; wyspa porośnięta łęgiem, choć na zdjęciu jest prawie bezdrzewna; dopowiedziany teren pod drzewami; umowne gatunki i miejsca większości pni; wierzby zimą o pokroju lipy lub jesionu; przystrzyżone lub rozmyte czubki gałęzi; pełny kształt dalekich lasów zimą; nieruchome fale; deszcz bez kręgów na wodzie. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja db46ac3. Assets-v1 556/610 DONE i 43 N_A, lokalne 48/48. Następny etap: `region-mazowsze:BASE`. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/wisla-base-v2-scene-v1-qa.json)


## 2026-12-25 — Mazowsze, głowiaste wierzby gotowe: wszystkie etapy zamknięte, czterdziesta dziewiąta i ostatnia scena assets-v1

`region-mazowsze` ma 11 etapów DONE (z REF), a LIGHT ma N_A, bo w kadrze nie ma lamp ani okien. Rozdzielono własny master z 10.12.2026, bez nowej generacji i **bez pikseli cudzych zdjęć**. Namalowane niebo zamieniono na prawdziwą alfę. Pnie z głowami, witki i liście leżą w osobnych warstwach, a pod nimi biegną ciągłe pole, pobocze i horyzont. **Większość witek narysował kod** wzdłuż kierunku drewna z mastera, bo na obrazie zasłaniały je liście. Zimą śnieg leży na polach, głowach i korzeniach wierzb, a koleiny są przetarte. Zdjęcie kanoniczne z Dręszewa obejrzano ponownie. Tolerowane: własny układ z mniejszą liczbą wierzb; zimą witki gładsze i bardziej regularne niż prawdziwe; ślady liści na kilku grubych witkach; letnie liście powielone z przesunięciem, lekko rozmyte na obrysie; miejscami schodkowa krawędź drugiego pnia; dopowiedziany teren za pniami; pełny kształt dalekich drzew zimą; drobny wzór śniegu na ziołach; koleiny bez kałuż; wierzby sięgające górnej krawędzi kadru. Budynków i wody nie ma, więc `architecture.png` i `water_mask.png` są wyłączone z uzasadnieniem, podobnie `crowns_winter_front.png`. Animacji, aplikacji i ekranu samochodu nie sprawdzano. Pełny odczyt SHA-256 43/43 z osobnego klonu, rewizja e91fe68. Assets-v1 566/610 DONE i 44 N_A, lokalne 48/48. Następny krok: kontrola zamknięcia biblioteki. [Raport](https://github.com/husk007/AA-launcher-/blob/main/docs/wallpapers/audit/2026-12-25/mazowsze-base-v2-scene-v1-qa.json)


## 2026-12-25 — Biblioteka tapet zamknięta: 53 z 53 scen i materiały wspólne

`overall_status` = COMPLETE. Assets-v1: 566 DONE i 44 uzasadnione N_A z 610; sceny lokalne 48/48. Z osobnego klonu sprawdzono rozmiar i SHA-256 2289 plików oraz 54 paczki ZIP: 0 niezgodności (rewizja 17a1713). Powstały [katalog](https://github.com/husk007/AA-launcher-/blob/main/assets/wallpapers/catalog.json) i [raport końcowy](https://github.com/husk007/AA-launcher-/blob/main/assets/wallpapers/FINAL-REPORT.md). To odbiór grafik: animacji, aplikacji i ekranu samochodu nie sprawdzano. Automatyzacji z AUTOMATION.json nie zmieniano; po odczytaniu COMPLETE powinna wyłączyć się sama, zgodnie z TASK-PROMPT.md.
