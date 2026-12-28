# Drive Deck — autonomiczna produkcja i przekazanie masterów przez Termux

## 29.11.2026 — podstawowy transport: ręczne pobranie + lokalny agent

Decyzja właściciela: po BLOCKED_FILE_REFERENCE dla wygenerowanych grafik Google Drive nie jest wymogiem produkcji. Nie ponawiaj tego samego nieudanego uploadu i nie obchodź ograniczenia. Użytkownik pobiera wyłącznie pozytywnie ocenione, faktycznie dostępne oryginały (najlepiej jeden ZIP na 1–4 mastery) i zapisuje je w /storage/emulated/0/Download/DriveDeck/. Agent DriveDeck-Agent-local.py monitoruje tylko ten folder, weryfikuje pozytywny wpis WAITING_UPLOAD z HANDOFF.json, pełne bajty i pochodzenie, zachowuje oryginał w $HOME/repos/DriveDeck/_lokalne/inbox/, uruchamia przypięty importer gh REST, otwiera draft PR i weryfikuje ponowny pełny odczyt. Nie potrzebuje rclone ani lokalnego Git. Użytkownik nie wykonuje ręcznej oceny, podziału, wysyłki ani akceptacji QA. Google Drive może nadal służyć do raportów, ale nie wymagać jego konfiguracji.

Format paczki, obowiązkowe pola rejestru, tryb pojedynczego obrazu i warunki odbioru opisuje [LOCAL-HANDOFF.md](LOCAL-HANDOFF.md). Jeżeli narzędzie nie udostępnia oryginału do pobrania, nie twórz fikcyjnych linków/ZIP ani WAITING_UPLOAD. Jeśli oryginał dostępny, ale nie da się utworzyć ZIP, podaj faktyczny plik obrazu i dokładną unikalną nazwę z rejestru; użytkownik zapisuje go bez konwersji. Oceniaj sam, nie wysyłaj odrzuconych plików. Nie blokuj produkcji innych gotowych BASE. Maks. 4 aktywne przekazania. Gdy limit zajęty, najpierw obsłuż nowe PR/QA, bez duplikatów. Nie dodawaj nowego zadania do 610.

Stan wejściowy 15f7ce90aedba4946b133010bf74758e33cdf152: 62 DONE / 29 REWORK / 1 REVIEW / 518 TODO; BASE 0/49, QA 0/49, shared 13/22. Formalnie gotowe: 56; Bydgoszcz pozostaje REWORK po odrzuceniu 4 generacji. Brak nowego odbioru graficznego w aktualizacji. Agent lokalnie sprawdzony: 19 testów PASS, w tym rzeczywisty historyczny odrzucony PNG wyłącznie jako fixture i symulowana publikacja/readback. Pierwszy rzeczywisty upload z telefonu pozostaje do weryfikacji. Nie zmieniaj kluczy, dev, Shizuku, workflow, runtime ani zakresu aplikacji.

W przypadku sprzeczności z wcześniejszymi opisami Google Drive/rclone lub ręcznego uruchamiania importera obowiązuje powyższa ścieżka lokalna. Pozostałe historyczne zasady QA i publikacji zachowano.

Wersja 2026-11-29-autonomous-qa-termux-v1. Obowiązuje wraz z PRODUCTION-PLAN, RUNBOOK i OUTPUT-CONTRACTS. 49 scen / 610 rekordów bez zmian.

## Odbiór bez czekania na właściciela

Koordynator odpowiada za decyzję artystyczną i techniczną. Porównuje rzeczywistą grafikę z obejrzanym kadrem, charakterystycznymi obiektami, geometrią, inwentaryzacją, wspólnym stylem i neutralnym oświetleniem. W jednym przebiegu, jeśli dowody są dostępne, rozstrzyga: **przyjąć do następnego etapu**, **odrzucić**, **naprawić** albo wskazać konkretny brak wejścia. Nie czeka na zgodę użytkownika. Dobre mastery nie muszą czekać na inne sceny; po komplecie wymaganych wyjść i pełnym QA natychmiast DONE. Zły kandydat: REJECTED jako dyspozycja kandydata w handoff/CANDIDATES, zadanie REWORK; odrzucony materiał nie jest nowym runtime, zachowujemy historyczny dowód (nie usuwamy pliku automatycznie). Maks. 2 poprawki tej samej wady w przebiegu; po 3 niezmienionych powrotach failure_key + warunek wznowienia. Nie generuj nowej wersji zamiast oceny dostępnej poprzedniej. REVIEW tylko faktycznie nierozpatrzony materiał, nie kolejka do akceptacji właściciela. BLOCKED gdy brak niezbędnego wejścia, nie gdy znana wada. Jeśli ocena wizualna jest dobra, lecz nie ma pełnych bajtów/warstw, zapisz pozytywną decyzję wizualną i dokładny techniczny warunek ukończenia; nie nazywaj jej BASE DONE.

