# P0 — native fixture viewport / protected motif QA
Run: wallpapers-20261125T1157Z-viewport-fixture
Source main: 4ddba4f72859c04a30762de8afa54eeec5a88b41
Lease commit: 3449ef21dc8f9e2319e1cefd8eac4f8f691ca11d
Tasks: zyrardow-kosciol:BASE, warszawa-pkin:BASE; both remain REWORK.

Six native 1672x941 RGBA files recovered from the existing render-contract QA archive and SHA-256/byte matched to the corresponding fixture manifests. The manifests were reread from main. Master bytes were not available; the source layers are rejected candidates. No accepted DEPTH, no shared sky (explicit solid RGB 164,188,207 diagnostic background), no weather or vegetation changes. No new art generated.

| Scene | Source layer | SHA-256 |
|---|---|---|
| Church | terrain_far | 66054a24842b1209a836454be38647919b1038f0528d0d13dfa465aee31628a0 |
| Church | terrain_near | 36ec6e0de67feb46e6f80049d95c7098212a70267fb5fbb614de8739b9685f82 |
| Church | architecture | 83f48c2d04b0cf4b14f91b0cc39bcce2da9d2c96edf2b6ea87c1eaef00ccab99 |
| PKiN | terrain_far | ac11b107329b5aec4244c516cb27776f30da215783f444c76c054c6ad27f6f2a |
| PKiN | terrain_near | 56b6b55377d5af3e1dc7a6422fa87005dbbae6406d9216b16851c0b1f35a6026 |
| PKiN | architecture | 5bf0cabf396fad498313f673b64dcb1e15e07ea1a92286dfcff902b1132d6081 |

Source paths are assets/wallpapers/candidates/field-batch-v1/{scene_id}/{layer}.png. Master hashes declared in the existing manifests, not remeasured: church 5afd457791297f9f9a9e53d59aba7842f64a3e1f99e36981e8af33014b777000; PKiN fbeb959270fbd7c5d45071a2e99ac97b363663a28cecd2e70abce0252614c959.

## Method and results

Compose three native layers source-over in terrain_far, terrain_near, architecture order; apply one crop to the completed composition, then Lanczos to diagnostic width 840. No independent layer transform. Visually selected conservative rectangles (half-open native pixel coordinates, not reference anchors): church [460,12,1160,870], PKiN [490,16,1490,750]. Add a 12-native-pixel safety margin clipped to canvas. For ratio a:b choose k=min(floor(W/a),floor(H/b)), crop a*k by b*k. If a crop containing the padded ROI exists, clamp the center crop origin to that feasible interval; otherwise use contain with visible dark side margins. ROI loss measures rectangle area excluded, not the number of actual building pixels.

| Ratio | Church center ROI lost | Church safe policy | PKiN center ROI lost | PKiN safe policy |
|---|---:|---|---:|---|
| 16:9 | 0.00% | protected cover | 0.00% | protected cover |
| 2:1 | 4.66% | contain | 4.90% | protected cover |
| 21:9 | 17.13% | contain | 13.49% | contain |
| 8:3 | 26.92% | contain | 19.21% | contain |
| 3:1 | 35.08% | contain | 24.11% | contain |

10 cases, 20 actual static diagnostic RGBA PNG compositions, 8/10 center crops lose ROI area, 3/10 protected cover feasible, 7/10 contain fallback, 0/10 adaptive ROI loss. PKiN 2:1 protected crop [0,4,1672,840] instead of center [0,52,1672,888]. Both contact sheets visually inspected: center cover cuts church crosses/upper towers and PKiN spire as width increases; protected crop/contain preserves the motif but side margins are conspicuous at extreme ratios. This does not fix inaccurate scene geometry or constitute an approved rendering policy. Diagnostic dimensions are hypothetical, not measured Corolla or Android Auto viewport.

26/26 local PNG checks (6 inputs + 20 outputs) using archived audit_assets.check_file excerpt; lossless archived optimize_png_idat core saved 5249 B, verified identical decoded pixels/non-IDAT chunks. No full repository audit executed. Output hashes and alpha histograms in the local JSON report. No production PNG or remote native readback. No APK, animation or device test.

Local deliverable DriveDeck-P0-viewport-fixture-QA.zip (9372534 B), SHA-256 d5b41452bfba5cbda08b4577f9b1d043965d3979bbd60738351fe90e174f970d. Contains six sources, two fixture manifests, script, archived audit/optimizer cores, 20 PNGs, two contact sheets and report. Full report SHA-256 ddf4f4bee7fb2b542a41c4e8fa828c93c5d2a7751aa3ae98bd3ceb3cc9b36bf4.

No new DONE, generation used/rejected 0/0. Do not repeat viewport QA without changed master, viewport measurement or transform contract. Existing Hiellego art correction and native binary transport blockers remain. New candidate geometry must accommodate appropriate top and bottom safety margin without modifying frozen accepted geometry. Schedule unchanged.
