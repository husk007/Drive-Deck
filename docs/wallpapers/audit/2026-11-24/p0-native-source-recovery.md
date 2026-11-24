# P0 — native source recovery (2026-11-24)

Scope: shared:PREVIEW / shared:QA input gate, and independent BASE fixtures. No production promotion, no new generation, no new scene approval.

Pinned source commit: 52179f8f0beebae58257ed78d44476ee51bcef93. Previous lease (19:01Z, expired 19:45Z) recovered after the preceding run was confirmed completed. The 20:01Z lease was persisted before work.

## Results

- Parsed current BACKLOG programmatically; selected 20 canonical shared PNGs, 5 Hiellego BASE/master/role PNGs and 6 candidate BASE PNGs from the church and PKiN (31 records). Historical shared cirrus variants excluded.
- Scanned eight existing QA ZIPs, 222 non-directory entries, SHA-256 computed for 51 size-matching entries using Python hashlib.
- Recovered 8 unique exact original PNGs (6,001,198 bytes); 23 missing in these archives. The archive names and filenames alone were not accepted as evidence.
- Repository audit_assets.py check_file implementation (PNG excerpt) passed 8/8 locally, including native dimensions, decode, alpha range and hash. This is not a full repository audit or visual approval.
- New recovery utility: scripts/wallpapers/recover_native_inputs.py. Requires a new isolated directory; matches bytes and hash; preserves provenance and rejects traversal and overwrite. Five regression assertions passed, including tampered same-size data and exact data under another filename. Local utility SHA-256: 47869565ac11c4101f8f4bab075df7e752a31957a2a189fb8773fe1bab04bed9. Published in 6fa6e284c223b98337c2b3ccc7c9d8a08d0186da; complete text readback equal to submitted source.

| Recovered original | Native dimensions | Alpha | Local audit |
| --- | --- | --- | --- |
| shared/moon_disc.png | 1254 x 1254 | 0..255 | PASS |
| shared/cloud_cumulus.png | 1672 x 941 | 0..254 | PASS |
| church/terrain_near.png | 1672 x 941 | 0..255 | PASS |
| church/architecture.png | 1672 x 941 | 0..255 | PASS |
| church/terrain_far.png | 1672 x 941 | 0..255 | PASS |
| PKiN/terrain_near.png | 1672 x 941 | 0..255 | PASS |
| PKiN/architecture.png | 1672 x 941 | 0..255 | PASS |
| PKiN/terrain_far.png | 1672 x 941 | 0..255 | PASS |

The church and PKiN files refer to candidates/field-batch-v1, not accepted BASEs. The recovered shared assets are existing originals, not new outputs. No compression or pixel modification was applied to the recovered sources. Local QA snapshot is not a runtime package. No new composite is claimed; earlier actual fixture composites exist in the input archives.

## Remaining prerequisites

- 18 shared originals not recoverable from these ZIPs: sky_dawn, sky_day, sky_dusk, sky_night, stars, moon_halo, sun_disc, sun_halo, cloud_cirrus, cloud_overcast, fog_far, fog_near, rain_fine, rain_heavy, snow_particles, hail_particles, splash_particles, leaf_particles.
- All five Hiellego canonical BASE/master/role files missing from these ZIPs. The two retrieved library illustrations are not hash-identical to pinned v2/v5 inputs or the v7 master. The night style illustration includes baked illumination, moon and wetness; it is not a clean BASE. The neutral illustration retains the left planters / missing right trees discrepancy. Existing Hiellego REWORK is unchanged; no crowns or new root anchors.
- Direct checkout unavailable; binary connector transfer limitations remain. The missing originals listed above are missing locally, not claimed absent from GitHub. Complete remote binary SHA-256 readback was not performed in this run.
- Failure key SHARED_NATIVE_FULL_BYTES_UNAVAILABLE: do not repeat the same archive scan or connector workaround without new archives, a working binary checkout/transfer, or a changed source manifest. Resume full shared PREVIEW/QA only after actual inputs become available and seven shared REWORK prerequisites are corrected. Hiellego remains HIELLEGO_BASE_EQUIPMENT_PLANTING_INVENTORY; resume artistic correction with real master/reference and validated planting geometry.

## State

610 records: 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO. REF 49/49; accepted BASE 0/49; full scene QA 0/49. shared:PREVIEW REVIEW; shared:QA TODO. Imagegen used/rejected 0/0. New production PNGs, DONE and scene approvals: 0. No P2 added, no animation/APK claim.
