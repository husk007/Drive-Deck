# P0 shared rain: native repeat contract and vertical seam repair trials

2026-11-24. Source commit: `2b61a0ad8babf70d71414ebb66ef9943fbdfeae7`. Tasks: `shared:RAIN_FINE`, `shared:RAIN_HEAVY`. P0 only. Hiellego BASE/DEPTH/TRUNKS and shared fog remain blocked by their recorded input/visual conditions; no crowns generated. Shared PREVIEW/QA not closed.

Both original PNG streams were fully decoded in the GitHub connector: 1280x720 indexed8+tRNS, 923506 bytes each. Independent JS SHA-256 matches BACKLOG: fine `613161339e2507705adce90c73d9c59dac478ce4ed8f15ec4c9c95cb647b5bde`, heavy `37bd2a34de40b5864b0a99d293bb9aa8c39d8cfbe1c1f51541524c369f70c729`. Full source bytes could not be mounted locally (GitHub DNS unavailable); local Python hashlib verified exact raw RGBA for five 48x32 crops transferred from the complete native decoded streams, not reconstructed from thumbnails. Source/master paths: `assets/wallpapers/shared/rain_fine.png`, `rain_heavy.png`; source metadata explicitly says `repeatable:false`/`tileable:false`, contrary to OUTPUT-CONTRACTS SHARED repeatable-rain requirement. Prior procedural art origin retained.

## Native alpha measurements (0..255)

| Material | Original vertical seam mean absolute adjacent-row difference | Interior median | Interior P95 | Interior max | Horizontal seam / interior P95 |
|---|---:|---:|---:|---:|---:|
| Fine | 0.521875 | 0.393750 | 0.518750 | 0.706250 | 1.256944 / 2.500000 |
| Heavy | 33.945313 | 2.140625 | 2.560938 | 2.866406 | 21.337500 / 27.331944 |

Nonzero alpha: fine 57439, heavy 226663. At the heavy vertical join 505 of 1280 columns switch between zero and nonzero alpha. Fine is close to natural interior variation; not evidence of a severe visible seam. Both declarations still require correct repeat validation, not merely metadata edits.

## Two targeted trials

Deterministic premultiplied RGB/alpha blend with actual vertically shifted interior strip: replace central four rows on each side of join, smoothstep transition to zero weight at distance 15. Preserve canvas and all other pixels. Full native alpha-only evaluations in connector (not complete exported PNG):

| Trial | Donor shift | Vertical seam MAE | Interior max MAE | Mean alpha | Changed alpha pixels |
|---|---:|---:|---:|---:|---:|
| Fine v1 | 360 | 0.174219 | 0.706250 | 1.013863 | 3475 |
| Heavy v1 | 360 | 1.834375 | 4.665625 | 16.849602 | 15830 |
| Heavy v2 | 496 | 2.231250 | 4.389844 | 16.877538 | 15918 |

Heavy v2 donor chosen deterministically among shifts 32..688 step 4, seam <=2.56, selected crop central occupancy >=24%, alpha mean >=15, minimizing maximum band adjacent-row difference + quarter absolute band mean change. Local crop (x=1232..1279, rows 704..719 then 0..15) central occupancy original 44.27%, v1 0%, v2 43.23%. Original local join MAE 75.0625. Fine crop x=704..751. Donor v1 rows 344..375; heavy v2 rows 480..511. Five exact raw RGBA hashes verified in Python. No rescaling of source pixels. Actual local fixtures: two BASE scenes (Warsaw PKiN and Zyrardow church, six sources recovered from earlier archive with current BACKLOG SHA-256 parity), 1672x941, terrain_far -> terrain_near -> architecture, foreground crop at (810,375). No claim of semantic DEPTH or full weather overlay. Ten native BASE-sized compositions with localized test patches, eight original/donor/repaired crop PNGs, one contact PNG. 25/25 local audit_assets.py check_file checks, one synthetic preservation/registration regression. optimize_png_idat.optimize trial on both published PNGs retained identical bytes (0 savings). Visual contact viewed at 3x: v1 removes abrupt join but produces clear gap; v2 restores streak activity across join yet feathered duplicate/softened streaks remain. Fine v1 removes a continuous thin streak, not a useful visual improvement. Neither production rain asset accepted. No animation tested.

## Durable candidate diagnostics (not runtime)

- `assets/wallpapers/candidates/shared-rain-repeat-v1/rain-vertical-seam-native-patches-fixture.png`, 96x64 RGBA, 3571 bytes, SHA-256 `6df3646e6ef61787c1f3972febef91e19f90f744d9ac1751d7c9270e8e7f8e8a`, alpha 0..255; fine/heavy rows, before/v1 columns.
- `assets/wallpapers/candidates/shared-rain-repeat-v1/rain_heavy-repair2-patch-fixture.png`, 48x32 RGBA, 2169 bytes, SHA-256 `db4a94fd768153ed4c687c42e705060fdc7f0848be1f99513e4376544ae9dc1c`, alpha 0..255. Local hashlib from final PNGs; remote bytes must match after publication.
- `scripts/wallpapers/repair_rain_repeat.py`: guarded candidate-only native exporter, tested on exact samples and synthetic input; complete native source execution in Python still outstanding.

Both tasks DONE -> REWORK; new failure_key RAIN_REPEAT_CONTRACT_AND_STREAK_CONTINUITY. Resume when complete native sources can be mounted and tested with real full-scene repeats in both axes, preferably a better edge-continuous source preserving streak direction and density; do not repeat shift 360/496 unchanged. Preserve original production paths and history, no runtime promotion. Shared PREVIEW remains REVIEW, QA TODO. 63 DONE / 1 REVIEW / 26 REWORK / 520 TODO, 610 total; REF 49/49, accepted BASE 0/49, full scene QA 0/49. Imagegen used/rejected 0/0; new DONE 0; new production PNG 0. Full audit of all required outputs not executed.
