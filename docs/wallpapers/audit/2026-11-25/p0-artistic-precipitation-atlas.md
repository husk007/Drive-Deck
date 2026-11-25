# P0 — artistic snow and hail atlas candidates (2026-11-25)

Run `wallpapers-20261125T0657Z-precipitation-art-atlas`; selected `shared:SNOW_FALL` and `shared:HAIL` (independent dependencies, next ready P0 defects after recorded Hiellego/church/fog/rain blockers). No outstanding lease at entry. Reservation commit 1c28a4dce50b0549dce3726fe4da925937a245f8. Artifact commit f14816a2ffc8a89b935926565ad0bfe718b40266, published without force. No scene geometry or scope changed.

## Source and deterministic export

One ImageGen RGB 1672×941 master on black, generation ed5f1693-b2e4-4f12-a107-efb997f3c561, 626999 bytes, hashlib SHA-256 15c55655122a4c8668ea911e777700eab073b53c748726706815b713cd83588c. Left half snow crystals/clumps, right half compact ice with trails. Actual art pixels, not procedural shapes. Connected regions on luminance >14 dilated by 9×9, area >300; 20 regions per effect. Straight white RGB alpha max(luma−5,0); zero crop border. 1:1 native source extraction into 160px cells, 5×4 atlas; separately downsample alpha using LANCZOS to max 20px (24px cells) and max 8px (10px cells, distant display scale). These are intentional scale variants; the original native source and two native atlases are preserved locally. No forced rescaling of BASE. 120/120 cells occupied across 6 atlas variants, zero nonzero gutter pixels. Exact source rectangles and distant cell bounds are in [atlas metadata](../../../../assets/wallpapers/candidates/shared-precipitation-art-v1/atlas-fixture.json).

| Output | Size | SHA-256 |
|---|---|---|
| Snow native | 800×640, 97926 B | fd9c0ba6f508c00e4bda3f8a7125dd4eaa1acb711d778293c9105268c5fccf30 |
| Hail native | 800×640, 67274 B | 18c842cd87033c074fd9362d4fc2c96f437bb7cfa4f6d176342152fa50be78f1 |
| Snow display | 120×96, 7697 B | 1de17f5f150ff162100636c992ec038e682fbfe70960f2af5d4975b3b1be09b7 |
| Hail display | 120×96, 7654 B | a8f3ef40f658d708f86a527f4a0bae1fd0ae5c65e045a06e1abd547de045db2e |
| Snow distant fixture (remote) | 50×40 RGBA, alpha 0..204, 1843 B | 50326a9a3abc6a7c787abb6e43cfa6cb723eb6f27c25df74838ee38d8628db63 |
| Hail distant fixture (remote) | 50×40 RGBA, alpha 0..213, 1876 B | d5a62f6f6700ff93dd49522c6a1fca7150c949541af0a2f2011abe21f6ef71f3 |

The two complete distant atlas PNGs (not cropped samples) were read from the committed revision, decoded in Python and compared byte-for-byte against local outputs; both hashlib SHA-256 values match. They are candidates outside runtime, not replacements of canonical shared overlays.

## Actual fixture compositing and QA

Six existing source BASE layers recovered from prior combined-weather QA archive (SHA-256 1c6d73c63bbabb7a925630538fbfc2a817d9767bdde97b177e583cca8f2de994), rehashed from actual bytes; source hashes in the local results.json. Church and PKiN are rejected BASE fixtures. Eight actual native 1672×941 effect composites (two scenes × two diagnostic sky colors × snow/hail) plus four baselines. Back plane uses distant 8px art sprites, front uses native sprites reduced to 7–17px; deterministic seed, 120 back and 90 front placements per composite. Composite checks found 12832 opaque material-order test occurrences and zero leaks. Not an approved physical DEPTH model. Native shapes are visibly distinct (branched snow crystals vs compact ice); at reduced scene overview small particles are subtle/similar, especially daylight, whereas native night crops show differences. Actual night illumination, local occluders, screen/animation remain untested. No fake renderer or runtime preview claim.

18/18 local file-level PNG checks using repository audit_assets.py check_file core and lossless IDAT optimizer core (excerpts from earlier verified archive; current repository scripts inspected). 5731 B lossless IDAT savings; decoded RGBA identical for each optimization. Not a full repository audit. Full local archive DriveDeck-P0-precipitation-atlas-QA.zip: 23037333 B, SHA-256 eec09aa494c98ded2037269daa0c0c196236f69bd8631d689e8692ea604adfc4; includes master, six BASE inputs, full native atlases, distant/display atlases, all composites, visual review, results JSON and replay script. Full native source transfer is still unresolved; this run verifies complete distant PNGs only.

## Decision

Both tasks remain REWORK; canonical full-screen source overlays are not silently replaced. No production promotion, no new DONE, 1 generation used/0 discarded. 610 frozen records: 62 DONE, 1 REVIEW, 27 REWORK, 520 TODO; 49/49 REF, 0/49 accepted BASE, 0/49 scene QA; shared 13/22 DONE, PREVIEW REVIEW, QA TODO. No P2, no root/crown generation, no app test. Failure key ARTISTIC_PRECIPITATION_NATIVE_TRANSFER_AND_SCALE_DEPTH. Do not repeat identical generation or the old overlay-to-atlas extraction. Native art is now available; resume with full 800x640 native binary transfer and source, actual approved BASE/DEPTH, improved distinction at target display scale/lighting and documented motion parameters. Both full 50x40 distant candidate atlases are already durable; they are not production replacements. Continue other independent P0 work.
