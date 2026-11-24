# P0 shared splash atlas native fixture QA

Run: wallpapers-20261124T0903Z-shared-native-transport. Input HEAD: a90e02345a1b3199e5c188526dd1d057aee7c92b. Lease HEAD: e331f6f8e13e93118da81c8917ea8f261c72b73d.

Task: shared:PREVIEW (REVIEW retained). shared:SPLASH standalone asset unchanged; shared:QA remains TODO. Both scene BASE tasks remain REWORK. No production promotion.

## Actual source and extraction

Source: assets/wallpapers/shared/splash_particles.png; 923506 bytes; recorded SHA-256 3d310d2c40ec842691f3860b4ecfb34edb26726661d5e64a9fd0d21d8a672f01; connector blob 6c3697cfdec880bb4e9f75ae6cdff99534230fd1. Full PNG decoded in connector-side JS: all chunk CRCs and zlib Adler-32 PASS; 1280x720 indexed8, RGB 225/237/250, tRNS[index]=index, all rows filter 0. 32/32 nonempty cells, zero cell-border alpha pixels, 21816 visible pixels, maximum alpha 217; agrees with source metadata. The complete source byte stream could not be transferred to Python; its recorded SHA-256 was not independently rehashed in this run. Source is the existing documented procedural atlas, not an Imagegen result.

Three complete 160x180 cells transferred as lossless sparse alpha runs; Python CRC32 matches connector re-extraction (3/3). Source rectangles x,y,w,h and CRCs: 1 [0,0,160,180] 8df6eaf7; 10 [160,180,160,180] 320d6e08; 22 [800,360,160,180] 101a81d8. Visible counts 709/614/544; alpha maxima 187/178/168. Full-cell RGBA export preserves transparent RGB too. Repacked output cells in the same order, no scale or artistic modification.

Candidate: assets/wallpapers/candidates/shared-preview-splash-v1/splash-three-cells-fixture.png; 480x180 RGBA8, 4227 bytes, SHA-256 0b57e0444b13f17d70c5f8022b311557376088c21ebc6b463b2f6b19152b9d9e (Python hashlib); Git blob bfdc8a48d02dc7c69e9f68dc378673f91b1e0979. Alpha range 0..187; 84533 transparent and 1867 partial-alpha pixels. Lossless optimization core returned identical file, 0 bytes saved, same scanlines and RGBA. Candidate only; not runtime.

## Actual scene compositions

Six local optimized layers from the prior lossless archive verified by Python hashlib against that export; original SHA-256 records match current BACKLOG. Masters unavailable: Krakow 58fc2ef54e43af0fff6a135c1455a28bdf726a2a4be66b8b1fc163c7c9d680ab; Gdansk as recorded in previous lossless report. Each BASE independently recomposed from terrain_far, terrain_near, architecture on a flat diagnostic sky. No flattened preview as BASE. Sprite visible bounds cropped then downscaled with Lanczos. Contact uses actual terrain union in Krakow and exposed-water fixture mask in Gdansk; architecture alpha checked and used as exclusion, not represented as a depth map. Three contacts per scene: Krakow (380,826),(790,866),(1250,913); Gdansk (380,805),(790,855),(1250,913). Widths 15,23,35 px; all six contact surface alpha 255, architecture alpha 0; zero architecture overlap in these placements. No test of occlusion between near/far objects and no approved wetness mask. Changed pixels 366 Krakow, 406 Gdansk. At native viewing scale impacts on light pavement are very faint; water contrast better but still subtle. Scale and intensity not production accepted; need correct master, actual wetness/depth and representative display assessment. Static fixtures, not tested animation.

Local outputs (SHA-256 from hashlib):
- Krakow overlay 79aee28031c167411b05397cd2c5d585f1e7c70e2a4abeefaf26a46d08358226; composite 40f186f783d7f2bc75e9620c8f3562580a171c80000d15f7c6f2500f9b5d36c8.
- Gdansk overlay 0b1cd345f3dd2ee99be486c73534fb246e1d009fa937075e3f90ced3225948f9; composite 65f0398e69dd259b57c51cb86f1ff39b88a9fb8ddd92dbad21f5042c53d5ca2c.
- Contact JPG ccee355421ca257c90c390808ccfa1be1ec351c18d97fa975aa82a25c212b8bf.

Local checks: 6 input layers and 7 generated PNGs through locally recovered audit_assets.check_file excerpt: no errors. Full audit_assets.py and full shared PREVIEW not run (missing complete local checkout and all 20 PNG). Six diagnostic scene PNG (two BASE, two overlay, two actual composites) and JPG local only, separate from runtime. New shared fixture PNG is the only new binary published. No new realistic art, no Imagegen calls used/rejected, no new DONE, no accepted BASE/full QA. Scope 610 unchanged.

Failure key SHARED_NATIVE_FULL_BYTES_UNAVAILABLE: direct clone DNS failed; large sky_day, moon_disc, Hiellego architecture and base_reference returned empty base64; Git blob raw binary rejected as UTF-8. Existing runner zero-steps failure retained in history, not retried. Partial atlas decoding is new evidence, not a resolution of full transport. Resume with complete native master/20 shared sources available locally, then full script audit and real shared previews. Hiellego planting/occlusion/roots defects remain; no crowns. Lease released on final non-force main publication.
