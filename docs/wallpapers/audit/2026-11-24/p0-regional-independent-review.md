# P0 - independent review: Tatry, Bieszczady, Roztocze

Run: wallpapers-20261124T1502Z-regional-review. Input main: 1d77fdfbc023f0c896ee1f0d29605879a38b0199. Lease: aa5bb8741bd4ee7bddbb820688d5d20d3e414454. The new three REVIEW candidates were present on main before the lease. Earlier pilot, fog and shared dependencies remain unresolved; no new P2 scope.

## Visual review of existing actual layer contact sheets

- region-tatry:BASE: REWORK. [Photo](https://pixnio.com/free-images/2026/08/10/2026-08-10-20-50-22-1344x1012.jpg) and [candidate](../../../../assets/wallpapers/candidates/region-tatry-v1/preview_layers.jpg). Candidate retains a recognizable lake and pointed Mnich motif, but the central massif has a different skyline (broad jagged crest instead of the dominant high triangular summit), the right bank becomes almost horizontal instead of curving towards the foreground, and the large boulder foreground replaces the sloping pebble shore. Vegetation and water present, architecture and visible artificial lights absent in the photo; no waiver approved. The reference JSON lights status says present despite evidence saying no visible artificial lights: record the contradiction, not a lamp requirement. Do not add any lamps. Correct camera/peak geometry before masks.
- region-bieszczady:BASE: REWORK. [Photo](https://commons.wikimedia.org/wiki/File:Bieszczady,_Po%C5%82onina_Cary%C5%84ska_in_the_evening_02.jpg) and [candidate](../../../../assets/wallpapers/candidates/region-bieszczady-v1/preview_layers.jpg). The photograph has a prominent central convex crest descending into a valley, several receding ridges and right foreground plants. The candidate has an almost straight rising slope, path near the far right and a shallow blue forest background. Neutral lighting and removing people are intentional, not defects. Vegetation present, water/architecture/artificial lights absent in the viewed frame; no waiver approved. Correct the crest and ridge layering; thin seasonal stems and grass remain in terrain, requiring a real underlying surface before seasonal replacement.
- region-roztocze:BASE: REWORK. [Photo](https://www.trasadlabobasa.pl/imagesm/24543.jpg) and [candidate](../../../../assets/wallpapers/candidates/region-roztocze-v1/preview_layers.jpg). The actual elevated downhill approach has an asymmetrical railing arrangement, a tree on the left, angled shoreline and a broad reed meadow in front of distant trees. The candidate has a symmetrical level ramp, straight shoreline, no left tree and a dense forest immediately behind the narrow reed strip. Purple key residue is plainly visible on tree crowns in both candidate sky panels. The isolated boardwalk layer retains sand-colored areas inside railing openings; not a verified local depth mask. Architecture (boardwalk), vegetation and water present; lamps not confirmed. No new waivers. Remove key contamination and correct the source viewpoint before further layer extraction.

## Native byte and pixel measurements

All three JPEG contact sheets were retrieved from the leased revision and visually inspected, alongside the three exact photographic sources. Eight of ten layer PNG byte streams were obtainable via the connector with matching declared lengths. Five PNG streams were unavailable: the three RGB source masters, Tatry terrain_far and Bieszczady terrain_near. The binary blob endpoint returned a UTF-8 decode error on sampled missing files. Local git checkout failed DNS. These are limits, not failed images.

Four Roztocze source layers were decoded directly from their full connector base64 bytes using PNG IDAT inflate and reversal of PNG scanline filters. Dimensions of each: 1672 x 941, RGBA8, non-interlaced. Alpha counts (zero / partial / opaque):

| Source | Bytes | Alpha zero | Partial | Opaque |
|---|---:|---:|---:|---:|
| terrain_far.png | 1028992 | 1113831 | 6291 | 453230 |
| water.png | 394926 | 1299397 | 0 | 273955 |
| terrain_near.png | 618651 | 1314815 | 0 | 258537 |
| architecture.png | 669057 | 1280463 | 0 | 292889 |

Total canvas pixels per layer: 1573352. Pixels with positive alpha in more than one layer: 0. Uncovered pixels in bottom 100 rows: 0. This checks exclusive pixel assignment, not semantic depth. Magenta heuristic (A >=128, R > G+20 and B > G+20) flags 2190 pixels in terrain_far; strongest min(R-G,B-G)=71 at (241,131), zero in other three layers. The count is a color-screening result, not a claim every pixel is spill. Visual purple patches on the crown line support the defect.

A 24 x 24 native region starting (229,119) was composed on two flat sky colors in the connector runtime. Transfer into the local filesystem failed the exact 4608-byte check (received 4620); that crop was discarded, not published. No new PNG or production material is claimed. Full local hashlib readback of source PNGs and audit_assets.py were not performed because complete binary transfer failed; no new material is promoted. No optimization required for unchanged PNGs. Prior manifest hashes remain expected values, not freshly verified SHA-256.

## Decision and follow-up

All three BASE tasks REVIEW -> REWORK; keep original candidate files and history. No accepted BASE or scene QA added, no new Imagegen calls, no runtime integration. Hiellego remains blocked for further trunk/crown work by rejected BASE planting geometry. Shared fog requires new natural source; do not repeat procedural profile. Resume the regional work only with corrected artistic masters matching the chosen camera, full binary readback, actual native compositing and semantic QA; failure key REGIONAL_NATIVE_MASTER_TRANSFER_AND_VIEWPOINT. The present review is independent of the blocked pilot and does not advance P1 or catalogue production.
