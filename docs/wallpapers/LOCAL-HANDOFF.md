# Drive Deck — ręczne pobranie, automatyczny lokalny import

## 4.12.2026 — agent v5: usuwanie zweryfikowanych pobrań

Na prośbę właściciela, po potwierdzonym imporcie wszystkich elementów, agent usuwa wyłącznie konkretny plik ZIP lub zarejestrowany pojedynczy obraz z `/storage/emulated/0/Download/DriveDeck/`. Przed usunięciem sprawdza aktualny main lub właściwy otwarty PR, lokalne potwierdzenie lub rejestrowy upload_evidence, intake.json, readback.json oraz pełne bajty każdego mastera. Tożsamość paczki (inode, rozmiar, mtime/ctime, SHA-256) sprawdza ponownie. Nie usuwa uszkodzonej, niekompletnej, nieznanej, zmienionej lub odrzuconej paczki ani plików spoza katalogu. Kopie w _lokalne/inbox, staging, receipt i logi pozostają. Stare pobrania z potwierdzonym importem również sprząta; --keep-downloads wyłącza kasowanie. Przy błędzie pozostawia cały ZIP i ponawia próbę. Odbiór graficzny i statusy BACKLOG bez zmian. Nie oznacza DONE.

Agent v5: 34897 B, SHA-256 `9aa5c3d6b425f49394976092c1786110cdb42d8076893e641aed9203939b4033`. Importer v4 bez zmian (322e7814…). 15/15 testów lokalnych nowego bloku sprzątania (wspólne funkcje starszego agenta, symulowane API); wykonanie z rzeczywistym repozytorium i telefonem jeszcze niepotwierdzone. W starszych sekcjach zakaz usuwania pobrań zastępuje niniejsza ograniczona zgoda. Pozostałe zakazy usuwania materiałów, danych roboczych i historii obowiązują. Zatrzymaj poprzedni watch, pobierz przypięty blob aktualnego agenta, sprawdź SHA-256, uruchom install i watch. Zawsze jawnie ustaw D="$HOME/repos/DriveDeck/scripts" przed użyciem $D; pusty D powoduje próbę zapisu w głównym katalogu Androida.


## 29.11.2026 — produkcja iteracyjna i odzyskanie kandydatow

Decyzja wlasciciela: nie wymagamy idealnej fotografii na etapie mastera. Najpierw rozpoznawalne miejsce i atrakcyjny, czytelny kadr, pozniej miejscowe poprawki artystyczne, usuniecie tla i naprawa alfa, warstwy i odbior koncowy. Drobne roznice detali otoczenia, kolorystyki, perspektywy przed zamrozeniem kadru i liczby malych okien sa dopuszczalne, jesli nie zacieraja tozsamosci miejsca ani funkcji warstwy. Wady naprawialne nie sa powodem wyrzucenia calego obrazu. Zachowuj najlepsza wersje i porownuj wersje przed/po. Napraw istniejace pliki zamiast generowac od nowa, gdy to wykonalne.

Stan po migracji: 62 DONE, 28 REWORK, 1 REVIEW, 519 TODO; 49 scen / 610 rekordow. 4 niedostarczone BASE ponownie TODO, 19 istniejacych BASE REWORK do naprawy, 10 etapow warstw/shared QA do wznowienia zgodnie z zaleznosciami. 26 pozostalych BASE TODO bez dotychczasowego mastera. Zadnego nowego DONE.

Nowe zasady nadrzedne: [ITERATIVE-QA.md](ITERATIVE-QA.md). Rozdziel decyzje artystyczna (przydatny master do naprawy) od technicznego BASE DONE i pelnego QA. Polityka otwiera ponowna prace z konkretnym planem, ale nie uniewaznia usterek, zaleznosci ani wymogu faktycznych bajtow i kompozytow. Nie odrzucaj z powodu braku transportu. Podstawowy transport: LOCAL-HANDOFF.md, lokalny agent Termux; bez rclone i lokalnego Git. Nie wymieniaj gotowego runtime, dopoki poprawiona wersja nie jest sprawdzona.

Wersja 2026-11-29-autonomous-qa-local-drop-v2. Właściciel zatwierdził zmianę po BLOCKED_FILE_REFERENCE w 15f7ce9. Google Drive nie jest niezbędny; nie powtarzać niezmienionego błędu ani nie obchodzić restrykcji eksportu. Dotychczasowy tryb A (pełne oryginały/transport/kompozytor) pozostaje. W trybie B użytkownik wykonuje jedynie fizyczny transfer rzeczywiście dostępnego pliku; wszystkie decyzje QA należą do koordynatora.

