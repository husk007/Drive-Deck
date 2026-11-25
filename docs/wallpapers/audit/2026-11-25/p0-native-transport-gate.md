# P0 — Native candidate transport gate, 2026-11-25

Run: wallpapers-20261125T0803Z-native-transport-gate. Source main: 8f8c8c1eab0c916ebaf3e340b5b8078892d6406c. Lease reservation: 39a7f4a2263d2d465e13025d7e73d3b27b6a5d2e.

## Result
Six independent shared tasks (FOG_FAR, FOG_NEAR, RAIN_FINE, RAIN_HEAVY, SNOW_FALL, HAIL) share a repeated full binary transport blocker. No repeated visual trial or generation. Hiellego equipment evidence, roots and accepted depth remain unresolved. Shared PREVIEW/QA dependencies remain incomplete.

Recovered 11 exact complete PNG files (2,974,903 bytes) from three prior QA archives: three RGB ImageGen source masters, four native 1672x941 RGBA fog/rain layers, two 800x640 native snow/hail atlases, and two 120x96 display atlases. All 11 SHA-256 hashes independently computed using Python hashlib and match the previously recorded CANDIDATES values. Files were copied byte-for-byte, never resized or requantized. Previous actual church/PKiN fixture composites and source reports remain the visual evidence; no new visual or semantic acceptance. See [manifest](native-transport-manifest.json) for source archive/member, master, dimensions, mode, alpha and SHA-256 per file. Planned candidate paths are **not evidence of files already on GitHub**.

## Verification
- Pillow decoded and verified all 11 PNGs. Eight RGBA layers/atlases passed the archived repository check_file implementation; its code was compared with the current audit_assets.py function. Three RGB optical source masters have the expected missing-alpha warning (not overlay outputs); all other checks passed. Not a full repository audit.
- No IDAT recompression: exact original recorded SHA-256 values are the point of this transfer. Earlier lossless optimized layers retained.
- New [staging utility](../../../../scripts/wallpapers/stage_native_candidates.py) validates bundle and every member against manifest, restricts destinations to candidate directory, refuses conflicting files and symlink paths, verifies committed bytes with git show and hashlib. No auto-commit/push, no runtime writes or status changes.
- Local Git bare remote test: stage (11/11), idempotent stage (11/11), normal push to temporary local bare repository, fresh clone and Git revision readback (11/11, identical bytes and SHA-256). Local test commit e27de29a824f9217c6ef13755b23bd1606240adb, **not a GitHub commit**. Four negative tests passed: conflicting destination, wrong committed bytes, changed ZIP and symlink. No actual GitHub binary push.
- GitHub direct Git transport in this environment failed DNS resolution. Existing authorized connector accepts text/base64 but has no file-path upload for these local full binaries. Do not repeat unchanged connector crop attempts or regenerate assets to work around this. The script and manifest were published and reread; local Git blob identities match the retrieved text. No claim of remote PNG byte readback.

## Exact transport payload
Local archive: DriveDeck-P0-native-candidates.zip (2,621,609 bytes; SHA-256 476f5c80148b47ab5326fbed70ac96950ff47a500c2b05698eb4892f9527b2ea). Matching local manifest SHA-256 24a37eb1d40b20e63a0b06c9b5ed67429a6e5411115cc72184c68958fcdaf3aa; tested script SHA-256 96b58a6ae11f99caaef71d662881e58dba89d3497187ccc0a29960f54cf91c15.

Use an authorized clean checkout with working native Git transport and no competing writer, stage using the utility with the archive and pinned manifest; review files, commit and normal push only on current HEAD under the project lease. Fetch the resulting remote revision and run the utility with --verify-commit against it before marking any remote binary verified. This is a candidate import, not a production promotion.

## Status
0 new generations; 0 rejected; 0 new visual composites; 0 new DONE. 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO (610). REF 49/49; accepted BASE 0/49; full scene QA 0/49; shared DONE 13/22; PREVIEW REVIEW, QA TODO. No P2 or app test. Existing individual failure keys and semantic resume conditions remain; the full verified local transport payload is now available. Resume only with working authorized binary transport and later approved BASE/DEPTH plus outstanding visual corrections. Do not repeat this bundle build or local Git test without changed inputs.
