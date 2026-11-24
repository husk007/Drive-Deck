# P0 — native precipitation atlas extraction

Run wallpapers-20261124T1301Z-precipitation-atlas, 2026-11-24T13:05:00Z; input lease HEAD a6d17bc831bbce2458a8981948e6556f97bee2fc. P0 independent shared material QA. Hiellego requires corrected master and planting evidence; fog style repair and full checkout remain blocked by prior conditions. No crown or new scope.

## Contract issue and native source scan

OUTPUT-CONTRACTS requires atlases of falling snowflakes and hail distinct from snowflakes/rain. The actual canonical sources are 1280x720 full-frame procedural overlays. Snow metadata says particle_count 1046 and repeatable=false, without cells; hail metadata explicitly has cells: []. Both moved DONE -> REWORK, canonical bytes preserved. A connected component is not proof of a single physical particle.

| Source | Nonzero alpha pixels | Alpha max | 8-connected components | Edge touching | Isolated eligible | Extracted |
|---|---:|---:|---:|---:|---:|---:|
| snow_particles.png | 50397 | 140 | 928 | 18 | 715 | 8 |
| hail_particles.png | 40207 | 220 | 666 | 0 | 543 | 6 |

Actual native indexed8+tRNS source decoded at 1280x720; zlib Adler32 verified; 8-connected nonzero-alpha components, isolated by 2px clearance, select exact RGBA samples (visible pixels), pack at 1:1 into 24x24 cells; RGB under zero alpha normalized to zero; procedural source, no Imagegen. No scaling of sprites. Full source bytes read and decoded in connector; original Git blob IDs match BACKLOG; source SHA-256 recorded from BACKLOG, not independently recalculated this run. Six archived native BASE layers matched current SHA-256 using Python hashlib. No full checkout (DNS failure).

## Candidate output

- [snow-atlas-fixture.png](../../../../assets/wallpapers/candidates/shared-precipitation-atlas-v1/snow-atlas-fixture.png): 96x48, 974 B, alpha 0..116, 489 nontransparent pixels, SHA-256 (Python hashlib) a00715b012c7505642a857c8511e185693dd8e2bf1b9ac453f0e3a706dca58c2.
- [hail-atlas-fixture.png](../../../../assets/wallpapers/candidates/shared-precipitation-atlas-v1/hail-atlas-fixture.png): 72x48, 744 B, alpha 0..220, 267 nontransparent pixels, SHA-256 (Python hashlib) 1eb16ecdbb2c811379e98a62955bebae74b1b8299611af8a04d57bb9c0ce7d07.

Cell source bounding boxes and atlas rectangles in [atlas metadata](../../../../assets/wallpapers/candidates/shared-precipitation-atlas-v1/atlas_metadata.json). All 14 cells have fully transparent borders. Source sprites retained at native pixel size; compact atlas is intentionally not a 1280x720 overlay. Lossless IDAT trial saved 3 bytes for snow, 0 for hail; decoded RGBA unchanged. No artificial particle painting. Candidate not runtime.

## Actual composites (local fixtures)

Each composite 1672x941, source terrain far on solid navy diagnostic background, 240 back particles, actual architecture and near terrain, 360 front particles; fixed seed 1201; no animation. Existing rejected BASEs and material-order occlusion are not approved local DEPTH. Back leakage test compares baseline and back-only composition at fully opaque architecture/near terrain where back alpha nonzero.

| Scene | Type | Opaque test pixels | Leaks | Changed pixels vs BASE | SHA-256 |
|---|---|---:|---:|---:|---|
| warszawa-pkin | snow | 5722 | 0 | 31260 | b2a3745d862963baae0d97eed7fd41e30e291a73e10cd73f51b0068ee2ccecf9 |
| warszawa-pkin | hail | 3909 | 0 | 21781 | 05f7bf988a25fca9b71c33a40d56cc5722e3296a956eb2ca08af88f0734b349a |
| zyrardow-kosciol | snow | 5299 | 0 | 31699 | 6172a0a5d314a77720b7abd859b32642167b426427f9da784f0ec7d8fee4433d |
| zyrardow-kosciol | hail | 4354 | 0 | 21321 | adab9799642e0fa305bb5192af863f20e74c8bd37776123a9ddaca45e7eb6927 |

Visual inspection of contact sheet and 5x source-cell diagnostic: snow is soft fuzzy dots, hail brighter compact cores with tails. On reduced scene previews the differences are subtle, and several hail tails resemble drops. Need stronger visual distinction before approval. 24/24 local check_file checks from audit_assets.py excerpt; full repo audit unavailable. No tested animation, no BASE promotion.

## State

P0: SNOW_FALL/HAIL original overlays fail atlas contract (missing cell metadata); both DONE -> REWORK. 928/666 native connected components, 8+6 exact isolated sprites exported as two candidate PNGs with cell metadata, 4 actual BASE composites, 19,284 covered back-particle pixels, 0 leaks, 24/24 local file checks. Distinction remains weak at screen scale. 65 DONE / 1 REVIEW / 21 REWORK / 523 TODO, 610 total; REF 49/49, BASE 0/49, QA 0/49. Imagegen 0/0, new DONE 0. shared PREVIEW remains REVIEW (blocked by fog and precipitation dependencies), shared QA TODO. Failure key PRECIPITATION_OVERLAY_NOT_ATLAS_CONTRACT; resumption conditions in BACKLOG. Lease released; no force.