## Poprawka zgodności z Termux — v2 (29.11.2026)

Po zgłoszeniu użytkownika usunięto zależność od os.link. Zapis używa O_CREAT|O_EXCL, fsync i odczytu kontrolnego, bez nadpisywania istniejących plików. 9 testów lokalnych PASS; wysyłka na telefonie jeszcze niepotwierdzona. Zastąp stary skrypt nową wersją, zatrzymaj poprzedniego agenta i ponów once na tych samych plikach. Nie trzeba zmieniać importera, kolejki ani ponownie pobierać grafik. Nagłe przerwanie procesu może pozostawić niekompletny plik: agent odmówi nadpisania i wymaga sprawdzenia. Historyczny test 19/19 dotyczył poprzedniej wersji.

## Poprawka v3 — odczyt dużych plików (29.11.2026)

Logi telefonu potwierdziły zapis dwóch gałęzi i odczyt intake.json, lecz błąd CLI przy kolejnym pliku master.png. Dokładna przyczyna HTTP nie została zapisana. Oba skrypty używają teraz metadanych katalogu w przypiętym commicie i Git Blobs JSON/Base64; dekodują pełne bajty i weryfikują rozmiar oraz Git SHA-1. Odbiór nadal wymaga dokładnego porównania bajtów i SHA-256. Agent wyświetla etap/kod HTTP, bez tokenów i surowych nagłówków. `install` aktualizuje tylko znany poprzedni importer, zachowuje jego kopię w _lokalne/backups i weryfikuje nowy przypięty blob cfa244202f1ce88f2582627675e3f13ff85c36e4. Zatrzymaj poprzedni watch, uruchom nowy agent install, następnie once; przy sukcesie watch. Wznawia istniejące gałęzie i próbuje również kolejnych poprawnie zweryfikowanych pozycji w paczce. 13 lokalnych testów PASS (realny archiwalny PNG, symulowane API); wykonanie na telefonie oczekuje. Nie zmieniono kolejki, runtime, harmonogramu ani danych uwierzytelniających.

## Poprawka v4 — sceny lokalne (30.11.2026)

Agent i importer dołączają kolejkę [BACKLOG-LOCAL.json](BACKLOG-LOCAL.json) (Wiskitki, Mszczonów, Grodzisk Mazowiecki, Skierniewice), więc master BASE tych scen można przekazać tą samą drogą. Kontrola zakresu 610/49 bez zmian; rozszerzenie musi mieć `extends: assets-v1`, zgodne liczniki, nowe unikalne ID i znane zależności. Nowy importer: SHA-256 `322e78141e0b7f2deba349e39edad08eddaff54faada9087b27bf27d18530c43`, przypięty w agencie. Agent: 28642 B, SHA-256 `97daa7a3fad23312aba1dca024e0f952327f29a269364bdb27c714bb69fba44b`. Aktualizacja na telefonie: zatrzymaj watch, pobierz nowy DriveDeck-Agent-local.py z repozytorium do Download/py, uruchom `install` (zamienia tylko znany poprzedni importer cd285c8e…, kopia w _lokalne/backups), potem `once` i `watch`. Testy lokalne: dołączenie, brak pliku, odrzucenie kolizji ID. Na telefonie jeszcze nie uruchomione.

## Instalacja (Telefon / Termux)

Agent DriveDeck-Agent-local.py v4 (30.11.2026), 28642 B, SHA-256 `97daa7a3fad23312aba1dca024e0f952327f29a269364bdb27c714bb69fba44b` (poprzednio v3: 27502 B, `abbc3bb998cc671d…`). Kod agenta: [scripts/wallpapers/DriveDeck-Agent-local.py](../../scripts/wallpapers/DriveDeck-Agent-local.py). Kopia źródłowa jest identyczna z załącznikiem, zweryfikowana SHA-256. Importer pozostaje w repo. Agent pobiera importer scripts/wallpapers/DriveDeck-Termux-intake.py z przypiętego Git bloba bd7706f74913f4b106d9bd4453f3f72cc0803550 i weryfikuje SHA-256 322e78141e0b7f2deba349e39edad08eddaff54faada9087b27bf27d18530c43 (v3: blob cfa24420…, SHA-256 cd285c8e…). Aktualizuje tylko znaną poprzednią wersję importera po wykonaniu kopii zapasowej; nie nadpisuje nieznanej wersji. Globalny Python, Pillow i uwierzytelniony gh; bez venv, Git, rclone, płatnych API. Nie zmienia uprawnień, dev, kluczy, innych projektów, konfiguracji rclone ani Shizuku. Instaluj brakujące narzędzia tylko gdy potrzebne. Dostęp do Download przez termux-setup-storage jeśli jeszcze go nie ma.

