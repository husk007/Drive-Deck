# P0 — replay of actual rejected BASE layers through the versioned fixture contract

2026-11-25; source commit 04d55640132aa6bab82286c9c547bfb9e950ba48. No production acceptance, new art, P2 scope or Android integration.

The earlier Hiellego M0 compositor was tested only with synthetic inputs. This run executes that existing Python compositor on two exact three-layer field-batch-v1 candidates recovered from DriveDeck-P0-combined-weather-QA.zip. All six PNGs match the current BACKLOG byte counts and SHA-256 (Python hashlib). Their masters are identified in the manifests, but complete master source bytes are unavailable in this run. The original base_manifest.json order (terrain_far, terrain_near, architecture) is preserved, without geometry changes. The staging adapter copies only the declared candidates into a temporary fixture directory; it cannot populate runtime files. Original paths remain explicit.

## Results

- 6/6 real input PNG checks and 8/8 output PNG checks (audit_assets.py check_file; archived function excerpt from repository). Native RGBA 1672x941; 2 transparent compositions and 6 composites on solid light, dark and magenta QA backgrounds. Two light outputs reproduce earlier day baselines; this is a contract execution, not 8 new artwork files. The solid backgrounds are NOT the shared sky.
- Both manifest executions are byte-identical in decoded RGBA to direct native source-over composition. 12/12 negative cases passed (6 per scene: production flag, nonempty runtime list, wrong SHA-256, z order, nonidentity transform, unsafe path). IDAT optimization saved 500173 bytes with unchanged decoded pixels.
- Church alpha counts: zero 879830, partial 5763, opaque 687759. PKiN: zero 898928, partial 6311, opaque 668113.
- Visual contact sheet shows coherent reconstruction but the church has an overly tight spire margin and the forecourt lacks documented fixtures; PKiN retains the suspect composition and surrounding geometry. No semantic BASE or DEPTH approval. No actual shared sky, local occlusion, Android display or animation test.
- Native output church SHA-256 4fa675e070bb6a75f0fe85b365e7e976ea45fc2958cd208c9f1715cc924c9edf (1637184 bytes); PKiN 2a56a7995a08be918c8b99e7da9dcb8b135a3f9e25489fe04a31b17c6b2c95a2 (1546498 bytes). Full outputs and test evidence in local QA archive DriveDeck-P0-render-contract-replay-QA.zip, 15978790 bytes, SHA-256 7df70699a1569a3738b47a1983f88f2093bff200e614dc2bfb649986e1204ccc. No claim of new remote binary readback.
- Local tested script SHA-256 95b5a78cccf310d84718b652c19b435f0bacab8fd244a49857906b4f91bc9b50; church manifest 2dbc029981da8fe59f9226d055328e6444fe5ea123088183f2cddd0da8289a50; PKiN manifest 303a44d81b9840322e16d857602227a4e3c72dcbc1066e5260c7641c26b2c55e.

## Replay from a full checkout

`python scripts/wallpapers/replay_candidate_fixture.py --root . --manifest assets/wallpapers/fixtures/zyrardow-kosciol/render_manifest.json --out /tmp/drivedeck-church-fixture`

Use the PKiN manifest analogously. This tool does not modify the repository or promote assets. Continue Hiellego when new verified planting evidence or corrected master is available; the actual four-layer Hiellego plus sky replay still needs complete input bytes. Do not repeat this two-scene replay until its inputs or compositor change. Existing native transport and semantic failure keys remain. No production promotion; 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO after lease release; 0/49 BASE and 0/49 scene QA.
