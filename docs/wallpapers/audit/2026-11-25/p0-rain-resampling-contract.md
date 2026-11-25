# P0 — Static rain resampling contract QA

Run wallpapers-20261125T1505Z-resampling-contract; source main `933b536360407c155a2e92ac5e79e8bef6952ba6`; lease `04173beeb65d591bccf75e7a40dfe16a4c8dec2e`. All material is fixture-only, not runtime. No new generation, no production approval.

## Method and inputs

Recovered exact final fine/heavy RGBA tiles and the six existing church/PKiN BASE PNGs from DriveDeck-P0-artistic-rain-QA.zip (SHA-256 `0231628f710a35d759bbaf0675b76e13520ab48127823abc0716afdb1382eecc`). BASE input hashes match current BACKLOG, tiles match archived recorded hashes. Original RGB ImageGen master 1672x941, 503758 bytes, SHA-256 `19e0988f9bc2dade8f415789b72e7228c95b0f615b88ecfcc0ac8647d4493c9c`; generation d0ccb512-8573-49c0-bff4-9decb8d5d5bd. Fine SHA-256 `d794deeed150ced091839a05ee5112e6842f3c8368732f3dfced77e75a0031ff`, heavy `937199d674b6a4d316c3eb7caee6b1e7cb6d535176c59db748f43feb3fffb272`. Original native canvases preserved. No new layer textures. Test backgrounds are solid QA colors, not actual sky/night lighting. Native source-over and Pillow BOX area resampling at 836x470 and 418x235 (two scenes, two weather tiles, day/night, front/behind, two target sizes). Compare incremental RGB rain contribution relative to matched no-rain baseline for each pipeline to cancel BASE-only differences. All-BASE ordering is only a material-order approximation, not semantic DEPTH. The separately filtered pipeline is not equivalent to native composition then scaling. Count pixel occurrences across test cases, not unique world pixels.

## Measured result

P0 rain resampling: 32 cases on two real rejected BASE fixtures; 68 local diagnostic PNGs (4 native, 64 scaled); 8/8 archived input PNG hash/check matches plus master hash; 76/76 local check_file PASS; 67,013 B lossless IDAT savings. Separate layer filtering versus native-first BOX: 27/32 cases with incremental rain difference >=3, 1,473 affected pixel occurrences, max 15/255, 151 newly visible occurrences in behind-BASE fixture. Fine daytime visibility at 418x235: 725/196,460 pixel occurrences >=3 (two scenes). Native transfer remains unavailable; no approved depth, runtime, animation or new DONE. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, scene QA 0/49, shared 13/22 DONE, PREVIEW REVIEW, QA TODO.

| Placement / rain | Size | Native-first pixels >=3 | Incremental difference >=3 | Maximum delta | Newly visible >=3 |
|---|---|---:|---:|---:|---:|
| behind fine | 836x470 | 18969 | 50 | 12 | 26 |
| behind fine | 418x235 | 5262 | 29 | 7 | 15 |
| behind heavy | 836x470 | 56214 | 110 | 15 | 58 |
| behind heavy | 418x235 | 15753 | 101 | 14 | 52 |
| front fine | 836x470 | 37519 | 159 | 9 | 0 |
| front fine | 418x235 | 10624 | 73 | 6 | 0 |
| front heavy | 836x470 | 103238 | 550 | 9 | 0 |
| front heavy | 418x235 | 29879 | 401 | 10 | 0 |

Visual inspection of the actual contact sheet: fine rain is barely visible on light background, heavy rain clear against dark background; adjacent methods look nearly identical at this overview size. Quantitative differences do not prove a physical leakage defect because no approved local occlusion masks exist. Do not confuse static fixture with Android rendering or animation. Use native-first as a diagnostic reference, compare actual renderer with measured device geometry later; do not impose this CPU rendering method on app without performance evidence.

## Files and QA

Local archive DriveDeck-P0-rain-resampling-QA.zip (28,772,348 bytes, SHA-256 `d14f1fda9667a32dbd9967ffb8f3ae903327c2327425d1fcf5b09ff998be01d4`) contains exact source master, source layers, script, 68 PNG composites, contact sheet and full JSON checks. Local run.py SHA-256 `6c48747b6bbe4cf8919798da9431ed5bfd040c52d1c1a00f8a8d46610c61a2de`; report.json SHA-256 `a9cebdce7669671f8bb417a840208bb19c49f92c3434457cf99d4978c4bba6ed`; contact.jpg SHA-256 `92f368fea7cd1ff096e2c97fca49736a20939db4bb8a13237404d1ded2f43d20`. Archived audit_assets.py check_file excerpt and optimizer core used, current repository code inspected; not a full audit of checkout. All optimized PNGs exact decoded RGBA/scanline/non-IDAT parity; final SHA-256 from hashlib. No remote new PNG or full binary readback. Direct git ls-remote failed DNS; previous transfer gate explicitly says not to repeat crop or bundle attempt. Preserve existing failure keys. REWORK for both rain tasks. No changes to scope or schedule.
