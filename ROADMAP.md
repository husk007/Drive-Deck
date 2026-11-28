**Kontrola 2026-11-25T12:00:00Z — P0:** P0 native fixture viewport QA: 6/6 archived source SHA-256 matches against fixture manifests, 10 cases (5 ratios x 2 scenes), 20 static diagnostic PNGs, center cover loses protected rectangle area in 8/10 cases; protected cover possible 3/10, contain fallback 7/10, adaptive ROI loss 0/10. Both contact sheets visually inspected: center crop cuts church crosses/towers and PKiN spire; contain margins conspicuous. 26/26 archived check_file checks PASS, 5249 B lossless IDAT savings. No new art, remote native PNG, full audit, app test or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-native-viewport-fixture.md).

**Kontrola 2026-11-25T08:06:00Z — P0:** P0 native transport gate: 11/11 exact complete PNGs recovered from three known QA archives, 2,974,903 B; 3 RGB masters (intentional no alpha), 4 native RGBA weather layers, 2 native 800x640 atlases, 2 display atlases. 8/8 RGBA check_file PASS; all 11 decode/hash match; 11/11 exact local Git push/fresh clone readback, 4 negative tests PASS. New staging utility and manifest on main; actual full PNGs remain local due to direct Git DNS failure and no connector path upload. No new composites, generations, or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. PREVIEW REVIEW, QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-native-transport-gate.md).

**Kontrola 2026-11-25T04:06:30Z — P0:** P0 artistic rain: 1 new ImageGen master, 66 extracted native streaks, 2 periodic RGBA textures (fine v1/v2, heavy unchanged), independent 3x3 repeat comparisons exact in both axes; 40 output compositions (32 effect, 8 baseline, duplicates across trials), 62/62 local check_file passes, 1203332 opaque foreground/back-rain test occurrences, zero leaks; 69215 B lossless IDAT savings. Fine v2 mean alpha 0.222→0.482, heavy 1.624. Fine still subtle by day, heavy somewhat long; approved depth and full binary transfer missing. One exact 9x28 native diagnostic PNG remote SHA-256 verified; full master/tiles local only. 0 new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared PREVIEW REVIEW, QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-artistic-rain.md).

**Kontrola 2026-11-25T03:01:00Z — P0:** P0 artistic fog: 1 new ImageGen source, 2 native alpha layers x 2 trials, 24 effect composites + 8 baselines on actual church/PKiN BASE fixtures, 54/54 local check_file PASS; 2,348,476 opaque foreground test occurrences, zero leakage. V2 horizontal edge MAE 4.544/0.308 -> 0/0; 186244 B lossless savings across both trials. One exact 48x48 native crop remote readback SHA-256 verified; complete layers/master local only. Visual improvement; far weak by day, near still overlaps portals; no accepted DEPTH/BASE. 0 new DONE, 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49. shared PREVIEW REVIEW, shared QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-artistic-fog.md).

**Kontrola 2026-11-25T02:05:00Z — P0:** P0 church BASE: deterministic solid-interior alpha correction on exact previous native master v1. 456431 alpha values repaired; 456347 background-dependent core pixels -> 0; RGB/zero-alpha footprint unchanged; 9 actual comparison composites, 19 local check_file PASS, 858 B lossless IDAT savings. Full native 1672x941 indexed white binary mask published and read back via Python hashlib, 4543 B. Corrected full master and QA remain local; 40 top-row nonzero pixels and unverified foreground geometry remain; REWORK. 0 new generations/DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared PREVIEW REVIEW, QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-church-opacity-repair.md).

**Kontrola 2026-11-25T00:03Z — P0:** native cumulus clipping, 2 actual BASE fixtures, 12 cloud composites + 4 baselines locally; 24/24 PNG checks, 395014 opaque foreground test occurrences, zero leaks. One verified candidate diagnostic PNG, 0 new DONE, 0 generations; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO, 610 total; REF 49/49, BASE 0/49, full QA 0/49. [Raport](docs/wallpapers/audit/2026-11-25/p0-cumulus-sprite-clipping.md).

**2026-11-24 20:17Z — P0 native input recovery:** 8/31 exact PNG originals recovered locally from eight historical QA ZIPs (6,001,198 bytes), 222 entries scanned, 51 hashlib hashes, 8/8 PNG checks PASS; new recovery utility and 5 regression assertions PASS. Missing locally: 18 shared and 5 Hiellego inputs. No new PNG or DONE; no full remote binary readback. 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO; REF 49/49, BASE 0/49, full scene QA 0/49. [Report](docs/wallpapers/audit/2026-11-24/p0-native-source-recovery.md). Do not repeat unchanged recovery attempts.

**Kontrola 2026-11-24T18:06:00Z:** P0 lunar alpha: 905933 core pixels alpha 248–254 -> 255, 71 detached pixels removed, zero RGB change; 4 actual BASE fixture composites, 21789 foreground test pixels, zero leakage, 15 local check_file PASS. One binary candidate mask and tested exporter published; full readback of PNG via Python hashlib. Visual difference <=4/255, no production promotion. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-lunar-alpha-core.md).

**Kontrola 2026-11-24T17:12:00Z:** P0 leaf atlas: 32/32 native cells nonempty and clear gutters; 22 contain disconnected alpha components (481 pixels); cell 7 original/one largest-component fixture and 4 actual BASE compositions, 13 local file checks PASS, zero opaque-foreground leakage. Broken protruding lines and stylized leaf remain; LEAF_PARTICLES DONE -> REWORK. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-leaf-atlas-topology.md).

**Kontrola 2026-11-24T16:14:00Z:** P0: RAIN_FINE/RAIN_HEAVY repeat contract mismatch, full source streams decoded and SHA-256 matched; heavy vertical seam MAE 33.945 -> 1.834/2.231 in two native alpha-only trials, visual gap/soft doubled streaks remain. 5 exact native crops transferred, 10 localized actual BASE compositions, 25/25 local check_file checks. 2 crop-only diagnostic PNGs, candidate exporter, no production promotion. 63 DONE / 1 REVIEW / 26 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-shared-rain-repeat.md).

**Kontrola 2026-11-24T15:12:00Z:** P0: Tatry, Bieszczady, Roztocze independent BASE review -> REWORK. 3 actual candidate sheets and 3 exact photos viewed; 8/10 layer streams available, 4 native Roztocze layers decoded, zero overlap/bottom gaps, 2190 magenta-heuristic pixels. Crop transfer rejected; no new PNG or DONE. 65 DONE / 1 REVIEW / 24 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49. [Raport](docs/wallpapers/audit/2026-11-24/p0-regional-independent-review.md).

**Kontrola 2026-11-24T14:08:00Z:** P0 fog v2: 2 native procedural candidates, 4 new v2 BASE fixture composites plus 2 v1 comparisons; mean alpha 2.50→7.12 and 4.05→16.74, zero horizontal edge alpha delta, zero far-fog leakage on opaque material-order test. 20/20 local file checks; visible improvement but cloud-like bands remain, both REWORK. 65 DONE / 1 REVIEW / 21 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-fog-style-refinement.md).

**Kontrola 2026-11-24T13:05:00Z:** P0: SNOW_FALL/HAIL original overlays fail atlas contract (missing cell metadata); both DONE -> REWORK. 928/666 native connected components, 8+6 exact isolated sprites exported as two candidate PNGs with cell metadata, 4 actual BASE composites, 19,284 covered back-particle pixels, 0 leaks, 24/24 local file checks. Distinction remains weak at screen scale. 65 DONE / 1 REVIEW / 21 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-precipitation-atlas-extraction.md).

**Kontrola 2026-11-24T12:05:09Z:** P0 fog: two new native 1280x720 periodic candidate PNGs; boundary alpha delta 0 and median repeat gap 0 for both, 4 real BASE fixture composites at two offsets, 18/18 file checks. Visual weakness (regular ribbons, low intensity), keep both tasks REWORK; no production promotion. 67 DONE / 1 REVIEW / 19 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-native-periodic-fog-repair.md).

**Kontrola 2026-11-24T11:06:00Z:** P0 shared fog: full connector-byte SHA-256 and native alpha scan of two sources; repeat gaps >=152/275 px, explicit tileable=false conflicts with horizontal-repeat contract. FOG_FAR/FOG_NEAR DONE -> REWORK. Two exact reduced samples, 4 sampled-fog scene composites, 2 baselines, 15/15 local file checks, one candidate PNG. 67 DONE / 1 REVIEW / 19 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations/new DONE. [Raport](docs/wallpapers/audit/2026-11-24/p0-shared-fog-repeat.md).

