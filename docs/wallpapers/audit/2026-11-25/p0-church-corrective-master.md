# P0 — Żyrardów, korekta BASE kościoła (2026-11-25)
Run wallpapers-20261125T0100Z-church-master; input bf7381b673e006a1da47b110482f5132baf9ecdc; lease cc390dbbd766951b691c904441ab486beb478dbf. Task zyrardow-kosciol:BASE, REF DONE. Hiellego remains REWORK; no crowns, DEPTH or P2 expansion.

## Reference and inventory
Actual frontal photo of 2024-09-29 by Madryczlawiek, CC BY-SA 4.0, viewed at 960x640: https://commons.wikimedia.org/wiki/File:Ko%C5%9Bci%C3%B3%C5%82_Matki_Bo%C5%BCej_Pocieszenia_w_%C5%BByrardowie_2024.jpg . Twin slender copper spires, stepped central gable, rose and three portals, side buildings of different profiles. Vegetation present (trees, shrubs and foreground planted beds); architecture present; fountain present, water visible in supplemental views, water surface in selected photo partly obscured; multi-head lamps present, no evidence of daylight emission. No source-photo pixels distributed. Approximate spire spacing / facade height: selected photo ~0.23; previous candidate ~0.46; first new candidate ~0.23. Not calibrated camera data.

## Actual sources and outputs (local, not production)
Native 1672x941 RGBA. Three old candidate BASE layers and cloud_cumulus.png recovered from existing archive; Python hashlib matched all four SHA-256 records at reserved HEAD: terrain_far 66054a24842b1209a836454be38647919b1038f0528d0d13dfa465aee31628a0; terrain_near 36ec6e0de67feb46e6f80049d95c7098212a70267fb5fbb614de8739b9685f82; architecture 83f48c2d04b0cf4b14f91b0cc39bcce2da9d2c96edf2b6ea87c1eaef00ccab99; cumulus 0b994611f553b51266f6d8a74bd95ce6f17cc3c50d9a6356fb416fa2c7a5e983. Old layers composed terrain_far -> terrain_near -> architecture. 3 baselines and 6 new native master composites: pale background plus real cloud, dark and white backgrounds. No resampling except contact sheet. Actual masters used as foreground, not an invented split or accepted occlusion map.

Two original ImageGen attempts, both rejected as production:
- v1 d14af050-8795-4832-82e2-9d93224d6e1f: original 1400386 B SHA-256 8df1e89b9d7127b1420e25b6849eb6be8be96424c67293262a2e43e20eb5570d; optimized 1359351 B edff2abc266e24197926b7cdc856a121cb6d8953bbfac7dace684d521c3d285f. Original neutral cutout with copper spires, stepped gable, dry fountain, plant beds and lamp housings; improvements in proportions and inventory, but sides unrealistically symmetrical, reference planting positions not confirmed, spires touch upper edge, broad masonry alpha <255.
- v2 9b96b950-6684-4494-afc3-157585feebe6: original 3238411 B SHA-256 0ad5455bd13b4513e5e5dd29ae477d4a26e50d425ac8866b2295ea5a9a84ed89; optimized 3191682 B f74b1779d5afb619fca48d45e6c9e23ec07e8bc85118f2cc61fca89669bc2fa7. Targeted edit for safe upper margin and solid alpha failed: embedded sky, clouds, seasonal trees, same cropped margin, directional light, alpha 1..253. No third generation. V1 is a useful local rejected source, v2 a rejected correction.

| Metric | Old actual BASE | v1 | v2 |
|---|---:|---:|---:|
| Transparent pixels | 879830 | 1020773 | 0 |
| Partial alpha pixels | 5763 | 551965 | 1573352 |
| Opaque pixels | 687759 | 614 | 0 |
| Nonzero top row pixels | 0 | 40 | 1672 |
| Completely clear top rows | 12 | 0 | 0 |
| Background-dependent near-opaque interior pixels (alpha >=240 eroded 5 px; dark vs white) | 0/653559 | 456347/456431 | 1325938/1325938 |
| Maximum interior RGB delta | 0 | 9 | 13 |

Core check_file from current audit_assets.py applied to 19 local PNGs (including source layers, master originals, optimized outputs, nine composites and two diagnostic strips): 19/19 no format errors. Not full repository audit, not semantic PASS. Lossless IDAT core verification saved 87764 B across masters; identical scanline bytes, other chunks, decoded RGBA. Local source bytes validated; no full native master remote upload/verification. The new master binaries, optimized variants and actual composites are retained in the run's local QA archive. Native Git clone cannot resolve host here; Git connector supports text/base64 but no direct local binary file upload; only small exact diagnostic exported below. Do not claim full master published.

## Durable diagnostic (candidate only)
assets/wallpapers/candidates/zyrardow-kosciol-master-review-v1/top-row-alpha-crop-fixture.png
270x3 RGBA, 256 B, SHA-256 28299a34b2b0d95be014aec88ca56326fc1205f837630eca271a840fa8f9a1b5 (Python hashlib on final local bytes). Exact source alpha at y=0, x=[700,970), rows old/v1/v2; RGB white; 500 transparent, 310 partial, 0 opaque, alpha 0..148. Not a runtime layer, not a scene. Full-width strip retained locally. Post-publication byte verification follows before lease release.

## Decision
BASE stays REWORK. New DONE 0, accepted BASE 0/49, full QA 0/49. ImageGen 2 used for actual visual tests, 2 rejected for production. Failure key KOSCIOL_FACADE_PROPORTIONS_AND_FORECOURT remains; additional KOSCIOL_MASTER_SKY_ALPHA_AND_TOP_MARGIN. Resume on a reference-consistent master with real alpha-zero sky, fully opaque solid masonry, safe spire margin and independently assigned forecourt/planting and water geometry; use changed artistic method or new verified source, not another identical prompt. Hiellego equipment/root discrepancy and shared native bytes/7 shared source defects remain. No renderer or animation test; no runtime packaging. Scope 610 tasks unchanged.
