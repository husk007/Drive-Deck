# P0 native periodic fog repair — candidate QA

Run `wallpapers-20261124T1201Z-periodic-fog-repair`, 2026-11-24T12:05:09Z. Source lease HEAD `338ad26eca4163278b06bd5ca975f9be29b901fe`. Phase P0; Hiellego BASE/DEPTH/TRUNKS still require new reference and usable master; do not generate crowns. Shared PREVIEW depends on both fog tasks, so repair their horizontal-repeat contract first. No scope additions.

## Native candidate export

New native procedural periodic reconstruction of existing procedural fog; measured row-mean alpha every 8 pixels from complete connector-decoded originals, linear vertical interpolation and 8 cyclic smoothstep knots for vertical displacement and density; no imagegen, no source pixel identity claimed. Indexed palette intentional from original procedural style; real alpha. Sub filter + fixed Huffman compression.

Original full PNG scanlines decoded in connector, Adler-32 checked; source hashes from preceding full-byte review and source blob IDs checked. Local full original fog bytes not available. Python and JS independently reconstructed the same candidate PNG bytes; candidate hashes below calculated using Python hashlib. Original canonical fog remains unchanged, no runtime promotion.

| Candidate | Dimensions | Bytes | Alpha max | Active rows / both edges | Max edge alpha difference | Median seam gap | SHA-256 |
|---|---|---:|---:|---:|---:|---:|---|
| [fog_far](../../../../assets/wallpapers/candidates/shared-fog-periodic-v1/fog_far-periodic-v1.png) | 1280×720 | 29201 | 15 | 230/225 | 0 | 0 px | 7c93b9247348a6916ad69c3c4ea575b7069c1cca320c275f4b5fe16a672baa07 |
| [fog_near](../../../../assets/wallpapers/candidates/shared-fog-periodic-v1/fog_near-periodic-v1.png) | 1280×720 | 54067 | 23 | 405/360 | 0 | 0 px | 8dbaed97a8bcde960c9a28325bc599faff96449cff6baae5c85e409a20a147e8 |

Former gap min 152/275 px; new gap min and median 0 px, no edge alpha step in any row. Interior adjacent alpha delta max 1. Vertical displacement/density profiles intentionally cyclic. New texture alpha maxima 15/23 vs original 39/37. Full native texture has 279653/485503 nontransparent pixels. The regular ribbon pattern and very subtle visible effect do not yet meet desired artistic appearance; no DONE. Contact sheet visually inspected; repeat strips amplify alpha fivefold only for diagnostic visibility. No new imagegen used or rejected.

Lossless optimization using repository optimize function: 29201 -> 11347 bytes and 54067 -> 19782 bytes; all scanlines, decoded RGBA and non-IDAT chunks identical, saving 52139 B in local optimized alternatives. Published candidates use portable fixed-Huffman compressed encoding reproduced independently across runtimes because direct binary transfer is unavailable; optimized local copies not published. This is not a claim of lossless equivalence to old fog, whose pixels differ.

## Real BASE composites (local fixture package)

Six original candidate BASE layers of Warszawa PKiN and Zyrardow kosciol recovered from archive and matched current BACKLOG SHA-256 with Python hashlib. Native scenes 1672×941. Compositing: solid diagnostic background, actual far terrain, actual newly exported far fog (scaled from 1280×720), architecture, near terrain, actual new near fog. No approved DEPTH or local planting masks; test is material-order only. Two offsets 0 and 640 native fog pixels for each scene; no animation claimed.

| Local composite | SHA-256 (hashlib) | Opaque pixels tested | Far fog leakage |
|---|---|---:|---:|
| zyrardow-kosciol-fog-0-fixture.png | 79d74e6a2480afc3561497c6bf89ab881eabaad26d55b770b7939af56d34b720 | 618935 | 0 |
| zyrardow-kosciol-fog-640-fixture.png | 3d06b22ff37474e864c0c61358f452048ce7d095e237225d83a8957fabb28499 | 618935 | 0 |
| warszawa-pkin-fog-0-fixture.png | b24a021b40c1491a58f06de155d9a9228296e817bae70d8f7bc515d5fe000823 | 605573 | 0 |
| warszawa-pkin-fog-640-fixture.png | 320dabd6e265ee26dc1e2a62b7e64423dae9fe82547ca14696e5b4dca45488eb | 605573 | 0 |

18/18 file checks using repository audit_assets.check_file function excerpt (6 source BASE, 2 native candidates, 2 optimized candidates, 8 diagnostic PNG including two baselines and two repeat strips). Full repo audit unavailable (DNS checkout, missing full source PNG transfer). Local package includes exact source BASE bytes, PNGs, profiles, reproducible Python code, measurements and contact sheet. Only candidate PNGs and their reproducibility metadata published in repo.

## State

P0 fog: two new native 1280x720 periodic candidate PNGs; boundary alpha delta 0 and median repeat gap 0 for both, 4 real BASE fixture composites at two offsets, 18/18 file checks. Visual weakness (regular ribbons, low intensity), keep both tasks REWORK; no production promotion. 67 DONE / 1 REVIEW / 19 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. shared:PREVIEW remains REVIEW, shared:QA TODO; new failure_key FOG_PERIODIC_STYLE_INTENSITY_REVIEW with concrete resumption criteria. Hiellego equipment/planting and native source transport blockers unchanged. No new production files, no APK or animation test. Scheduler remains enabled. Lease released with final atomic commit, no force.