**Kontrola 2026-11-24T10:05:00Z:** P0 shared PREVIEW: recovered real moon disc/cumulus and six BASE layers (8 local SHA-256 matches, 6 full remote); 8 native scene composites, 4 crop/strip diagnostics, 4015 opaque foreground test pixels with zero leakage, 22/22 local file checks, lossless local trial saves 285425 B. One exact candidate PNG; no production promotion. 69 DONE / 1 REVIEW / 17 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations/new DONE. [Raport](docs/wallpapers/audit/2026-11-24/p0-shared-celestial-occlusion.md).

**Kontrola 2026-11-24T09:08:00Z:** P0 shared PREVIEW: 32/32 actual splash atlas cells nonempty with clear borders; 3 exact cells exported as one candidate PNG; 2 native scene fixture composites + 2 overlay and 2 BASE diagnostics locally. 6 contact checks PASS; light pavement visibility weak; no production approval. 69 DONE / 1 REVIEW / 17 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations/new DONE. [Raport](docs/wallpapers/audit/2026-11-24/p0-shared-splash-atlas.md).

**Kontrola 2026-11-24T06:12:00Z:** P0 — Wroclaw, Poznan, Lodz: 3 BASE REVIEW -> REWORK po porownaniu rzeczywistych kompozytow i 3 wybranych fotografii. 9 zrodlowych PNG: 9/9 lokalnych kontroli check_file PASS, 6/9 pelnych zdalnych SHA-256; 6 kompozytow i 3 mapy rol lokalnie (nie runtime). 69 DONE, 6 REVIEW, 12 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. 0 nowych produkcyjnych PNG/generacji/DONE. [Raport](docs/wallpapers/audit/2026-11-24/p0-urban-native-review.md).

**Kontrola 2026-11-24T05:04:31.197Z:** P0 — niezalezny odbior nowych kandydatow Baltyku, Kaszub i Jury: 10 rzeczywistych PNG RGBA8 zdekodowanych, 3 podglady i 3 dokladne fotoreferencje obejrzane. BASE wszystkich trzech REVIEW -> REWORK (kadr i semantyka granic). 69 DONE, 9 REVIEW, 9 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49; nowe PNG/kompozyty/generacje 0. Brak masterow i pelnego audytu Python. [Raport](docs/wallpapers/audit/2026-11-24/p0-regional-native-review.md).

**Kontrola 2026-11-24T04:08Z:** P0: odzyskano archiwum P0, sprawdzono 9 rzeczywistych warstw RGBA (audit_assets.check_file 9/9) i zlozono 6 lokalnych natywnych kompozytow na tlach testowych. Warszawa BASE REWORK (brak basenu fontanny), Krakow i Gdansk REVIEW, Hiellego REWORK po dodatkowej kontroli referencji. 69 DONE, 9 REVIEW, 6 REWORK, 526 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. PNG produkcyjne/generacje 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-recovered-fixtures.json).

**Kontrola 2026-11-24T03:00:32Z:** P0 shared PREVIEW: odtworzono wygasłą dzierżawę, przejrzano 20 rzeczywistych metadanych. Naprawiono błąd tekstowego compositing cirrus, błędny krok powielania miniatur i pomiar krawędzi w skali miniatury. 10/10 lokalnych testów pomocniczych PASS (wycinki metadanych i syntetyczne fixtures). Brak pełnych PNG/checkoutu, audytu PNG i kompozytów, więc shared PREVIEW REVIEW, QA TODO. 69 DONE, 10 REVIEW, 5 REWORK, 526 TODO; 610 rekordów, BASE 0/49, pełne QA 0/49, PNG/generacje 0. [Raport](docs/wallpapers/audit/2026-11-24/p0-shared-metadata-repeat-gate.json).

**Kontrola 2026-11-24T01:00:05Z:** P0, niezależna ocena istniejących BASE kościoła i Mazur: oba REVIEW → REWORK. Kościół ma zbyt szeroką fasadę względem wysokości, nieprawidłowy szczyt, hełmy i otoczenie. Mazury mają niewłaściwą wysokość kamery oraz ślady trzcin w warstwie wody i nasady w piasku. Obejrzano 6 rzeczywistych plików repo i 3 zdjęcia. **69 DONE, 10 REVIEW, 5 REWORK, 526 TODO /610; BASE 0/49, pełne QA 0/49.** PNG/kompozyty/generacje 0. Brak pełnego checkoutu, brak nowego audytu PNG. [Raport](docs/wallpapers/audit/2026-11-24/p0-alternate-base-review.json).

**Kontrola 2026-11-24T00:00:11Z:** P0: dodano bramkę ścisłej rekonstrukcji trzech rzeczywistych warstw Hiellego z kontrolą finalnych bajtów SHA-256 (Python hashlib), zgodności RGBA względem mastera i weryfikacją PNG. **6/6 lokalnych testów na syntetycznych fixtures PASS**, z integracją do narzędzia pełnego shared PREVIEW. Workflow oddaje wynik do oceny jako artifact, bez automatycznego zapisu na main. **Nie uruchomiono jeszcze na kompletnych prawdziwych PNG — brak natywnego checkoutu i runner GitHub zgłasza nadal 0 kroków.** DONE 69, REWORK 3, TODO 526, REVIEW 12 /610; BASE zaakceptowane **0/49**, pełne QA **0/49**, nowe PNG/generacje **0**. [Raport](docs/wallpapers/audit/2026-11-24/p0-native-base-gate.json).

**Kontrola 2026-11-23T23:03:00Z:** REF Żuławy (wiatrak Palczewo), Dolina Wisły (łachy i ramiona), Mazowsze (głowiaste wierzby) DONE. **49/49 REF**, **69/610 DONE**, 11 REVIEW, 3 REWORK, 1 BLOCKED, 526 TODO. BASE zaakceptowane **0/49**, pełne QA **0/49**. 6 JSON, nowe PNG/generacje/kompozyty **0**. Źródła obejrzane i rozdzielone od praw do ich pikseli, bez zamrożenia masterów. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-zulawy-wisla-mazowsze.json).

**Kontrola 2026-11-23T22:07:59.466Z:** REF Puszcza Białowieska (martwe drewno), Roztocze (Stawy Echo) i Pojezierze Pomorskie (Drawsko, Warniłęg–Uraz) zapisane jako źródłowe, obejrzane fotoreferencje. 6 JSON odczytanych z GitHub i zweryfikowanych parsowaniem, długościami, Git blob i SHA-256 JS (nie przez Python hashlib na zdalnych bajtach). **66/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 529 TODO**; BASE **0/49**, pełne QA **0/49**, PNG/kompozyty/generacje **0**. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-bialowieza-roztocze-drawsko.json).

**Kontrola 2026-11-23T21:06:46.232Z:** REF Bałtyk (wybrzeże Słowińskiego PN), Kaszuby (Jezioro Ostrzyckie) i Jura (ruiny Ogrodzieńca) zapisane jako zewnętrzne, obejrzane fotoreferencje; 6 JSON zweryfikowanych odczytem bajtów i SHA-256 w JS (implementacja sprawdzona na wzorcach Python hashlib; bez bezpośredniego hashlib dla zdalnych bajtów). **63/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 532 TODO**; BASE **0/49**, pełne QA **0/49**. PNG 0, generacje 0. Źródłowych zdjęć nie kopiowano, prawa do ich ponownego użycia niepotwierdzone. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-baltyk-kaszuby-jura.json).

**Kontrola 2026-11-23T20:16:49.747Z:** REF Beskidy (Babia Góra), Bieszczady (Połonina Caryńska) i Karkonosze (Śnieżne Kotły) DONE; 6 JSON zweryfikowanych lokalnym Python hashlib SHA-256 oraz zdalnym odczytem blobów. **60/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 535 TODO**; BASE **0/49**, pełne QA scen **0/49**. 0 PNG, 0 wywołań Imagegen. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-beskidy-bieszczady-karkonosze.json).

**Kontrola 2026-11-23T19:09:47.763Z:** REF Słupsk, Wałbrzych (Książ) i region Tatry DONE; 6 fotografią uzasadnionych JSON. **57/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 538 TODO**. BASE **0/49**, pełne QA scen **0/49**, PNG **0**, generacje **0**. Zdalna kontrola blob + SHA-256 w JS (hashlib Pythona i pełny audit_assets.py niewykonalne bez lokalnego checkoutu). [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-slupsk-ksiaz-tatry.json).

**Kontrola 2026-11-23T18:02:10.038Z:** REF Legnica (Śledziówki), Tarnów (ratusz) i Koszalin (katedra) DONE; 6 JSON ze wskazanymi i obejrzanymi fotografiami, zdalny odczyt oraz zgodny Python hashlib SHA-256 / Git blob. **54/610 DONE, 10 REVIEW, 3 REWORK, 2 BLOCKED, 541 TODO**. BASE **0/49**, pełne QA **0/49**, PNG **0**, generacje **0**. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-legnica-tarnow-koszalin.json). P0 pilot/shared bez zmian.