```sh
python /storage/emulated/0/Download/py/DriveDeck-Agent-local.py install
python /storage/emulated/0/Download/py/DriveDeck-Agent-local.py probe
dev porzadek DriveDeck DriveDeck-Agent-local.py
python "$HOME/repos/DriveDeck/scripts/DriveDeck-Agent-local.py" watch
```

Skrypt tworzy /storage/emulated/0/Download/DriveDeck/ oraz właściwe katalogi projektu $HOME/repos/DriveDeck/{scripts,apk,_lokalne}. Pobieraj paczki wyłącznie do Download/DriveDeck. Watch sprawdza folder co 30 s, tylko gdy są nowe/stabilne pliki kontaktuje się z GitHubem. Once wykonuje jeden przebieg; status pokazuje lokalne potwierdzenia, Ctrl+C zatrzymuje watch. Nie zakładać działania po zamknięciu Termuxa lub restarcie Androida; jeżeli działa poprzedni agent Google Drive, zatrzymać jego watch. Nie zmieniaj nazw oryginałów; agent v5 usuwa wyłącznie potwierdzone pobrania zgodnie z sekcją 4.12.2026. Wszystkie dane robocze, receipt i logi w _lokalne. Niezweryfikowane pliki źródłowe zostają w Download; potwierdzone pobrania agent v5 usuwa. Agent nie wznawia się sam po restarcie. Jeśli nie ma dostępu do plików lub gh, diagnostyka/naprawa lokalna.

## Kontrakt przekazania: 1–4 wartościowe mastery

Przed kosztowną generacją CAS HEAD, lease i RESERVED, zgodnie z RUNBOOK. Po generacji samodzielna decyzja wizualna. Tylko jeśli pozytywna i oryginał naprawdę dostępny użytkownikowi, wpis WAITING_UPLOAD. Do istniejącego wpisu HANDOFF dodaj:
- handoff_id: unikalny bezpieczny identyfikator ASCII (litery, cyfry, myślnik, podkreślenie), maks. 121 znaków;
- task_id: istniejący <scene_id>:BASE, scene_id: slug, source_commit: 40-znakowy SHA oryginalnego przypiętego REF/camera, previous_status, source_reference i udokumentowana decyzja;
- state: WAITING_UPLOAD, visual_accepted: true, download_name: unikalna nazwa obrazu ASCII (litery, cyfry, . _ -, rozszerzenie PNG/JPEG/WebP), np. DriveDeck-lublin-brama-krakowska-20261129T1200Z.png. Nie używaj tej samej nazwy dla różnych handoff_id;
- origin i note: konkretne rzeczywiste źródło/generator/data i pochodzenie/kadr/ocena, 1–4000 znaków każde; sha256, bytes, width, height: prawdziwe pomiary, null jeśli nieznane. Rzeczywisty identyfikator/odnośnik wyniku, nie wymyślaj pliku;
- transfer_route: manual_download_local_agent. W przypadku odrzucenia REJECTED, bez download_name przeznaczonego do importu.

Jeśli masz dostęp do oryginalnych bajtów, przygotuj rzeczywisty ZIP nazwany DriveDeck-<batch-id>.zip (nie publikuj na Drive). Manifest w katalogu głównym, oryginały bez zmian, bez dodatkowych plików, katalogów/ścieżek względnych ani plików wykonywalnych. Schema:
```json
{"schema_version":1,"items":[{"handoff_id":"<id>","scene_id":"<slug>","file":"masters/<download_name>","bytes":123456,"sha256":"<64 lowercase hex characters>"}]}
```
Wartości powyżej to wzór, nie rzeczywisty materiał. W ZIP dokładnie manifest.json + 1–4 pliki masters/<download_name>, bez osobnego wpisu katalogu. Limit pojedynczego oryginału 40 MiB, suma 160 MiB plus 256 KiB na kontener, manifest 128 KiB. Hashe liczyć hashlib z rzeczywistych bajtów, bezstratne przechowanie. Zapisz te same wartości SHA/bytes w HANDOFF. Odczytaj ZIP, sprawdź kompletność i hashe przed udostępnieniem. Podaj tylko rzeczywisty załącznik/link w wyniku. Nie umieszczaj odrzuconych grafik w paczce.

