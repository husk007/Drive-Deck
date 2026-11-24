# P0 - shared contract preflight (2026-11-24)

Run: wallpapers-20261124T2101Z-shared-contract-index. Source: f4e06590103b66c0d98e47930be82adc64db3368; lease: a8ed313ac0cb9d09d0a45c5376cce95e0e61ac71. Tasks: shared:PREVIEW / shared:QA (diagnostic only). No production or runtime promotion.

The existing build_shared_native_qa.py requires 20 DONE sources before opening the first image. Current BACKLOG contains 13 DONE and 7 REWORK shared sources; the full native exporter cannot run successfully even with a complete checkout until those stages are repaired. New preflight_shared_inputs.py reports all source failures in one pass instead of terminating at the first missing input. It calls the existing audit_assets.check_file and shared_preview_checks.repeatability, checks canonical active records, declared source hash, native geometry, alpha limits, repeatability and atlas cell bounds/overlap. A passing input gate is NOT visual acceptance. The strict exporter is unchanged.

## Current repository metadata (all 20 shared source JSONs read at lease revision)

- PNG SHA-256 declarations agree with BACKLOG: 20/20; declared native dimensions and alpha extrema agree: 20/20. These are comparisons of declarations, not observed PNG hashes for all twenty.
- Explicit PNG byte-size declarations agree: 18/20; HAIL and SPLASH metadata omit length (BACKLOG contains 923506 B each). This is a metadata completeness note, not a newly discovered image defect.
- Repeat declarations fail for FOG_FAR, FOG_NEAR, RAIN_FINE and RAIN_HEAVY (explicit false); SNOW_FALL lacks cells and HAIL has zero cells. These known REWORK defects are not counted again.
- SPLASH and LEAF_PARTICLES: 32 cells each; 64/64 rectangles within the declared 1280x720 bounds, zero overlapping rectangle pairs. This does not certify visible contents or leaf morphology. LEAF_PARTICLES remains REWORK.
- Source status: 13 DONE / 7 REWORK. PREVIEW REVIEW after lease release, QA TODO; no changed stage acceptance.

## Executed local input gate

Tested against a clearly labelled shared-source projection of the current BACKLOG and the previous exact recovery snapshot, not a full checkout. Transferred exact moon_disc.json (743 B) and cloud_cumulus.json (1010 B); both Python hashlib SHA-256 values match canonical records. Reused original moon_disc.png (1868248 B, 1254x1254, alpha 0..255) and cloud_cumulus.png (950332 B, 1672x941, alpha 0..254); both local hashlib hashes, decoded format, dimensions and alpha checks match their records. 2/20 native source PNGs and 2/20 metadata files pass the local input gate; 18 PNGs and metadata files are absent from this local test snapshot. Eight assertions passed (scope/status/gate, missing files, hash mismatch, candidate rejection, empty atlas, overlap, bounds, nested schema). Strict gate correctly fails. No full native audit, no new graphics or composites, no generation, no app/animation test.

New utility: scripts/wallpapers/preflight_shared_inputs.py (6075 B; local Python hashlib SHA-256 2a4ad4dc569eb21c5700908084db361df914af37d3f7f09ce5c1b92d6e5a0f8a). Published at 7474bced292f1211a47426515fa4844f30a61ee7; complete text readback equals submitted content. Usage: python3 scripts/wallpapers/preflight_shared_inputs.py --root . > /tmp/shared-preflight.json (exit 1 if strict input gate incomplete). It never changes BACKLOG, writes runtime packages or grants approval.

Native sky transfer is still unavailable: sky_day.png base64 contents response empty; blob text endpoint cannot decode PNG; direct git checkout DNS unavailable. Do not repeat unchanged transfer or recovery scans. Existing failure SHARED_NATIVE_FULL_BYTES_UNAVAILABLE remains; resume when a complete binary checkout/new exact source archive is available, and repair the seven known source defects. New gate ID SHARED_STRICT_EXPORT_REQUIRES_20_DONE describes a deterministic prerequisite, not a new visual defect. Pilot artistic BASE remains prioritized; no roots/crowns generated.

610 tasks: DONE 62, REVIEW 1, REWORK 27, TODO 520; N_A/BLOCKED/IN_PROGRESS 0 after release. REF 49/49, BASE 0/49, full scene QA 0/49. Generation used/rejected 0/0, new DONE 0, new PNG 0. Full audit and post-publication PNG readback not performed because no PNG was published. Scheduler stays enabled.