**Kontrola 2026-11-23T17:05:14Z:** 3 nowe fotograficzne REF Gorzów, Zielona Góra, Płock DONE, **51/610 DONE**, pozostałe 10 REVIEW, 3 REWORK, 2 BLOCKED, 544 TODO. Wszystkie 6 JSON sprawdzone SHA-256 przez `hashlib` i ponownie pobrane z GitHub; BASE 0/49, kompletne QA 0/49, 0 PNG. [Raport](docs/wallpapers/audit/2026-11-23/ref-batch-gorzow-zielona-plock.json).

# AA Launcher / DriveDeck — szczegółowa ROADMAP
Kontrola P0 2026-11-23T16:15Z: dodatkowy bezpośredni przegląd zdjęcia Onet nr 1 i istniejącego kompozytu Hiellego v7 potwierdził błąd wyposażenia: kadr referencyjny ma drzewa po prawej i balustradę po lewej, a BASE pokazuje puste duże donice po lewej, bez odpowiadającego rzędu drzew po prawej. **Hiellego BASE REVIEW → REWORK** (zgodność pikselowa pozostaje tylko technicznym fixture). Nowe PNG 0, generacje 0, zaakceptowane BASE 0/49, pełne QA 0/49. Dowód: [raport](docs/wallpapers/audit/2026-11-23/hiellego-planting-reference-v1.json).


Kontrola 2026-11-23T14:05Z: fotograficzne REF Bielsko-Biała, Gliwice i Zabrze DONE, 6 JSON zdalnie odczytanych i zweryfikowanych Python hashlib SHA-256 wraz z zgodnym Git blob. **45/610 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 550 TODO; BASE 0/49, pełne QA 0/49.** Zero nowych PNG i generacji. Hiellego, shared PREVIEW i BASE Mazur wymagają nowych wejść. Raport: docs/wallpapers/audit/2026-11-23/ref-batch-bielsko-gliwice-zabrze.json. Dzierżawa zamknięta, harmonogram aktywny.

Kontrola 2026-11-23T13:10Z: fotograficzne REF Kielce, Radom i Częstochowa DONE; **42/610 DONE, 11 REVIEW, 2 REWORK, 2 BLOCKED, 553 TODO**. BASE zaakceptowane 0/49, pełne QA 0/49. Sześć nowych JSON odczytano po zapisie; PNG i nowych generacji 0. Blokady pilota mają teraz failure_key oraz warunki wznowienia. Szczegóły w docs/wallpapers/RUNS.md i docs/wallpapers/audit/2026-11-23/ref-batch-kielce-radom-czestochowa.json.

## Aktualny priorytet — M0 i poprawa pilota równolegle (22 listopada 2026)

**Kontrola 2026-11-25T13:01:21Z — P0:** P0 water contract: three candidate BASE manifests, six preflight findings; 8 Python regression tests PASS, 65,536 synthetic alpha pairs, 6/6 actual archived BASE PNGs SHA-256 match and archived check_file PASS. Church water unverified in selected frame; PKiN basin absent in candidate; Mazury visible-water mask cannot prove complete footprint. No native water pixel test, new PNG, composite, generation or DONE; no production approval. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. Native binary transport remains blocked; resume with new correct master and local occlusion evidence. [Raport](docs/wallpapers/audit/2026-11-25/p0-water-footprint-contract.json).

**Kontrola 2026-11-25T01:05:00Z — P0:** P0 church BASE: two ImageGen originals assessed, both rejected for production. v1 closer proportions/forecourt but spires touch top and 456347/456431 near-opaque interior pixels change on dark vs white; v2 embeds sky/clouds/seasonal foliage, alpha 1..253. 6 new native composites + 3 baselines, 4 exact source SHA-256 matches, 19/19 local file checks, 87764 B lossless savings; one exact 270x3 diagnostic PNG published and fully verified; full native masters local only. 0 new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49. [Raport](docs/wallpapers/audit/2026-11-25/p0-church-corrective-master.md).


**2026-11-24 21:05Z — P0 shared preflight:** 20/20 metadata SHA-256 declarations match BACKLOG, 18/20 lengths declared, 64 atlas cell rectangles valid; 13/20 shared sources DONE, 7 REWORK. New read-only preflight checked 2 exact local PNG+JSON pairs, 8 regression assertions PASS; strict native export gate correctly fails. No new PNG, generation or DONE; REF 49/49, BASE 0/49, full scene QA 0/49; 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO. [Report](docs/wallpapers/audit/2026-11-24/p0-shared-contract-preflight.md).


**Postęp 2026-11-23:** REF Sopot (`sopot-molo`), Elbląg (`elblag-brama-targowa`) i Kalisz (`kalisz-ratusz`) zapisane i odczytane w 6 plikach JSON. **48 DONE / 610**, pozostałe 11 REVIEW, 2 REWORK, 2 BLOCKED, 547 TODO; BASE **0/49**, pełne QA **0/49**. Brak nowych PNG/generacji, brak działającego renderera. Szczegóły: [raport partii](docs/wallpapers/audit/2026-11-23/ref-batch-sopot-elblag-kalisz.json). Historyczne wpisy pozostawione poniżej.

Rozpoczynamy **M0: sprawdzenie CI/APK i prosty odtwarzacz PNG z manifestem**, równolegle z poprawą pierwszej sceny. Uruchomienie kodu nie czeka na ukończenie 49 scen. Niniejszy dokument określa plan i kryteria odbioru; nie potwierdza kompilacji APK, uruchomienia aplikacji ani wydajności renderera.

Zakres graficzny `assets-v1` pozostaje zamknięty: **34 miasta na 35 scenach oraz 14 regionów, razem 49 scen i 610 rekordów**. Kolejność produkcji opisują [WALLPAPER-ROADMAP.md](docs/WALLPAPER-ROADMAP.md) i [PRODUCTION-PLAN.md](docs/wallpapers/PRODUCTION-PLAN.md), a ustalenia kontroli — [AUDIT-2026-11-22.md](docs/wallpapers/AUDIT-2026-11-22.md). [BACKLOG.json](docs/wallpapers/BACKLOG.json) pozostaje źródłem statusów grafik; [specyfikacja warstw](docs/LAYERED-WALLPAPERS.md) określa ich wymagania. Jej wcześniejsze odłożenie kodu dotyczyło poprzedniej kolejności prac; obowiązuje równoległe M0 opisane tutaj.

Audyt Hiellego rozdziela dowód technicznego podziału pikseli od pełnego odbioru miejsca. Fotografia Onet nr 1 potwierdziła orientację BASE; otwarta ocena dotyczy wyposażenia i nasadzeń oraz kompletności porównania z referencją. **BASE pozostaje do REVIEW. DEPTH wymaga REWORK: cztery niespójne SHA-256 oraz przesłony, których nie zastępuje sam podział obrazu na klasy.** Dotychczasowe pliki mogą zasilić prototyp tylko jako jawnie oznaczone materiały testowe (`fixtures`), z opisem ograniczeń. Nie są dowodem odbioru sceny produkcyjnej ani prawidłowego zasłaniania drzew przez donice.

Najpierw potwierdzamy źródło, kadr i docelowy styl pilota, zanim powielimy je w pozostałych 48 scenach. Po dowodzie działania pilota i kontraktu może ruszyć **fala REF+BASE wszystkich 49 scen jako katalog podstawowych tapet**, z jawnym brakiem sezonów i efektów. Kolejne warstwy rozwijamy partiami; nie trzeba kończyć 12 etapów każdego miasta, żeby pokazać następne. Pierwsza kompletna scena, pełna biblioteka oraz integracje GPS/pogody/astronomii mają osobne kryteria odbioru. Konfigurację cyklicznej produkcji opisuje [AUTOMATION.json](docs/wallpapers/AUTOMATION.json), a historię prac [RUNS.md](docs/wallpapers/RUNS.md).

Wersja 1.1 • 22.11.2026 • status: skorygowany plan produktu i wykonania

Kontrola 2026-11-23T09:03:41.687Z: REF Gdynia, Szczecin i Bydgoszcz DONE; **33/610 etapów DONE**; zaakceptowanych BASE **0/49**, pełnych QA **0/49**. Sześć JSON referencyjnych potwierdzono odczytem i SHA-256 z repo; bez nowych PNG. Hiellego, shared PREVIEW i BASE Mazur pozostają do poprawy/odblokowania. Szczegóły w docs/WALLPAPER-ROADMAP.md i RUNS.md.
Kontrola 2026-11-23T10:09:00Z: 3 kolejne źródłowe etapy REF (Toruń, Lublin, Rzeszów) DONE; 36/610 etapów DONE, 0/49 zaakceptowanych BASE i 0/49 pełnych QA scen. Dodano 6 plików JSON, 0 nowych PNG; szczegóły w WALLPAPER-ROADMAP i RUNS.

