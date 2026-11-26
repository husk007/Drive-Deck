# P0 — enforce the offline fixture render contract

Source revision: 3fe5cd4dd38fce6a3f652f3945b584d9a607b7f2. Tested script revision: c0261148911a61ea548d6585c7859eaf983d5a3d. Tasks: zyrardow-kosciol:BASE, warszawa-pkin:BASE. This is technical M0 work only, not new artwork or a production BASE review.

The previous compositor silently ignored invalid blend declarations, non-sRGB color-space metadata, unexpected runtime declarations, duplicate or unknown roles, duplicate source paths, and boolean z indices. On the two actual rejected native BASE fixtures, all ten deliberately invalid variants per scene were accepted by the old compose function; the corrected compose function rejects all twenty. Existing valid scenes have exactly the same decoded RGBA bytes as before and as direct ordered source-over composition. The new guard also checks that a sky is bottommost with cover-center transform and the composed sky is opaque. Only the three 2x2 synthetic sky alpha cases (255, 254, 0) were executed; no real shared sky was rendered.

## Native inputs and output
Recovered six exact native source PNGs from the alpha contract archive; each matches the length and SHA-256 of the current manifest read at the pinned repository revision. Local manifests reproduce the relevant render fields; original source masters unavailable. Both scenes retain the original native 1672x941 frame, material geometry and z order. Eight checks using the archived repository audit_assets.py check_file core passed, not a full backlog audit. The archived optimize_png_idat.py core found no additional savings on the two final PNGs. Local output SHA-256 from Python hashlib:
- Church: 9ff5a87bb1146df8b3d8e5d53150cfc6db546aae7ffb6f311ff3997d05e72197, 1591751 B.
- PKiN: 604d241e8496d51b9653ae418b87b2e665a26655689f391bc7403d6c94f4c8f7, 1541421 B.

Visual inspection of the solid QA-background sheet confirms unchanged rejected compositions: church forecourt lacks selected reference fixtures; PKiN lacks selected basin. Solid background is not an actual sky. No new semantic DEPTH, planting, water geometry, Android test or animation. No new production art or DONE.

## Reproduction
From a full checkout:
`python3 scripts/wallpapers/test_fixture_contract_guard.py --root . --out /tmp/drivedeck-contract-qa`

The three tested scripts were hashed locally with Python hashlib, uploaded with exact local Git blob identities, and fetched again with exact UTF-8 content comparison. No full remote binary output verification. Local archive DriveDeck-P0-fixture-contract-enforcement-QA.zip (6440990 B, SHA-256 515c708202e83290525ea4d96a9a9a894bfd60110306e1bde5d8685275019098) includes scripts, six sources, two rendered outputs, visual sheet, and machine-readable report (SHA-256 ca24916da682d7a5889ee98c8df3e28efe89b0f67991e8df29cc26ac7cb3af8e).
- scripts/wallpapers/fixture_contract_guard.py — 2052 B, SHA-256 88bf6300f2a1206139ccb777a2976cc3f33c6b74672fd3c8f9f07edd5e648864
- scripts/wallpapers/render_fixture_manifest.py — 5665 B, SHA-256 d6e70fdde3d7844cb2c5ea3cab41d5bc353f1f94a6913e9d9c87f87f01eb419a
- scripts/wallpapers/test_fixture_contract_guard.py — 3658 B, SHA-256 e169561d66a6b00e2bc3d988906916275a9b8789e15385a22d4addfead4d609c

Retain existing failure keys and resume conditions. Do not repeat unchanged fixture mutation tests. Full native binary transfer and reference-consistent masters remain blocked; no runtime inclusion. 610 records, 62 DONE / 1 REVIEW / 27 REWORK / 520 TODO, REF 49/49, accepted BASE 0/49, full QA 0/49, shared 13/22 DONE. Automation unchanged.