Już istniejące 18 scen aplikacji (21 foreground WebP, 4 sky, 2 moon) są eksperymentalnym zestawem dozwolonym 28.11. Ich obecność w APK nie zalicza 610 zadań. Przeglądaj istniejące kandydatury na podstawie faktycznych nowych dowodów, a nie powtarzanych raportów. Obecne odrzucenia zachowaj do czasu poprawionego wejścia. Nie wymuszaj akceptacji wadliwego obrazu dla licznika. Nowych kandydatów nie dopuszczaj automatycznie do runtime; istniejący kod packera/renderer, Shizuku i workflow poza zakresem harmonogramu.

## Dwie ścieżki wykonania

A. Pełne oryginalne bajty, kompozytor, autoryzowany transport: wykonuj pełny etap wg select_work.py i kontraktu.

B. Bezpośredni DNS/transport nie działa, ale generator pozwala dostarczyć użytkownikowi rzeczywisty oryginał: można wykonać neutralny master jako odrębny rezultat artystyczny. Najpierw obejrzyj referencję i stan wyposażenia/nasadzeń/wody/świateł. Neutralna baza w jednym poziomym kadrze, bez wmalowanego nieba, Księżyca, Słońca, opadów, świecących okien; zachowaj natywne wymiary, nie wymyślaj ich. Nie zastępuj grafiki procedurą lub miniaturą. Bieżący packer ma stałe 1672×941; inne wymiary wymagają później udokumentowanego wspólnego transformu, nie rozciągania mastera. Oceniaj faktycznie widoczną sztukę od razu; zły wynik odrzuć, wartościowy przekaż. Jeżeli narzędzie nie zwróci pliku dostępnego do realnego przekazania, nie deklaruj sukcesu i nie powtarzaj niezmienionej próby. Nie ma połączenia z telefonem bez działania użytkownika. Nie uruchamiaj płatnych API ani nie obchodź autoryzacji.

## Standard lokalny

$HOME/repos/DriveDeck/ (scripts/, apk/, _lokalne/inbox/<scene_id>/, _lokalne/staging/, _lokalne/logs/). Globalny Python/Pillow/gh; bez lokalnego Git, venv lub npm install. Bezwzględne ścieżki. Skrypt pobrany do /storage/emulated/0/Download/py/. Potem istniejące dev porzadek Drive Deck; nie zmieniać dev, kluczy, sekretów, Shizuku, workflow ani innych projektów. Nie przekazuj tokenów.

[Importer](../../scripts/wallpapers/DriveDeck-Termux-intake.py), 19219 bajtów, SHA-256 b9a76e0aef14310be3307f94a0a6263f2e91ac82e34c08549d419b750cc53258; odpowiada poprawionej wersji przekazanej właścicielowi. W bieżącej sesji sprawdzono jego lokalny SHA-256 i kompilację Python; nie testowano zdalnej wysyłki telefonu. Jeżeli plik jest już pobrany, użyj go. Jeśli nie, można pobrać z autoryzowanego gh, sprawdzić sha256sum i dopiero zapisać pod właściwą nazwą.

```sh
python /storage/emulated/0/Download/py/DriveDeck-Termux-intake.py probe
dev porzadek DriveDeck
```

Probe sprawdza DNS, gh auth, HEAD, lease i oryginalny historyczny PNG. FULL NATIVE READBACK PASS dowodzi odczytu, nie zapisu. Brak zależności instaluj tylko jeśli potrzebne: pkg install python python-pillow gh. Nie instaluj Git. Gdy skrypt przeniesiony do scripts/:

```sh
python "$HOME/repos/DriveDeck/scripts/DriveDeck-Termux-intake.py" init bydgoszcz-spichrze
# Przenieś rzeczywisty oryginał do $HOME/repos/DriveDeck/_lokalne/inbox/bydgoszcz-spichrze/master.png
python "$HOME/repos/DriveDeck/scripts/DriveDeck-Termux-intake.py" upload bydgoszcz-spichrze "$HOME/repos/DriveDeck/_lokalne/inbox/bydgoszcz-spichrze/master.png" --origin 'rzeczywisty generator i data' --note 'rzeczywiste pochodzenie, kadr, ID przekazania'
```