**Aktualny plan 28.11.2026:** [specyfikacja produktu](docs/PRODUCT-SPEC.md), [równoległa produkcja](docs/wallpapers/PRODUCTION-PLAN.md). Katalog BASE wszystkich 49 scen może być wytwarzany i odbierany niezależnie od Hiellego i M0, na własnych zależnościach oraz przy zachowaniu kontraktu, pełnego odczytu i QA. Pilot/renderer pozostaje bramką integracji, nie blokadą produkcji. Historyczne wpisy pozostają dowodami poprzednich przebiegów.

## 1. Wizja i granice
DriveDeck to własny, minimalistyczny pulpit samochodowy działający jako aplikacja na telefonie Android i — po potwierdzeniu zgodności — wyświetlany na ekranie Android Auto. Projekt nie zastępuje firmware samochodu ani systemowego launchera Android Auto. Priorytety: czytelność w ruchu, bezpieczeństwo, wydajność, offline-first, prostota i estetyka. Docelowe środowisko testowe: Xiaomi 13T Pro / Android 16, Toyota Corolla E210 2019, AA Anything, Shizuku (opcjonalnie). Pierwsze testy tylko na postoju.

## 2. Architektura ekranu
### 2.1 Ekran główny
- Pełnoekranowa, adaptacyjna tapeta za przyciemnionymi widżetami; motyw jasny/ciemny.
- Lewy stały, wąski pasek: Home, Aplikacje, Nawigacja, Media, Telefon, Pogoda, Ustawienia. Po dotknięciu rozwija się boczny panel z podmenu; zawartość główna pozostaje widoczna i odpowiednio się zwęża. Wąskie ekrany: panel nakładany, z przyciskiem zamknięcia.
- Górny pasek: godzina, miasto/region, temperatura i symbol pogody, status łączności, opcjonalnie stan baterii telefonu.
- Centrum: duży skrót nawigacji / następny manewr tylko jeśli legalnie i technicznie dostępny z API; w przeciwnym razie przycisk otwierający nawigację. Kafelki pogody, kalendarza (opcjonalnie), ulubionych aplikacji.
- Dolny obszar: odtwarzacz (tytuł, wykonawca, play/pauza, poprzedni/następny), tylko przez dostępne i dozwolone API sesji multimedialnej.
- Edytor układu w telefonie: kolejność kafelków, rozmiar, widoczność, liczba kolumn; w samochodzie tylko proste akcje.
- Brak reklam, agresywnych powiadomień i drobnych elementów dotykowych.

### 2.2 Lewy panel i podmenu (inspiracja AnyAuto)
- Aplikacje: przypięte, ostatnie, wszystkie kompatybilne; wyszukiwarka i zmiana kolejności wyłącznie na telefonie/postoju.
- Nawigacja: skróty do dostępnych aplikacji i zapisanych miejsc; nie obiecujemy osadzania map obcych aplikacji.
- Media: lista dostępnych aplikacji, sterowanie aktywną sesją.
- Telefon: bezpieczne skróty do systemowego dialera/połączeń, bez własnego nieautoryzowanego dostępu do komunikacji.
- Pogoda: dziś, prognoza godzinowa, ostrzeżenia pogodowe.
- Narzędzia: zegar, kompas (opcjonalnie), diagnostyka rozdzielczości i połączenia.
- Ustawienia: motyw, tapeta, animacje, prywatność, cache, diagnostyka.
- Panel obsługuje dotyk, przycisk Wstecz i kontroler pokrętła, jeśli platforma dostarcza zdarzenia; stan panelu jest zachowywany przy przełączaniu ekranów.

## 3. Tapety — biblioteka i silnik
### 3.1 Model warstw
- Baza lokalizacji: miasto/region + charakterystyczna architektura lub krajobraz.
- Sezon: wiosna (zieleń i kwiaty), lato, jesień (żółte/pomarańczowe liście), zima (śnieg, gołe drzewa).
- Doba: rzeczywisty wschód/zachód na podstawie współrzędnych i daty, świt, dzień, zmierzch, noc.
- Pogoda: bezchmurnie, zachmurzenie, deszcz, śnieg, mgła, burza; źródło Open-Meteo lub inne API po sprawdzeniu licencji i warunków. Kod WMO z datą aktualizacji. Brak danych nie oznacza bezchmurnej pogody.
- Księżyc: faza i oświetlenie; prototyp może używać ręcznego ustawienia, a precyzyjny kierunek i wysokość nad horyzontem wymagają osobno sprawdzonych obliczeń astronomicznych.
- Subtelne animacje: chmury, deszcz, śnieg, liście, refleksy, delikatne falowanie morza; brak błysków i gwałtownych ruchów. Domyślnie redukcja ruchu podczas jazdy.
- Zmiana lokalizacji: geofencing z histerezą, brak skakania tapety na granicach miast; fallback do regionu, a potem do uniwersalnego krajobrazu Polski.
- Offline: ostatni pakiet pogodowy z datą pobrania, bazowe sceny dostępne lokalnie, aktualizacja w tle tylko gdy jest sieć.
- Grafiki w kilku warstwach (tło, sylwetka miasta, roślinność, atmosfera, księżyc). Mastery scen zachowują natywne PNG RGBA i wspólny kadr; ewentualne formaty dystrybucyjne dobieramy po pomiarze pamięci i sprawdzeniu zgodności alfy. Cache LRU i budżet pamięci podlegają kontroli w aplikacji.

### 3.2 Lokalizacje — priorytetowe
P0: Żyrardów (zabytkowe zakłady włókiennicze / architektura ceglana), Warszawa (Pałac Kultury i Nauki / skyline), Kraków (Wawel / Sukiennice), Gdańsk (Żuraw / nabrzeże), Wrocław (ratusz / mosty), Poznań (ratusz), Łódź (Manufaktura / przemysł), Katowice (Spodek), Gdynia (port), Szczecin (Wały Chrobrego).
P1: Bydgoszcz, Toruń, Lublin, Rzeszów, Białystok, Olsztyn, Opole, Kielce, Radom, Częstochowa, Bielsko-Biała, Gliwice, Zabrze, Sopot, Elbląg, Kalisz, Gorzów Wielkopolski, Zielona Góra, Płock, Legnica, Tarnów, Koszalin, Słupsk, Wałbrzych.
P2: pozostałe miasta wojewódzkie, miasta powiatowe według popytu, kolejne rozpoznawalne lokalizacje.
Regiony: Tatry, Beskidy, Bieszczady, Karkonosze/Sudety, Bałtyk, Mazury, Kaszuby, Jura Krakowsko-Częstochowska, Puszcza Białowieska, Roztocze, Pojezierze Pomorskie, Żuławy, Dolina Wisły, Mazowsze.
Każdy pakiet lokalizacji ma: ID, współrzędne/obszar, nazwę, źródła referencyjne zabytków, licencje, grafikę bazową, wersję, fallback i testy czytelności. Obrazy generowane przez AI oznaczamy jako interpretacje, nie zdjęcia ani wierne rekonstrukcje.

### 3.3 Przykład Żyrardowa
21 listopada, noc, bezchmurnie: ceglane zakłady, żółto-pomarańczowe drzewa, delikatne światło latarni, niebo i księżyc wyliczony z daty. Przykład nie oznacza, że warunki są aktualnie takie same. Przy deszczu: ciemniejsze niebo i dyskretne krople; zimą: gałęzie bez liści i śnieg, jeśli pogoda go wskazuje.

## 4. Integracja z AnyAuto i projektami bazowymi
- Inwentaryzacja funkcji AnyAuto: ekran informacyjny, lewy panel, nawigacja po podmenu, przełączanie aplikacji, przekazywanie dotyku, konfiguracja i połączenie z Android Auto.
- Osobna analiza kodu, licencji, zależności, kompatybilności z Android 16 i polityk Android Auto.
- Nie przenosimy pakietów ani uprawnień 1:1. Tworzymy adapter interfejsu i niezależne moduły, które można uruchamiać w trybie demonstracyjnym na telefonie.
- Open Car Project pozostaje obecną bazą eksperymentalną; AnyAuto i AA Anything są źródłami pomysłów/ewentualnych legalnie dostępnych integracji.
- Ryzyko krytyczne: Android Auto może nie zezwolić na pełnoekranowy, swobodny launcher, uruchamianie dowolnych aplikacji i osadzanie ich widoków. Shizuku nie gwarantuje obejścia ograniczeń hosta. Zapewniamy tryb telefonu i testowy tryb projekcji bez obietnicy zgodności.

## 5. Architektura techniczna

Poniższy kierunek wdrożenia wymaga konfrontacji z istniejącym kodem w M0; sama lista modułów nie oznacza, że zostały zaimplementowane.

