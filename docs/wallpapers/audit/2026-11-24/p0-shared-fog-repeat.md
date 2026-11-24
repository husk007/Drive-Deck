# P0 shared fog: horizontal repeat contract review

Run `wallpapers-20261124T1101Z-fog-repeat-native`, 2026-11-24 UTC. Source HEAD `52911bede860c3174f2ef909e28b3e48f70bc3a7` (lease commit; same asset bytes as ab4d5fc). Scope: `shared:PREVIEW`, `shared:FOG_FAR`, `shared:FOG_NEAR`; no new production graphics, no new imagegen calls, no application integration.

## New evidence

`OUTPUT-CONTRACTS.json` requires horizontally repeatable near and far fog. Both existing metadata files explicitly say `tileable: false`. The original materials are procedural indexed8+tRNS masters (not imagegen pixels), 1280x720. Both complete PNG byte streams (923506 B each) were fetched through the GitHub connector and independently SHA-256 checked in JS against BACKLOG. The stored DEFLATE scanlines were decoded in full: 720 filter-zero rows, Adler-32 verified, palette and tRNS read, alpha equals index. Full local binary transfer remains unavailable; do not claim Python audit of the two original PNG files.

| Asset | Actual SHA-256 (full connector bytes) | Nonzero alpha pixels | Max alpha | Active rows | Min horizontal repeat blank gap | Peak row / gap |
|---|---|---:|---:|---:|---:|---|
| fog_far | c667b71253dca70fadfe92b5bb365a3b855f168dbba6594bb2f58902767f3030 | 221131 | 39 | 236 | 152 px | 454 / 163 px |
| fog_near | 45836998881f7e6dda284f7464599ccbe54612b796bbc8e967fbb86afa958c98 | 316292 | 37 | 402 | 275 px | 566 / 276 px |

For each nonempty native row, repeat gap = first nonzero x + (1279 - last nonzero x). This measures the uninterrupted transparent band across the boundary of two adjacent copies, not a hard RGB/alpha discontinuity. Both outer borders have zero nonzero alpha pixels. Despite smooth transparent edges, the repeated pattern has substantial empty stripes and visibly isolated banks. The intended continuous horizontal-repeat contract is unmet. Both fog stages reopen to REWORK; preserve their original artifacts and prior technical QA. Failure key `FOG_HORIZONTAL_REPEAT_CONTRACT_GAP`. Resume with a genuinely horizontally repeatable fog master or an approved evidence-based change to the contract; check actual adjacent copies and two scene composites at native scale. Do not silently waive repeatability.

## Actual-pixel diagnostics

Transferred exact 80x45 RGBA samples (pixel centers x=8+16*i, y=8+16*j) without palette approximation. Python hashlib SHA-256 of raw RGBA samples independently matches connector-side samples: far `1ec92affdf024f2a0164d002270b61e6ebb5885d7c0b927deb01ea565a211835`, near `052f244b12144aaf383e730986e2cb864e6efbc4065c125bf86b91dcc0f2a514`. The 160x90 candidate repeats each sample horizontally, far above near. No opacity amplification in the candidate PNG; the local contact sheet amplifies alpha only for visibility.

Candidate `assets/wallpapers/candidates/shared-preview-fog-v1/fog-repeat-sampled-fixture.png`: 2100 B, 160x90 RGBA8, alpha 0..36, transparent 10204 px, partial 4196 px, SHA-256 (Python hashlib) `0cc69c7ff54f89342db2f93fd3ff69111fd073ae2bba0b435106b32c0b92d9a4`, Git blob `ea85165c818e5a5f6f8efefdd2005bf187781337`. IDAT optimization trial saved 0 B; decoded RGBA unchanged. This is sampled QA only, not a native fog master or runtime asset.

Six existing candidate BASE PNGs from the previous archive matched current BACKLOG hashes with Python hashlib. Scene masters remain rejected. Two 1672x941 scenes, Warszawa PKiN and Zyrardow kosciol, were composited against a solid diagnostic background: far terrain, sampled fog_far, architecture, near terrain, sampled fog_near. Samples were bilinearly reconstructed to 1280x720 for testing, not substituted for native full-size fog. Two horizontal offsets per scene (0 and 640), no-fog baselines, no claim of real scene depth. Four fog composites, two baseline composites, two separate sample PNGs and one repeat PNG. In all four composites zero changes from far fog under opaque architecture/near terrain; the near effect remains faint and the amplified repeat view shows blank bands. Visually inspected contact sheet. The local `audit_assets.py` check_file excerpt (same function at source HEAD) checked 6 source BASE files and 9 outputs: 15/15 PASS. Full 20-source contract audit and native fog render not performed. Local package includes exact sample RLE, Python source, measurements, PNGs, and contact sheet.

## State and blockers

`shared:FOG_FAR` and `shared:FOG_NEAR`: DONE -> REWORK; `shared:PREVIEW` remains REVIEW (partial diagnostic only), `shared:QA` TODO. 67 DONE, 1 REVIEW, 19 REWORK, 523 TODO, 0 IN_PROGRESS/BLOCKED/N_A; 610 total. REF 49/49; accepted BASE 0/49; full scene QA 0/49. No new DONE, no generation used or rejected, no runtime change. Hiellego equipment/planting inventory and DEPTH/TRUNKS prerequisites remain unresolved; no repeated root or crown attempts. Existing native checkout DNS failure persists; no repeat of failed Actions run. Next feasible fog work requires corrected native master and actual full-size review. Lease released at final publication; no force. Scheduler remains enabled; COMPLETE not met.
