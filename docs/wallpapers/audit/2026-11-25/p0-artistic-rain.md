# P0 — artistic rain source and two-axis repeat QA

2026-11-25. Run wallpapers-20261125T0401Z-rain-art-source. Input commit bb4641def2b928a29ef5d8224308634c2c0c4f55; lease 5b6ad6375ee41da1b52b4d8b4159f793df7e9973. Tasks shared:RAIN_FINE and shared:RAIN_HEAVY. Both remain REWORK. No production promotion.

## Source and method

New ImageGen original d0ccb512-8573-49c0-bff4-9decb8d5d5bd, master.png RGB 1672x941, 503758 bytes, SHA-256 19e0988f9bc2dade8f415789b72e7228c95b0f615b88ecfcc0ac8647d4493c9c. Isolated diagonal rain on black; no scene, weather API or painted wet surface. From 138 luminance>5 connected components, select 66 isolated source streaks (shape, area, peak and border checks). Source luminance minus 5 becomes straight alpha; neutral RGB (209,222,236), zero RGB outside alpha. Native streak geometry is preserved, no synthetic line drawing, resizing or donor-strip seam blending. Seeded periodic placement uses maximum opacity on overlap to avoid saturation. Exact geometry repeated by modulo addressing, independently checked against clipped 3x3 copies of each source sprite.

| Texture | Trial | Placements | Pool | Alpha min..max | Nonzero pixels | Mean alpha | X/Y crossings | Bytes |
|---|---|---:|---:|---|---:|---:|---|---:|
| fine | v1 | 420 | 30 | 0..78 | 42261 | 0.221708 | 3/15 | 92924 |
| fine | v2 | 560 | 30 | 0..132 | 57835 | 0.481714 | 5/16 | 131399 |
| heavy | v1=v2 | 780 | 60 | 0..129 | 147091 | 1.623651 | 5/41 | 259445 |

All repeat comparisons exact: zero alpha pixel differences in independent 3x3 composition. Fine v2 is one targeted density/opacity adjustment because v1 was barely visible in daytime. Heavy unchanged. Fine v2 has a few peaks above heavy maximum; overall mean and coverage distinguish the two. Final hashes: fine d794deeed150ced091839a05ee5112e6842f3c8368732f3dfced77e75a0031ff; heavy 937199d674b6a4d316c3eb7caee6b1e7cb6d535176c59db748f43feb3fffb272. Fine v1 bc64bf6d099cc9878eca45b520e1557786fa8e9027a15e53d6d6483af70acbde.

## Actual scene fixture QA

Use six native BASE inputs from field-batch-v1 church and PKiN, recovered in prior QA archive; all six match stored SHA-256 and dimensions. Compose far ground, background rain, architecture/near terrain, independent foreground rain, on dark and pale diagnostic backgrounds; two offsets per effect. These are material-order fixtures, not verified DEPTH or production night lighting. Across both trials 40 rendered outputs (32 effect composites and 8 baselines, some identical between trials), 62 local check_file passes (31 per trial, including six repeated source checks), 1203332 opaque foreground/back-rain test occurrences, zero differences behind fully opaque foreground. Lossless IDAT savings 69215 bytes across trials (duplicate heavy files counted separately). Inspected contact sheets and recentered seams: soft streaks look more natural and intense rain clearly distinguished at night; daytime fine v2 remains subtle, and heavy rain remains somewhat long/stylized. No obvious fixed strip seam in reviewed sheets. Real local occluders, approved BASE, actual day/night tint and screen-scale test still missing. No animation or APK tested.

Local archive DriveDeck-P0-artistic-rain-QA.zip contains full source, both trials, manifest, six source layers, composite sheets, exact output hashes, code and check results. Replay script export_artistic_rain_fixture.py reproduced both v2 final byte hashes locally (Pillow 12.3.0, scipy 1.17.0, numpy 2.3.5, zlib 1.3.1). Local audit_assets.check_file core and optimize_png_idat.optimize core used; no full repo audit because checkout unavailable.

Published native 9x28 diagnostic crop from component 78, source rect [1118,481,9,28], RGBA, alpha 0..41, 266 bytes, SHA-256 1d23f2c9f857e075ed3d9284dc2f4098c53bf8a4f035783cbe183320ad07056d. Crop is not a full texture or runtime asset. Full binary transfer remains unavailable; no claim of full remote tile verification.

Failure key ARTISTIC_RAIN_NEEDS_FULL_BINARY_AND_APPROVED_DEPTH. Resume on full native binary transfer and approved scene/depth, then assess fine day readability and peak opacity at screen scale; no repeat of identical donor-strip repair or this same sprite export. Keep Hiellego planting gate and rejected church master separate; no root/crown or P2 work. Shared PREVIEW REVIEW, QA TODO, 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; accepted BASE 0/49, full QA 0/49. Generation 1 used, 0 rejected, 0 production accepted. Integration not performed.