- Kotlin + Jetpack Compose; moduły: ui-shell, navigation-menu, widgets, wallpaper-engine, weather, location, media, settings, persistence, car-bridge.
- Stan UI jednokierunkowy, rozdzielony od źródeł danych; repozytoria z cache i obsługą błędów.
- Lokalizacja: wyłącznie uprawnienia potrzebne do działania, preferowana przybliżona; użytkownik może ręcznie wybrać miasto; żadnego ukrytego śledzenia.
- Pogoda: jawny dostawca i częstotliwość aktualizacji, cache i timestamp; offline fallback.
- Media: Android MediaSession i dostępne API; bez obchodzenia DRM.
- Ustawienia: DataStore; testy logiki lokalizacji i pogody, UI screenshot tests, testy dostępności.
- Ekran: pomiar faktycznej powierzchni projekcji; układ responsywny, nie zakładamy 800x480 jako specyfikacji Toyoty; duże cele dotykowe >=48 dp i wysokie kontrasty.
- Wydajność: animacja ograniczana do niewielu FPS, pauza przy braku widoczności, brak kosztownego renderingu w tle; logowanie czasu klatki i zużycia pamięci.
- Prywatność: brak analityki domyślnie, lokalizacja nie trafia do logów, klucze API poza repo.

## 6. Etapy i kryteria odbioru

Etapy opisują osobne odbiory, nie jeden sztywny łańcuch. M0 biegnie równolegle z poprawą grafiki pilota. Fala REF+BASE w M2 rusza równolegle z M0/M1 na własnych gotowych wejściach, bez globalnej bramki pilota. Integracja katalogu w aplikacji wymaga sprawdzonego kontraktu. Wybór prac wynika z fazy PRODUCTION-PLAN i gotowych zależności; `queue_order` rozstrzyga remisy. 49/49 QA zamyka zakres grafik, nie jest warunkiem rozpoczęcia integracji.

### M0 — CI, APK i odtwarzacz testowy

- [ ] Audyt istniejącego kodu, zależności, licencji i konfiguracji budowania; odtwarzalna kompilacja APK w GitHub Actions oraz właściwe testy.
- [ ] APK uruchamia się na Xiaomi 13T Pro; zapisany wynik uruchomienia i znane ograniczenia.
- [ ] Prosty odtwarzacz wczytuje lokalny manifest i PNG, respektuje kolejność warstw, natywny kadr, przezroczystość i brakujące pliki. Sterowanie warstwami i sceną odbywa się ręcznie.
- [ ] Kandydaci użyci do testów są oznaczeni jako `fixtures`; ekran testowy i raport wskazują, że ich geometria i przesłony nie zostały przyjęte do produkcji.
- [ ] Zrzuty dla testowych obszarów 800×480, 1024×600, 1280×720 i 1920×720; pomiar kadru, pamięci i czasu renderowania. Rozdzielczość Corolli zostaje ustalona z rzeczywistego pomiaru.

### M1 — pierwsza pełna scena i podstawa pulpitu

- [ ] Źródło, kadr oraz styl Hiellego potwierdzone przed seryjną produkcją; BASE ma dowód zgodności z referencją, a DEPTH ma zgodne hashe i sprawdzone przesłony.
- [ ] Wszystkie wymagane etapy Hiellego oraz shared QA zakończone; N_A i wyłączenia pojedynczych wyników uzasadnione konkretnym kadrem.
- [ ] Siedem końcowych podglądów pochodzi z właściwych warstw. Oddzielny test integracyjny potwierdza ich wyświetlenie w odtwarzaczu na telefonie.
- [ ] Home, zegar, podstawowe kafelki i adaptacyjny panel działają na tle pilota; ręczny wybór wariantu pozostaje dostępny bez danych pogodowych/GPS.

### M2 — rozszerzanie biblioteki assets-v1

- [ ] Kościół w Żyrardowie i `region-mazury` sprawdzają kontrakt na innych typach scen w istniejącym zakresie.
- [ ] Równolegle od P0: fala REF+BASE wszystkich 49 scen, bez dopisywania P2. Katalog podstawowych tapet jawnie wskazuje brak sezonów/efektów i nie przyznaje pełnego QA scen.
- [ ] DEPTH, roślinność, sezony, LIGHT i SURFACE rozwijane partiami według gotowości oraz cech kadru, zamiast kończenia wszystkich 12 etapów jednego miasta przed rozpoczęciem następnego.
- [ ] Przyjęte materiały i podstawowe tapety są integrowane przyrostowo. Odbiór etapu, pełne QA sceny, test wyświetlania w aplikacji i raport biblioteki są rozdzielone.
- [ ] Pobieranie paczek, cache, fallback offline i budżet pamięci sprawdzone na rzeczywistych plikach.
- [ ] Wszystkie 610 rekordów mają stan końcowy DONE albo uzasadnione N_A; 49 QA scen i shared QA mają DONE, a katalog i pakiety zostały ponownie pobrane oraz sprawdzone.

### M3 — dane i zachowanie adaptacyjne

- [ ] Po sprawdzeniu renderera: lokalizacja/geofencing z histerezą, ręczny wybór miasta, regiony i fallback.
- [ ] Wiarygodne dane pogodowe z API, jawny stan „brak danych”, czas aktualizacji i cache offline.
- [ ] Astronomiczny wschód/zachód, faza i pozycja Księżyca z osobno zweryfikowanych obliczeń.
- [ ] Animacje z redukcją ruchu, pauzowaniem poza widocznością i pomiarami wydajności; mokrość i zalegający śnieg niezależne od aktualnego opadu.

### M4 — pełny panel, widżety i integracje

- [ ] Lewy pasek i podmenu: Aplikacje, Nawigacja, Media, Pogoda, Ustawienia; obsługa Wstecz, panel adaptive/overlay i zapamiętywanie wyboru.
- [ ] Sterowanie mediami i status odtwarzania, pogoda dziś/godzinowo oraz ostrzeżenia.
- [ ] Skróty nawigacji i aplikacji dostępnych w środowisku; konfigurowalne kafelki i ustawienia na telefonie, bez martwych przycisków.
- [ ] Audyt AnyAuto, AA Anything i połączenia z hostem zakończony dowodem zakresu legalnie i technicznie dostępnych funkcji.

### M5 — integracja samochodowa i stabilizacja

- [ ] Test na postoju w Corolli: projekcja, przyciski, dotyk, pasek systemowy, rzeczywista rozdzielczość i czytelność.
- [ ] Testy jasność/noc, połączenie/rozłączenie, utrata GPS, utrata sieci oraz dłuższa sesja.
- [ ] Zgodność z ograniczeniami platformy; funkcje dostępne tylko na telefonie są jasno wskazane.
- [ ] Wersja beta APK, changelog i instrukcja instalacji.

## 7. Priorytety MoSCoW
MUST: stabilne uruchomienie, ekran główny, lewe menu, poprawny layout, lokalizacja/fallback, podstawowe tapety, tryb offline, bezpieczne sterowanie.
SHOULD: pogoda na żywo, faza Księżyca, sezony, 10 lokalizacji, media, ustawienia.
COULD: dodatkowe miasta, subtelne animacje, własne paczki tapet, kalendarz, diagnostyka.
WON'T w pierwszej wersji: odtwarzanie wideo podczas jazdy, obchodzenie blokad Android Auto, uruchamianie dowolnych aplikacji z gwarancją działania, własny system nawigacji.

## 8. Definicja ukończenia
Funkcja jest „gotowa” dopiero gdy kod jest w repo, CI przechodzi, istnieją testy/QA, UI działa na telefonie, brak krytycznych błędów i opisano ograniczenia Android Auto. Sam commit nie oznacza ukończonego etapu.

Materiał graficzny otrzymuje DONE osobno: po ocenie referencji, wyglądu, rejestracji i właściwych przesłon, sprawdzeniu formatów oraz SHA-256 obliczonym z rzeczywistych bajtów i potwierdzonym zdalnym odczytem. Git blob SHA-1 lub zerowy błąd ponownego złożenia dowodzą ograniczonej własności technicznej, a nie zgodności sceny z miejscem. Przejście testu na materiale `fixture` nie zatwierdza tego materiału do katalogu produkcyjnego.

## 9. Rejestr ryzyk
R1 Krytyczne: restrykcje Android Auto i brak zgodnej projekcji; mitigacja: prototyp i test M0/M5, fallback telefon.
R2 Wysokie: niezgodne zależności upstream / CI; mitigacja: przypięty commit i szybkie poprawki.
R3 Średnie: nieaktualna pogoda/GPS; mitigacja: cache, timestamp, ręczne miasto.
R4 Średnie: rozproszenie kierowcy; mitigacja: mały ruch, prosty UI, duże cele, brak błysków.
R5 Średnie: prawa do materiałów graficznych; mitigacja: licencje i własne ilustracje.
R6 Średnie: bateria/temperatura telefonu; mitigacja: redukcja FPS, pauzowanie, profilowanie.