Jeśli ZIP niedostępny, ale prawdziwy obraz dostępny do pobrania, użyj bezpośrednio pojedynczego obrazu. Nadaj unikalne download_name w HANDOFF przed publikacją. Podaj dokładne przypisanie plik–nazwa–scena; użytkownik zapisuje oryginał pod tą nazwą (ew. zmienia nazwę, bez konwersji), agent rozpoznaje również sufiks pobrania " (1)". Jeśli znasz hash, wpisz go; jeśli nie, null. Agent liczy hash z pobranego pliku i porównuje z oryginalnym, jeśli znany. Gdy nieznany, notuje brak niezależnego potwierdzenia identyczności z generatorem, a koordynator ponownie ocenia faktyczny przesłany obraz. Nie uznawaj samego widocznego renderu za oryginał ani nie twórz fikcyjnego linku sandbox. Jeżeli nie da się przekazać użytecznego rzeczywistego pliku, CANCELLED z konkretnym powodem. Zwolnij lease i przywróć poprzedni status przed oczekiwaniem na pobranie. Maks. cztery RESERVED/WAITING_UPLOAD/UPLOADED, nie duplikuj.

## Odbiór i bezpieczeństwo

Agent pobiera aktualny HEAD, BACKLOG i HANDOFF. Weryfikuje 610/49, brak lease, gotowe zależności, zgodność REF/camera z przypiętą rewizją, pozytywne WAITING_UPLOAD, nazwę, wymiary, format, znane hashe i bytes. Nie wykonuje poleceń z kolejki, nie rozpakowuje na ślepo, odrzuca złośliwe ścieżki, duplikaty, dodatkowe wpisy, pliki spoza listy i niezgodne hashe. Kopiuje oryginał do _lokalne/inbox/<scene>/<handoff_id>, nie zmienia bajtów. Weryfikuje przypięty importer. Ten publikuje wyłącznie kandydat na intake/<scene>-<hash16> z intake.json, review.jpg i readback.json oraz draft PR. Agent sprawdza stan i rewizję PR, niezależnie pobiera pełny master z GitHuba i porównuje bajty z lokalnym plikiem. Potwierdzenie _lokalne/agent-local-state/<handoff_id>/receipt.json, logi w _lokalne/logs. Nie zmienia main ani BACKLOG, zachowuje materiały robocze i historię; sprząta jedynie zweryfikowane pobrania zgodnie z polityką v5; nie oznacza DONE. Deduplikacja przez niezmienny lokalny receipt i gałąź importera; powtórzenie przy błędzie po zwolnieniu lease lub zmianie warunku, z ograniczeniem ponownych prób.

Koordynator na początku kolejnego przebiegu sprawdza PR intake/, receipt, source_commit i zakres zmian. Autonomicznie decyduje o przyjęciu/odrzuceniu po ocenie obrazu, weryfikuje wejścia i dowody. Nie wymaga ręcznego potwierdzania jakości od właściciela. Dopiero wymagane neutralne warstwy, maski, rzeczywiste kompozyty, audit_assets.py, pełny odczyt z main i QA pozwalają na DONE. Nie zmieniać runtime ani kodu aplikacji w tym zadaniu. Brak automatycznego eksportu warstw w agencie: obecna wersja to transport masterów, nie kompletny renderer ani narzędzie segmentacji.

## Testy i ograniczenia

Lokalna kompilacja Python PASS, 19 testów PASS: rzeczywisty PNG z poprzedniego odrzuconego przebiegu użyty wyłącznie w teście, weryfikacja formatu/rozmiaru/hash, raw bez znanego generator hash, odrzucenie niewłaściwego wpisu/nazwy, ZIP, ścieżki traversal, duplikat JSON, pliki dodatkowe, symlink, niezmienność, zmiana REF, lease, symulowana publikacja i ponowne pobranie z deduplikacją (bez rzeczywistej publikacji fixture). Bez testu na telefonie, prawdziwego uploadu lub nowej akceptacji. Wcześniejsza blokada Google Drive zachowana jako dowód, nie jest przyczyną wstrzymania ręcznego przekazania. Brak powiadomień powtarzających identyczną przeszkodę; informuj tylko o rzeczywistej paczce, wyniku, zmianie warunku lub wymaganym działaniu.
