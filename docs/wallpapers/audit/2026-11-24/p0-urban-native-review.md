# P0 urban BASE candidate review - 2026-11-24

Input: e675d98bfce309d67cc7043eadf9576e2d42622a; lease: bb41d80e9ccd1c694a5ef761cc14ad6b8e851c6c. Three independent REVIEW BASE records, queue orders 84, 96, 108; REF dependencies DONE. Source archive: DriveDeck_tapety_warstwowe_P0.zip. Source layers in assets/wallpapers/candidates/field-batch-v1/<scene>/; original generated masters unavailable. No runtime promotion.

All 9 archive PNGs: 1672x941 RGBA8, alpha 0..255, audit_assets.py check_file excerpt 9/9 PASS against archived manifest, Python hashlib SHA-256 and Git blob hashes match canonical BACKLOG records. Remote base64 readback of six terrain files: 6/6 SHA-256 match (JS checked against local hashlib and standard abc vector). Three architecture paths returned empty binary contents, fetch_blob failed UTF-8 decoding; only local full hashes and remote Git IDs verified for those three. Full audit and master reconstruction NOT performed. Original PNGs not changed; diagnostic PNGs written losslessly by Pillow.

## Findings (new, not inferred from old status)

- wroclaw-ratusz:BASE -> REWORK / WROCLAW_EAST_GABLE_AND_CAMERA. Reference Fred Romero, https://commons.wikimedia.org/wiki/File:Wroc%C5%82aw_-_Stary_Ratusz.jpg ; actual photograph has a more frontal east elevation, narrower visible south side, brick lower gable facade and distinct stepped side gable. Candidate exaggerates the south-side length and renders the east facade as a broad pale Gothic portal. Native top margin 18 px. Architecture partial alpha 6150 px. Resume: match selected viewpoint, stepped gable, window and portal geometry, then new master and real layer composite.
- poznan-ratusz:BASE -> REWORK / POZNAN_LOGGIA_TURRET_STAIRS_CAMERA. Reference A.Savin, https://commons.wikimedia.org/wiki/File:Poznan_10-2013_img10_Town_hall.jpg ; actual selected photograph has visible left side, a distinct smaller central turret above the facade clock, narrower upper arcades and a prominent entry staircase. Candidate is symmetrical and frontal, lacks that turret and staircase, and simplifies facade decoration. Native top margin 11 px. Architecture partial alpha 5567 px. Resume: match selected viewpoint, loggia counts/spacing, turret, stairs and full tower margin; recompose actual layers.
- lodz-manufaktura:BASE -> REWORK / LODZ_FINISHING_BUILDING_WATER_INVENTORY. Reference Michal Wezowski, https://commons.wikimedia.org/wiki/File:Rynek_Manufaktury,_budynek_wyka%C5%84czalni.jpg ; actual view contains a long water channel, rails and a large right brick building. Candidate replaces them with a broad dry square and different distant frontage. Lamps remain part of architecture, not a separate emission mask. Architecture touches top edge on left (intentional crop not a tower clipping claim), partial alpha 2733 px. Resume: use selected water-channel perspective, retain actual rail/right-building geometry, separate water from dry pavement and recompose.

For every scene: 0 overlapping nonzero-alpha pixels, 0 uncovered pixels in bottom 100 rows. Material ownership map (blue architecture, amber far ground, green near ground) is explicitly NOT a depth mask. Native light/dark flat-background composites do not establish shared PREVIEW, local occlusion, weather, season or APK readiness. No new artistic generation, 0 production PNG, 0 new DONE.

## Local diagnostic output SHA-256 (not uploaded to runtime or Git)

wroclaw-ratusz-dark-fixture.png 39b1fbaca32c912a353c98520517dcd75882b013413d5080f4ece055d21f8b0c
wroclaw-ratusz-light-fixture.png 733256299b8de53a810df204b74eb899b30725d743db5b87ef955fc076b18d93
wroclaw-ratusz-role-ownership-fixture.png 126d0b4ba11a0349f8ac1cbe5bdbbea692768a9f783cab5b5bf38ae9e08ca6ac
poznan-ratusz-dark-fixture.png ee2c5312e94c1fa1080a362beffa7396045af9ea64c4b2623b1757d92721e754
poznan-ratusz-light-fixture.png e013e4204ef12e49676cffc3b32b2f252acf075d0d47f1d4c8a8c0f023b225a3
poznan-ratusz-role-ownership-fixture.png 36c4efb2b86904dc340083f2394afd09afa205722e0b24ca7dfe1181f90ac2e0
lodz-manufaktura-dark-fixture.png cff47e8dcf5647fdf93ada75230516ea2b3f4156f7425abc51b5178c52872b2b
lodz-manufaktura-light-fixture.png 6a6a42ea49575c62390a60e72f408dde7e5a53f7121863adcd997ccf6c7a0a91
lodz-manufaktura-role-ownership-fixture.png 367b8cfeb8a395ac718b88bc056b9bade7be37cc3dcfc6e2d508f8a5ae4ff7e8

9 local diagnostics (6 composites and 3 material ownership maps), no production acceptance. Hiellego equipment/planting, DEPTH and TRUNKS failure keys unchanged; no crowns. Shared PREVIEW remains REVIEW, QA TODO: full source checkout/runner still required. No P2 scope additions.