## 10. Najbliższa kolejność prac

1. W M0 sprawdzić budowanie i uruchomienie APK, następnie wczytanie manifestu oraz PNG; istniejące kandydatury wykorzystać tylko jako oznaczone materiały testowe.
2. Równolegle poprawić pilota według audytu: potwierdzić źródło, kadr i styl BASE, naprawić metadane oraz semantykę DEPTH i wykonać rzeczywiste kompozycje z drzewami oraz donicami.
3. Potwierdzić działanie pilota i kontraktu; kościół oraz Mazury wykorzystać do sprawdzenia innych typów scen. Domykać materiały wspólne i pierwszą pełną scenę, z oddzielnym odbiorem integracji.
4. Równolegle z pilotem uruchomić falę REF+BASE 49 scen jako podstawowy katalog, a kolejne warstwy dodawać partiami według cech i zależności. Nie zaliczać brakujących sezonów/efektów ani pełnego QA sceny. Liczbę wyników i tempo raportować po wykonaniu, bez obietnicy określonej przepustowości.
5. Po sprawdzeniu renderera dołączać GPS, pogodę, astronomię i animacje oraz rozwijać pulpit. Te prace nie wymagają gotowości całego katalogu.
6. Po końcowym odbiorze 49 scen i shared QA zamknąć `assets-v1` i jego zadanie produkcyjne. Stabilizację aplikacji oraz integrację samochodową rozliczyć według odrębnych kryteriów M5.

Kontrola 2026-11-23T11:08:18.638Z: w P0/M0 przygotowano **weryfikowalny kontrakt fixture** `assets/wallpapers/fixtures/zyrardow-hiellego/render_manifest.json` oraz skrypt złożenia 3 istniejących warstw BASE z `sky_day` (SHA-256 bajtów i wspólna geometria). Testy syntetyczne 5/5 PASS; prawdziwy kompozyt, odbiór wizualny i APK NIE zostały uruchomione w pełnym checkout. Nie oznacza to zaakceptowanego BASE ani gotowego odtwarzacza w aplikacji. Liczniki 36/610 DONE, BASE 0/49, QA 0/49.

Kontrola 2026-11-23T12:07:57.545Z: 3 REF DONE (Białystok, Olsztyn, Opole). 39/610 zadań DONE, 0/49 BASE, 0/49 QA. Bez nowej grafiki PNG i bez dowodu uruchomienia APK.


**Kontrola 2026-11-24T07:10:00Z:** P0: Katowice, Gdynia, Szczecin BASE REVIEW -> REWORK. 9 source PNG archive SHA-256 and recorded Git blob match, 9/9 file checks PASS; 6 native contrast composites + 3 ownership maps locally, not runtime. 69 DONE, 3 REVIEW, 15 REWORK, 523 TODO / 610; REF 49/49, BASE 0/49, QA 0/49. No new production PNG/generations/DONE. No full remote binary readback. [Raport](docs/wallpapers/audit/2026-11-24/p0-remaining-urban-review.md).


**Kontrola 2026-11-24T08:12:00Z:** P0: Krakow and Gdansk BASE REVIEW -> REWORK against exact selected photographs; six native PNGs tested losslessly (4147123 -> 4135234 bytes), three local composites, one exposed-water candidate PNG published. No new production BASE or DONE; 69 DONE / 1 REVIEW / 17 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. 0 generations. [Raport](docs/wallpapers/audit/2026-11-24/p0-krakow-gdansk-lossless.md).


**Kontrola 2026-11-25T06:09:00Z:** P0 recovered interrupted combined weather run: 12/12 source hashes, 43/43 archived PNG checks, 32 previously created actual BASE fixture composites (4 baseline, 12 single effect, 16 combined); 811 B diagnostic published and independently read back using Python hashlib. No new generation/composite/DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO, REF 49/49, accepted BASE 0/49, full QA 0/49. shared PREVIEW REVIEW, QA TODO. Lease released. [Raport](docs/wallpapers/audit/2026-11-25/p0-combined-weather-recovery.md).


**Kontrola 2026-11-25T07:04:00Z — P0:** P0 snow/hail: one ImageGen master, 40 distinct sprites (20+20), six local atlases (native 800x640, display 120x96, distant 50x40 for each effect), 120/120 occupied cells across scales, zero gutter pixels, 8 actual effect composites + 4 baselines, 18/18 local check_file PASS, 12832 opaque material-order test occurrences and zero leakage; 5731 B lossless IDAT savings. Two complete distant atlas fixtures with source rectangles persisted and independently read back by hashlib (3719 B total). Native source/full atlases local only; native shapes distinct, at small display scale subtle/similar. Both REWORK, 0 new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO, REF 49/49, BASE 0/49, full QA 0/49; shared 13/22 DONE, PREVIEW REVIEW, QA TODO. Lease released. [Raport](docs/wallpapers/audit/2026-11-25/p0-artistic-precipitation-atlas.md).

**Kontrola 2026-11-25T09:06:00Z — P0:** P0 offline fixture contract replay: 6/6 exact native archived source PNGs match current BACKLOG, 2/2 actual manifest executions equal direct source-over decoded RGBA, 8 local outputs (2 transparent, 6 solid-background diagnostics, including 2 previously matching light baselines), 14/14 check_file PASS, 12/12 rejection tests PASS, 500173 B lossless IDAT savings. Three published script/manifest files fully fetched as base64 and independently decoded with hashlib, exact 7165 B. Report UTF-8 text readback equal. No shared sky, approved DEPTH, app/animation test or new remote PNG; no new art or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared 13/22 DONE, PREVIEW REVIEW, QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-fixture-render-contract-replay.md).


**Kontrola 2026-11-25T10:00:00Z — P0:** P0 Hiellego: 3 new reference photographs inspected, 1 existing actual BASE/TRUNKS QA sheet reopened. Reverse-view small containers are not evidence of the continuous left planter row; right-side tree wells and local wall lamps remain required. No new master, PNG, composite or DONE; BASE/DEPTH/TRUNKS REWORK. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. New corrective brief grounded in additional evidence; do not repeat reference-only review. Lease released. [Raport](docs/wallpapers/audit/2026-11-25/p0-hiellego-independent-inventory.json).


**Kontrola 2026-11-25T11:07:00Z — P0:** P0 runtime export preflight: 610 records/2496 expected paths; no DONE dependency violation. 26 metadata-eligible files (13 PNG + 13 JSON, 20,566,014 B) from 13 shared DONE stages; 25 known non-DONE required canonical paths excluded (15 PNG + 10 JSON); zero complete production paths pending scope QA. 12 local Python tests PASS, including 11/11 existing candidate PNG bytes/hash and all 11 denied. New script exact UTF-8 readback; no full remote PNG readback, new PNG, composition, APK or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE; PREVIEW REVIEW, QA TODO. Lease released. [Raport](docs/wallpapers/audit/2026-11-25/p0-runtime-eligibility.json).


**Kontrola 2026-11-25T12:08:00Z — P0:** P0 artistic leaf atlas: 1 ImageGen master, 24 actual leaves, v1 pale fringe -> v2 24/24 strong-alpha single components (7/24 before), 72/72 occupied atlas cells in 3 scales with zero gutter pixels; 12 v2 native composites on 2 real rejected BASE fixtures, 6/6 input SHA-256, 21/21 archived check_file PASS per trial, 8914 opaque material-order test occurrences and zero leaks; 823179 B lossless IDAT savings v2. Full 72x48 1715 B far atlas persisted, post-publication Python hashlib exact byte readback. Native source/full atlases remain local, no semantic DEPTH, runtime, app or animation QA. LEAF_PARTICLES REWORK, new DONE 0; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE; PREVIEW REVIEW, QA TODO. Lease released. [Raport](docs/wallpapers/audit/2026-11-25/p0-artistic-leaf-atlas.md).

**Kontrola 2026-11-25T14:00:14Z — P0:** P0 static atlas transform QA: 11/11 archived source SHA-256 matches; 64 art sprites, 1344 scale/angle cases, tight crop loses nonzero alpha in 864 (291 >1% mass); worst leaf 9.15%, snow 6.36%, hail 2.83%; padded border clear 1344/1344. 14 native diagnostic composites (12 effect, 2 baseline) on two rejected BASE fixtures; 136357 opaque-back test occurrences, zero leaks, 25 local check_file passes, 8458 B lossless IDAT savings. New art/DONE 0; native QA archive local only, no approved DEPTH, app or animation. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO. [Raport](docs/wallpapers/audit/2026-11-25/p0-atlas-transform-fixture.json).


