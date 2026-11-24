# P0 - independent regional candidate review, 2026-11-24

Input HEAD: 65f3143f2e74d0c1f4bebbb087a5e29f83f35025. All three REF dependencies DONE. Existing Hiellego and shared blockers unchanged. New candidate data was published in the preceding run; this run performs independent QA, not generation.

## Native pixel measurements

Read actual GitHub candidate PNG bytes, decode PNG IDAT (DEFLATE, Adler-32 and PNG scanline filters) in JavaScript. All 10 files: 1672x941, non-interlaced RGBA8, zero hidden nonzero RGB pixels under alpha=0. Columns: file, Git blob, alpha=0, 0<alpha<255, alpha=255. Git blob IDs identify input versions, not independently computed SHA-256; existing manifest hashes are not re-certified.

| Candidate/file | Git blob | Zero | Partial | Opaque |
|---|---|---:|---:|---:|
| region-baltyk-v1/terrain_far.png | 97a8d6f34c9b76f83386e282d03ce76ac7048d6c | 1524118 | 852 | 48382 |
| region-baltyk-v1/terrain_near.png | 0820f4ba37906649bfbd5276ded56ae2ccab6508 | 893056 | 0 | 680296 |
| region-baltyk-v1/water.png | cd845fa5a775ac9e9a684efe744ecf0d65a97088 | 1412562 | 782 | 160008 |
| region-baltyk-v1/water_mask.png | ff07ada3a22ced1d121a76d76199bcc6166472ec | 1412562 | 782 | 160008 |
| region-kaszuby-v1/terrain_far.png | 6725af6a7858d420eebca39e117703725c935cca | 1290139 | 1117 | 282096 |
| region-kaszuby-v1/terrain_near.png | e69334f5b67e0c86a6b995cd4c572ce4fc119ddf | 1262524 | 0 | 310828 |
| region-kaszuby-v1/water.png | d4a762f56aec344590564310fedc3740ed05e373 | 1093037 | 0 | 480315 |
| region-jura-v1/terrain_far.png | 4f3546bf0530753b6df2b7658bcb876b1a910165 | 1232854 | 622 | 339876 |
| region-jura-v1/terrain_near.png | fc44a0b48cd1673b207f175d47340656022c87ad | 1179011 | 0 | 394341 |
| region-jura-v1/architecture.png | 1b321f5d5fad83673d7cc9601f8b903c19f9525d | 1247317 | 3114 | 322921 |

All three sets: zero pixels with multiple nonzero layer alphas; zero uncovered pixels in bottom 100 rows. Baltic water mask alpha equals water alpha at every pixel (zero mismatches); all visible mask RGB white. These checks do NOT prove semantic ownership or exact master reconstruction. Inputs under assets/wallpapers/candidates/; read master provenance in each base_manifest.json. Existing previews are four-panel composites, not newly rendered outputs. All three source_master.png reads returned zero bytes through the connector. Local Git checkout fails DNS. audit_assets.py and optimize_png_idat.py were not executed on these inputs; no PNG modifications. No independently computed Python SHA-256 of input PNGs.

## Visual QA and resume conditions

Three actual repository preview JPGs, five isolated PNGs (Baltic water, water mask, near terrain; Kashubian water; Jura architecture) and the three exact primary photos in reference.json were visually inspected. No reference pixels copied. No new waivers or N_A.

- region-baltyk:BASE -> REWORK, BALTIC_CAMERA_AND_SURF_OWNERSHIP. Photo is high oblique with beach sloping toward lower right, distant inland water; candidate is near-ground and beach leads toward left foreground. Rectangular fragments of surf persist on isolated terrain_near; the water layer has matching cutouts. At alpha>=128, bottom water boundary changes >=8 pixels between adjacent columns 16 times, max 25 px at x=270 (676->651). This is a diagnostic, not a universal smoothness rule. Grass is baked into near terrain. Resume with reference-aligned master, clean dry substrate and water/surf ownership, then compare isolated layers and actual composites.
- region-kaszuby:BASE -> REWORK, KASZUBY_VIEW_AND_BANK_OWNERSHIP. Source photo shows high overlook, branching lake with staggered peninsulas, flowers and shrub foreground; candidate shows low smooth grass bank and a simplified single opening. Isolated water contains a green strip at right peninsula and a stepped distant bank. At alpha>=128, top water boundary has four adjacent-column changes >=8 px, max 20 px at x=689 (433->453). Resume with correct elevated view, clean water/land boundary and separate variable vegetation; no fictional architecture.
- region-jura:BASE -> REWORK, JURA_CASTLE_FRAME_AND_ROCK_OWNERSHIP. Source photo is a broad elevated view with separated left outcrops, distant central ruins and approach meadow/path; candidate is a close low frontal view filling the frame with ruins. Architecture layer includes natural rock fragments and visibly polygonal cuts across masonry/rock contact; several openings are transparent (positive, not complete occlusion QA). Resume with reference-consistent master, physical rock/masonry boundaries and local occlusion tests.

No accepted BASE, no full scene QA. No new PNG, composites, generation calls or production promotions. 610 tasks: 69 DONE, 9 REVIEW, 9 REWORK, 523 TODO. REF 49/49; BASE 0/49; QA 0/49. Shared PREVIEW REVIEW / shared QA TODO. Repeated blocked Hiellego/runner work not retried without new inputs. Preserve prior candidates as historical evidence, not runtime assets.