To przykład ID, nie wygenerowany plik. Jeśli dev umieścił plik gdzie indziej, sprawdź rzeczywistą ścieżkę projektu, nie zmieniaj dev. Importer obsługuje pojedynczy BASE master PNG/JPEG/WebP do 40 MiB, nie kompletną paczkę warstw/shared. Zachowuje dokładne bajty oryginału, tworzy review.jpg wyłącznie do podglądu oraz intake.json/readback.json. Nie ma tu automatycznego podziału, maskowania lub kompozytu. --check-only nie łączy się z siecią. Do dalszego eksportu użyj rzeczywistych plików i narzędzi repo w autoryzowanym środowisku; jeśli konieczny nowy transporter warstw, przygotuj go i przetestuj bez lokalnego Git na telefonie.

## Rejestr i publikacja

HANDOFF.json jest rejestrem dodatkowym, nie nowymi zadaniami. Przed generacją przeczytaj aktualny HEAD, BACKLOG, rejestr i PR intake/. Sprawdź lease, gotowe zależności i warunek wznowienia. Najpierw oceń nowe istniejące kandydatury, potem queue_order wykonalnych zadań. Hiellego priorytet po zmianie warunku, nie globalna bramka. W trybie B planuj tylko BASE z REF DONE i dostępną referencją/generatorem/realnym przekazaniem; zwykły select_work.py dla pełnych etapów. Nie deklaruj native_io/compose bez dowodu. Maks. 4 rekordy RESERVED/WAITING_UPLOAD/UPLOADED w całym rejestrze, 2–4 sceny na wykonalny pakiet lub konkretny pilot. Nie rezerwuj pustej pracy.

Przed kosztowną generacją CAS HEAD i lease, IN_PROGRESS oraz RESERVED z handoff_id, task_id, source_commit, previous_status, referencją i konkretnym celem. Po rzeczywistym obrazie sam podejmij decyzję wizualną. REJECTED jeśli znana wada; nie przekazuj do dalszego eksportu, zapisz dowód i ograniczenie. WAITING_UPLOAD tylko dla wartościowego realnie dostępnego pliku; zapisz rzeczywiste ID/link, nazwę, pochodzenie, ocenę i docelową ścieżkę. Nieznane wymiary/hashe null. Odtwórz previous_status albo zapisz uzasadniony REWORK, zwolnij lease przed oczekiwaniem na telefon; importer odmówi przy aktywnej dzierżawie. Jeśli generator kończy przebieg, odzyskaj rezerwację z rzeczywistym dowodem wyniku, nie na podstawie upływu czasu. Gdy wynik niedostępny, CANCELLED z rzeczywistą przyczyną. Nie powtarzaj identycznej próby. Użytkownika prosisz tylko o fizyczny transfer/autoryzację, nie decyzję QA.

Importer publikuje na intake/<scene>-<hash16> oraz assets/wallpapers/candidates/<scene>-local-intake-<hash16>/ i otwiera draft PR po pełnym odczycie. Nie zapisuje main, BACKLOG, kodu ani runtime. Koordynator weryfikuje aktualny HEAD/lease, REF/camera i ich hashe, listę plików, receipt verified_commit, oryginał i mały podgląd; nie scala obcych zmian. UPLOADED wyłącznie z realnym PR/commit i receipt. Porównaj oryginał do referencji, podejmij decyzję sam i zapisz CANDIDATES/RUNS/HANDOFF; REVIEWED przy przyjęciu do eksportu (nie DONE), REJECTED przy odrzuceniu. Draft PR można autonomicznie przyjąć do rejestru kandydatów po weryfikacji, bez dodatkowej zgody właściciela; zachowaj historię i konflikty. Jeżeli nie ma samodzielnego pełnego odczytu, użyj udokumentowanego natywnego readback z przypiętej rewizji, odnotuj gdzie/kto mierzył. Przed DONE konieczny ponowny pełny odczyt docelowego main, faktyczne warstwy/maski/kompozyty, audit_assets.py i gdy właściwe optimize_png_idat.py, hashlib oraz ocena semantyczna i wizualna. Żadna miniatura/receipt/plik WebP nie jest samodzielnym dowodem odbioru etapu.

Bez nowego wejścia lub wykonanej pracy brak commitu i identycznego raportu. Harmonogram działa do COMPLETE, nie powstają dodatkowe harmonogramy. Telefony nie są połączone automatycznie: probe i pierwszy realny upload pozostają PENDING. W tej aktualizacji 0 nowych masterów, 0 nowych DONE i niezmieniony BACKLOG.