**Kontrola 2026-11-25T15:07:01Z — P0:** P0 rain resampling: 32 cases on two real rejected BASE fixtures; 68 local diagnostic PNGs (4 native, 64 scaled); 8/8 archived input PNG hash/check matches plus master hash; 76/76 local check_file PASS; 67,013 B lossless IDAT savings. Separate layer filtering versus native-first BOX: 27/32 cases with incremental rain difference >=3, 1,473 affected pixel occurrences, max 15/255, 151 newly visible occurrences in behind-BASE fixture. Fine daytime visibility at 418x235: 725/196,460 pixel occurrences >=3 (two scenes). Native transfer remains unavailable; no approved depth, runtime, animation or new DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO. Lease released. [Raport](docs/wallpapers/audit/2026-11-25/p0-rain-resampling-contract.md).

**Kontrola 2026-11-25T17:04:08.808Z — P0:** fine rain visibility repair: 8/8 archived PNG hashes plus master verified; two targeted alpha-only gains, 32 cases, 36 saved actual BASE fixture composites (4 native, 32 scaled), 46 local archived check_file PASS, 24,567 B lossless IDAT savings; 10,846,976 opaque material-order test occurrences, zero leaks. Day behind 418x235 ge3 pixels 725 -> 1263 (gain150) / 1937 (gain200), heavy 3732; gain200 ge8 240 exceeds heavy 159 and clips 1 alpha pixel. Gain150 preferred for further test, not production; native transfer and approved DEPTH absent. New generations/DONE 0; retain REWORK, no repeated gains. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE. docs/wallpapers/audit/2026-11-25/p0-fine-rain-visibility-repair.json [Raport](docs/wallpapers/audit/2026-11-25/p0-fine-rain-visibility-repair.json). Lease released.


**Kontrola 2026-11-25T18:03:04.228Z — P0:** P0 color-space fixture QA: 10/10 archived source SHA-256 matches (9 layer PNG + fog master), 12 native cases x 2 blend modes, 32 composites (24 effect, 8 baseline), 41/41 local check_file PASS; 8,117 B lossless IDAT savings. Incremental effect (matching baseline subtracted) differs >=3 channel levels in 4,057,843 pixel occurrences, >=8 in 2,940,404, max 66/255; 4,898,032 opaque foreground test occurrences, zero far-fog leaks. Linear-light brighter on dark diagnostic skies, near fog still crosses portal. Not semantic DEPTH, production, APK or animation. New art/DONE 0; native binaries local only. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. No repeat without changed inputs. [Raport](docs/wallpapers/audit/2026-11-25/p0-color-space-fixture.json).

**Kontrola 2026-11-25T19:04:00Z — P0:** P0 alpha representation QA: 8/8 archived native PNG SHA-256 matches, 8 cases, 28 local native composites (24 effect + 4 baseline), 36/36 local check_file PASS, 28,745 B lossless IDAT savings. Correct premultiplication differs by <=1 channel level; incorrect second alpha multiplication differs >=3 in 1,176,771 pixel occurrences, >=8 in 882,951, max 60/255; 311,812 previously visible occurrences fall below threshold 3, zero differences in 1,402,420 opaque foreground fog test occurrences. Visual: dark day streaks, weak night fog/rain under double multiplication. No semantic DEPTH, approved scene, APK, animation or native remote transfer. New art/DONE 0; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE. No repeat without changed input or renderer. [Raport](docs/wallpapers/audit/2026-11-25/p0-alpha-representation-fixture.json). Lease released.


**Kontrola 2026-11-25T20:01:00Z — P0:** P0 native candidate handoff: 13 existing full 1672x941 PNGs (2 masters, 5 layers, 6 real prior fixture composites), 13/13 SHA-256 matches, 11/11 local audit core passes + 2 intentional RGB master checks; 11,927,936 B ZIP; local Git importer staged/read back 14 exact files, idempotence and active lease rejection passed. Full binaries not remotely published. No new art/composites/DONE; existing REWORK and semantic gates retained. REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. docs/wallpapers/audit/2026-11-25/p0-native-candidate-handoff.json Lease released; automation unchanged.


**Kontrola 2026-11-25T22:04:30.831Z — P0:** Hiellego metadata-only: four current JSONs reconcile v7 BASE to REWORK (fixture only), REF remains DONE; no change to native canvas, source layers or anchors. 4/4 exact local Python hashlib metadata digests; new PNG/composite/generation/DONE 0. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, scene QA 0/49, shared 13/22 DONE. Existing failure key/resume condition retained; corrected native master and full authorized transfer still required. [Raport](docs/wallpapers/audit/2026-11-25/p0-hiellego-status-reconciliation.json). Lease released.


**Kontrola 2026-11-25T23:09:00Z — P0:** P0 Mazury native water evidence: 5 complete source PNGs SHA-256 checked in JS, 1,573,352 native pixels; water footprint 662,225, visible mask 536,936, 125,289 opaque reed-over-water pixels, zero visible-alpha formula mismatches. Actual reeds on/off confirms baked ghosts and foreground residue; 1 full-native binary diagnostic footprint mask, 655 B, Python hashlib exact remote byte readback; no new durable full-color composite or art. REWORK, no new DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. No repeat without corrected camera/master. [Raport](docs/wallpapers/audit/2026-11-25/p0-mazury-native-water-evidence.json). Lease released.


**Kontrola 2026-11-26T00:06:00Z — P0:** P0 M0 offline fixture contract enforcement: existing compositor silently accepted 20/20 invalid declarations across church/PKiN real BASE fixtures; fixed code rejects 20/20, correct native decoded RGBA exactly unchanged in both cases and equal to direct source-over; 6/6 source SHA-256 checks, 8/8 archived check_file passes, 3 synthetic sky opacity cases. 3 scripts exact remote readback, local PNGs not remote, no actual shared sky, device or animation QA. New art/DONE 0; original BASE REWORK and failure keys retained. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, scene QA 0/49, shared 13/22 DONE. docs/wallpapers/audit/2026-11-26/p0-fixture-contract-enforcement.md. [Raport](docs/wallpapers/audit/2026-11-26/p0-fixture-contract-enforcement.md). Lease released.


## 2026-11-26T01:02:00Z — regional disposition reconciliation

P0 metadata-only regional disposition: Tatry artificial light inventory corrected (absent in selected reference; no waiver); Tatry, Bieszczady and Roztocze candidate manifests REVIEW -> REWORK, explicit no runtime, three scene-specific failure keys and resume conditions. Four metadata files hashed locally with Python hashlib and exact Git blob readback; existing master/layer bytes and evidence unchanged. No new visual review, PNG, composition, generation, full audit or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE. [Report](docs/wallpapers/audit/2026-11-26/p0-regional-disposition-reconciliation.json). Lease released; schedule unchanged.


## 2026-11-26T01:59:00Z — wallpapers-20261126T0155Z-png-contract-gate

P0 native PNG encoding gate: 6/6 exact archived native source SHA-256 matches and explicit RGBA8/sRGB; previous Pillow compositor accepted 6/6 incompatible encoded inputs (RGBA16, conflicting gamma/chromaticity), new rejects 6/6 and labels 2 untagged inputs unverified. Two native fixture composites with explicit sRGB and exactly unchanged RGBA, 8/8 archived check_file passes, lossless IDAT unchanged; 3 unit methods PASS and 20/20 earlier guard cases still rejected. 3 scripts exact UTF-8 remote readback. No full native PNG publication, art, approved BASE, device or animation, new DONE 0. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE. Preserve failure keys; no repeat without changed inputs. Lease released; schedule unchanged. [Report](docs/wallpapers/audit/2026-11-26/p0-native-png-encoding-gate.json).


**Kontrola 2026-11-26T03:10:00Z — P0:** P0 splash contact fixture: 32 atlas cells scanned (no cell-edge support); one exact existing procedural cell exported (160x180, 475 nonzero alpha), 6/6 archived BASE source hashes, 6 actual native composites + 4 overlays, 17 local check_file passes, 225 B IDAT savings. On two rejected BASE fixtures, naive cell-centre misaligns ripple by (4,34) px and clips 319/475 alpha-support pixels at one bottom point; manually chosen impact pivot and contact gate keep 4 valid positions without loss, reject 4 invalid facade/sky positions. Candidate cell remote readback exact via Python hashlib after one corrected transfer; no full native preview, wet mask, approved DEPTH, APK, animation, new art or DONE. REF 49/49, BASE 0/49, QA 0/49, shared 13/22 DONE; PREVIEW REVIEW, QA TODO. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO. No repeat without changed inputs. [Raport](docs/wallpapers/audit/2026-11-26/p0-splash-contact-fixture.json).


