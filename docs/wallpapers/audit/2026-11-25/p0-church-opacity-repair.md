# P0 — church master v1 solid-interior opacity repair

Date: 2026-11-25T02:05:00Z. Task `zyrardow-kosciol:BASE`, dependency REF DONE. Source HEAD 079c7032dadcf62633b1eff87dcff193c99621a5, lease 34e15378c838c0f6bc228b4c4cc30d45aee7fb0c. Previous run closed its lease, no recovery required. Hiellego reference/planting and shared strict native export conditions unchanged. Rather than repeat a generative prompt or failed transport, use the recovered exact 1,400,386-byte v1 original (SHA-256 8df1e89b9d7127b1420e25b6849eb6be8be96424c67293262a2e43e20eb5570d) and address the measured solid-masonry alpha defect from [previous report](p0-church-corrective-master.md). The previous 2024 reference review established planted beds, vegetation, fountain, architecture and lamps. No new reference or approved scene geometry claimed.

## Actual outputs

- [Native binary alpha correction mask](../../../../assets/wallpapers/candidates/zyrardow-kosciol-opacity-v1/solid-interior-correction-mask-indexed-fixture.png) — 1672 x 941, 1-bit indexed white palette with tRNS (actual alpha 0 or 255); 456431 opaque selected pixels, 1116921 transparent. Decoded RGBA exactly equal to full RGBA mask, no photographic palette reduction. 4543 B; SHA-256 6e0d20a988dfcc8dbbb0aaf270703cd08b96d3de0c88a37cc5ec49b58cd4c97f; Git blob 730596053bbf12593acec56e4690974bb27b13db. Published 1bf2bbc51c4d5e489b662e1271563dcff17ce37c; full bytes read back, decoded in Python, exact equality and hashlib SHA-256 confirmed.
- [Replay tool](../../../../scripts/wallpapers/apply_church_opacity_fixture.py) — requires exact source master and mask hashes; refuses other dimensions or overwriting output. Tested locally; output bytes exactly equal the corrected master SHA-256 52ac8f91b4b265f5764384ab723afcbf5a84bca4e1daa71b37f94c7b0ecfca6a, 1284201 B. Script text read back; local Python SHA-256 14e0e72b6d52e0d17aa276a1dee3e7178007866da80a0c7ca25b64d00706d627.
- Full corrected master, original, 9 actual composites (3 corrected, 3 original master and 3 older BASE composites), 1:1 belfry detail, contact sheet, source PNGs and QA JSON are in the local archive `DriveDeck-P0-church-opacity-QA.zip`, not runtime and not claimed to be in GitHub. All five local source bytes matched pinned SHA-256 (master, actual cloud and 3 old BASE layers).

## Method and measured results

Erode alpha >=240 for five iterations (cross-neighborhood), set only the interior selection to 255. Original RGB, zero-alpha support, all unselected alpha, canvas and geometry preserved. Compare white and dark backgrounds and day background with actual Cumulus. Existing BASE is only an explicitly rejected fixture.

| Measurement | Before | After |
|---|---:|---:|
| Background-dependent pixels in selected core | 456347 | 0 |
| Maximum core RGB difference across dark/white composite | 9 | 0 |
| Pixels with nonzero alpha at top row | 40 | 40 |
| Clear top rows | 0 | 0 |

Changed alpha 456431; changed RGB 0; changes to zero-alpha footprint 0; changes outside mask in all three before/after composites 0. Day/dark/white changes 389400/369260/451266 pixels. 19 local PNG checks using the repository audit_assets.check_file implementation (archived exact function), including actual remote PNG and replay output, passed. Lossless IDAT optimization 858 B saved; no full-repository audit because no complete checkout. The indexed mask is 4543 B rather than the 12716 B RGBA equivalent, with decoded RGBA identity.

## Visual and semantic disposition

Viewed complete 9-frame sheet and native belfry detail on dark/white. Actual belfry openings remain open; no gross color or registration change, slight solid-masonry contrast improvement. No claim that remaining partial alpha along edges is correct. Top margin still fails (40 top-row pixels). Forecourt geometry and individual vegetation/water/lighting ownership not fully accepted, and full corrected master not durably transferred. Do not crop/scale/repaint the current source to hide the missing margin; do not create DEPTH/TRUNKS/crowns from it. Known defect is REWORK, not DONE.

Failure key `KOSCIOL_MASTER_TOP_MARGIN_AND_FORECOURT_GEOMETRY`. Do not repeat interior alpha repair on this master; the known top margin is still unacceptable. Resume church BASE only with a new reference-consistent master with safe margin and documented fixed forecourt/planting/water separation, plus viable complete binary transfer. Switch to another independent P0 task rather than repeat unchanged Hiellego/shared or church blockers. Hiellego `HIELLEGO_BASE_EQUIPMENT_PLANTING_INVENTORY`, shared `SHARED_NATIVE_FULL_BYTES_UNAVAILABLE` and seven REWORK shared source prerequisites remain. No repeated clipping, alpha, or unchanged transport attempts. No image generation, no new production PNG, no production DONE or APK/animation test. 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO; REF 49/49, BASE 0/49, full QA 0/49; shared PREVIEW REVIEW, QA TODO. Scope remains 610 records.
