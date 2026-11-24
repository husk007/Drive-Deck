# P0 — Krakow / Gdansk, lossless candidate export and reference review

Source HEAD: 08acfa80cfb4d6e214eb55d1d59c2f2da9f04c84. Source archive: DriveDeck_tapety_warstwowe_P0.zip. Candidate-only work, no runtime promotion. Full original masters unavailable; GitHub DNS checkout still fails.

Two exact selected photographs viewed: https://commons.wikimedia.org/wiki/File:Krak%C3%B3w_Cloth_Hall._View_from_the_west._Poland.jpg (Vlasenko, 2022) and https://commons.wikimedia.org/wiki/File:%C5%BBuraw_in_Gda%C5%84sk.jpg (DerHexer, 2010). Existing reference.json inventory remains authoritative; no copied photo pixels.

- Krakow: Selected west reference is nearly frontal with projecting end pavilions and deep arcade openings. Candidate has strongly oblique left flank, missing projecting west end pavilions and repeated closed glazed doors under arches. Central crest and arcade proportions differ. Recreate west facade with correct pavilion/arcade geometry; retain single native camera and inspect master before splitting.
- Gdansk: Selected DerHexer reference shows oblique crane projection and low right-hand building plus trees; candidate is nearly frontal with invented continuous tall right frontage, altered tower/wooden projection proportions and planters. Exposed water alpha fixture is correct for current candidate, not a production footprint. Correct camera, right frontage and inventory on a new native master.

Six archival native PNGs matched BACKLOG SHA-256 and Git blob IDs. Repository audit_assets.check_file excerpt: 6 input + 6 output checks PASS. Reproduced optimize_png_idat.py core, zlib level 9: CRC, filtered scanline bytes, all non-IDAT serialized chunks and decoded RGBA identical. No full repository audit. Three files reduced, three unchanged; 4147123 -> 4135234 bytes (11889 bytes saved, 0.2867%). Optimized copies remain local. Exact composite equality before/after on diagnostic blue-gray background in both scenes. No camera or RGB edits.

| Source scene / file | Original SHA-256 | Local lossless SHA-256 | Bytes before/after |
|---|---|---|---|
| Krakow terrain_far | ea9435a4fc4315b9d1ee784553eab88a9750e776e8373539a6479e4992083a91 | 993f2da603ce9faf2d925525fb5c19e949b6a4997f237d884ec58d29a341e139 | 174856/174300 |
| Krakow terrain_near | 86008388cd3cbd3023275c67e1a2234d4557d2590873376a0443bcceb06f6331 | ad3d15c6b964b5e5d498bf02a5fa164aedc15ff4142aed3fa1628a19539c08a6 | 350111/341544 |
| Krakow architecture | 4a39687fb95529693081c305f9e0d2d4ae67e6931debe52346e58f26b732ad47 | same | 1476152/1476152 |
| Gdansk terrain_far | d2298f4bf73f0e7df94097f50935f7f22a616e43affd13f308cf5ed947c12e27 | 531e776d2ff824dd2a69a8eeb98278cd3bfeffbf7574496d9bfb67eddc2fce41 | 174856/172090 |
| Gdansk terrain_near | 249dde17feb28e62b5efdc256806e2d134f554635cb92a237e0d3ca7cff0f239 | same | 402918/402918 |
| Gdansk architecture | 56f4ba1aa0d17f73be3f8a8b98d460f61e583f4f7e0670a7cc9b48da106b8553 | same | 1568230/1568230 |

Master hashes recorded but bytes not recovered: Krakow 58fc2ef54e43af0fff6a135c1455a28bdf726a2a4be66b8b1fc163c7c9d680ab; Gdansk d4018a4636bf924b94531254d1fa1330ae1802888d4ebf2a2e0df2d1a7b5a0ab.

New Gdansk exposed-water diagnostic mask: assets/wallpapers/candidates/field-batch-v1/gdansk-zuraw/qa/water-exposed-mask-fixture.png, 1672 x 941 RGBA8, 8343 bytes, SHA-256 8b2b6cd16cea29d4ee99abbb9863e6e0887bde5887b7713116c35c530383c908. Derived from actual terrain_near alpha, white RGB, no invented geometry, 275076 opaque / 1298276 transparent pixels, zero partial alpha; no overlap with terrain_far. Per-column first visible water y changes at x/y 0/780, 74/779, 147/778, 220/777, 800/776, 1236/775, 1671/774. Checked with audit_assets.check_file excerpt and visually inspected actual BASE with cyan tint clipped to the mask. It is not an accepted footprint, depth or SURFACE result.

Local composites (all native opaque diagnostic PNG, not production): Krakow 1f77ae5c13e1c04bce778550d26d6dedc97701a23c0ca997738e6fe7122d441d; Gdansk 9c3304375f3800806d0ba7f1704f58e2bd802babd9292cb2b4d7114a8654e557; Gdansk water tint 1ea9fafdd42ec2b1c4b1685ef96d2795036e0b9b610f8482d685c3e410f5c545. Python hashlib over final bytes. Mask blob matches local Git blob; full post-publication readback separate. No source PNG replaced, no new generator invocation, no APK/integration test. Two BASE REVIEW -> REWORK; 69 DONE, 1 REVIEW, 17 REWORK, 523 TODO / 610. REF 49/49, accepted BASE 0/49, full QA 0/49. Hiellego equipment/planting and shared full native runner/readback remain unresolved.