**Kontrola 2026-11-26T04:06:00Z — P0:** P0 source preflight only: recovered 2 full-size historical Library PNGs (1672x941, 6,461,710 B, Python hashlib SHA-256); neither is the corrected Hiellego master. Neutral image alpha 10..253, all 1,573,352 pixels partial, empty left planters and absent right-side trees; approved night style reference has baked light/moon/wet paving. Not the registered v7 source hash. Shared sky native read still unavailable: empty Contents payload and binary blob UTF-8 decode error; direct Git DNS unavailable. No new generation, composite, production PNG or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full QA 0/49, shared 13/22 DONE. No active lease, no production task started; no repeat without changed inputs; schedule unchanged. [Raport](docs/wallpapers/audit/2026-11-26/p0-source-recovery-preflight.json).

**Kontrola 2026-11-26T23:59:00Z — P0:** P0 recovery reacceptance: registered 8 previously imported native candidate PNGs (6,806,150 B), 8/8 local archive SHA-256 and Git blob identities match, 6/6 complete remote byte SHA-256 matches (JS digest against local Python hashlib); 2 large church master payloads unavailable in connector. 3/3 Release archive size/digest matches (159,261,969 B, not redownloaded). 6/6 RGBA audit core PASS, 2 RGB source masters intentionally lack alpha; no explicit sRGB chunks. Reopened existing rain/fog/church actual contact sheets. Exact church opacity replay 1,284,201 B, prior SHA-256 match, 456,431 alpha corrections, 0 RGB changes, 40 nonzero top-row pixels remain. All five stages REWORK; source transfer blocker resolved for imported rain/fog only. No new art, scene composite, remote PNG, production DONE, APK or animation. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE. [Raport](docs/wallpapers/audit/2026-11-27/p0-recovered-native-reacceptance.json).

**Kontrola 2026-11-27T01:04:00Z — P0:** P0: added a read-only native-checkout QA exporter and workflow for the 8 recovered candidates, real registered Hiellego BASE and canonical day/night skies. Local compile and 10/10 synthetic assertions PASS; workflow run 45920293970 completed failure, 0 recorded steps, 0 artifacts, logs 404 BlobNotFound. Thus no actual PNG/composite/hash readback or DONE; shared PREVIEW stays REVIEW; no new generation, APK/animation or production approval. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. No unchanged runner retry; resume on working authorized checkout or runner evidence. Lease released; schedule unchanged. [Raport](docs/wallpapers/audit/2026-11-27/p0-recovered-weather-qa-runner.json).

**Kontrola 2026-11-27T02:08:00Z — P0:** P0 native Termux handoff: published separate authorized checkout wrapper, 10/10 local synthetic/ mocked tests PASS, script full text readback exact and local hashlib SHA-256. Native execution still pending; no new PNG/composites/DONE, no full material audit or animation/APK. Wrapper uses existing exporter, candidate-only branch and exact remote byte/SHA-256 checks before opening PR; no main writes from phone. No unchanged Actions retry. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. [Raport](docs/wallpapers/audit/2026-11-27/p0-native-termux-handoff.json).

**Kontrola 2026-11-27T03:00:00Z — P0:** P0 fine rain RGB contrast: 9/9 archived source/master SHA-256, 2 RGB-only native variants, alpha unchanged (57,835 nonzero pixels), 36 native fixture composites, 32 cases, 47 check_file passes, 10,846,976 opaque material-order occurrences, zero leaks, 2/2 exact replay. At 418x235 day behind, original/mid/dark/heavy >=3 differences 72/1649/2904/772; both tints violate fine/heavy ordering, night visibility drops. Actual contact sheet reviewed; neither approved. Native outputs and composites local; 32x32 diagnostic crop and replay script published, not runtime. No generation, accepted BASE, full audit, APK/animation or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. [Raport](docs/wallpapers/audit/2026-11-27/p0-fine-rain-contrast.json).

**Kontrola 2026-11-27T05:08:00Z — P0:** P0 independent native handoff integrity: 36/36 real archived church/PKiN native composites (58,560,832 B) verified against recorded SHA-256, size, opaque RGBA and archived audit_assets core; 36/36 independent Pillow/NumPy native delta metrics match. New exporter receipt gate verifies 13 sources plus master, actual native canvas, labels, pixel metrics and exact panel pixels. 7/7 archive negative cases plus 7/7 synthetic-registry integration negative cases rejected, including hash-consistent miniature/nonopaque/wrong panel. Integration fixture reused actual archived PKiN composites under test labels, not a Hiellego render. No new production PNG/composites, no full native Hiellego execution, no art, APK/animation or DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full QA 0/49, shared 13/22 DONE. Preserve existing failure keys; no repeat without changed inputs. [Raport](docs/wallpapers/audit/2026-11-27/p0-native-handoff-integrity.json).

**Kontrola 2026-11-27T06:12:23Z — P0:** P0 fractional cumulus filtering: 7/7 actual archived source SHA-256 matches; 8 cases across two rejected native BASE fixtures, 20 new local full native composites (4 baselines + 16 variants), 29 local audit core checks PASS. Weighted source-over oracle max 1; naive straight-RGB filtering differs by >=3 in 474 pixel occurrences (>=8: 64, max 12/255), 487,298 opaque support occurrences, zero leaks. Contact sheet and enlarged actual edge reviewed; differences small, no approval. One full native two-color indexed diagnostic mask (79 pixels, 485 B) published and full remote bytes verified in Python hashlib; replay script published. Full color composites retained locally, not runtime. No new art, full audit, APK/animation or DONE; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, accepted BASE 0/49, full scene QA 0/49, shared 13/22 DONE. Preserve prior failure keys; no repeat without changed inputs. [Raport](docs/wallpapers/audit/2026-11-27/p0-cumulus-fractional-sampling.json).


**Kontrola 2026-11-27T06:57:07Z — P0:** P0 release archive recovery: 2/2 newly uploaded QA ZIPs (104,386,085 B) exist in GitHub Releases; local Python SHA-256 and sizes match server digest, 2/2 CRC PASS, 68/68 archived PNG check_file PASS, 56/56 existing opaque native composites (1672x941). No new PNG, generation, production approval, full remote ZIP download, APK or animation. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49, shared 13/22 DONE. Existing failure keys preserved; lease released; schedule unchanged. [Raport](docs/wallpapers/audit/2026-11-27/p0-release-archive-recovery.json).

**Kontrola 2026-11-27T15:02:14Z — P0:** P0 Hiellego corrective master: inspected the selected Onet reference preview; retained right-side planting/left railing inventory and noted near root contact not fully visible in cropped preview. One imagegen invocation did not start; zero generations/PNG/composites/new DONE. Native Git DNS and full master download unavailable. Existing REWORK and dependent root/crown/DEPTH gates retained, no P2, no changed production assets. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE. Preserve HIELLEGO_BASE_EQUIPMENT_PLANTING_INVENTORY; record HIELLEGO_CORRECTIVE_IMAGEGEN_NOT_STARTED; resume only on changed generator/output access. Lease released; schedule unchanged. [Raport](docs/wallpapers/audit/2026-11-27/p0-hiellego-corrective-master-preflight.json).

**Aktualizacja 28.11.2026 — plan równoległy:** 610 ID, zależności, kontrakty i statusy bez zmian. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, pełne QA 0/49, shared 13/22 DONE. 56 formalnie gotowych: 31 BASE TODO, 18 BASE REWORK, 7 shared REWORK. Usunięto globalną bramkę produkcji BASE; odrębne tory art/export/QA i M0. Nowy read-only selektor przeszedł 12 lokalnych syntetycznych asercji; brak nowej grafiki, kompozytu, odbioru lub dowodu działania APK. Git DNS nadal nie działa. Zmieniono instrukcję repo; aktualizacja usługi harmonogramu wymaga potwierdzenia. [Raport](docs/wallpapers/audit/2026-11-28/parallel-production-replan.json).

**2026-11-28 — aktualizacja polityki:** Parallel production policy is on main; service update returned success with exact new prompt, same automation ID, enabled and hourly cadence unchanged. Independent get returned 404; worker execution not established. Product implementation/integration contracts and full 49-scene catalog added. All 610 tasks, dependencies, scene records and output contract unchanged; no new art, PNG, composites, DONE, full asset audit or APK. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, QA 0/49, shared 13/22. Native Git DNS still unavailable. No active lease. [Kontrakty implementacyjne](docs/IMPLEMENTATION-CONTRACT.md), [katalog](docs/wallpapers/CATALOG.md), [raport](docs/wallpapers/audit/2026-11-28/parallel-policy-service-sync.json).


**Uzupełnienie weryfikacji 28.11.2026:** niezależny odczyt usługi potwierdził pełną treść TASK-PROMPT.md (SHA-256 z pełnych bajtów przez Python hashlib), aktywność i niezmienioną częstotliwość. Zachowano poprzedni dowód błędu odczytu get; nie oznacza on już braku potwierdzenia konfiguracji. Nie potwierdzono jeszcze wykonania pracy graficznej z nową instrukcją. Bez zmiany liczników i zależności.
