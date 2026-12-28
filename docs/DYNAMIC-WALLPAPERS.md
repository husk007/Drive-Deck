# Drive Deck — dynamic wallpaper implementation status

## Implemented in overlay
- Offline city/region selection including Zyrardow (approximate geofences; not administrative boundaries).
- Four seasonal palettes and local day-phase changes.
- Approximate lunar age and illuminated fraction, illustrative Moon rendering at night.
- WMO weather-code mapping and unit tests.
- Scalable vector Canvas independent of the Toyota head-unit pixel resolution.

## Not implemented yet
- Fetching live WMO weather codes from Open-Meteo (the current wallpaper passes null, so CLEAR is only a fallback; it MUST NOT be described as measured weather).
- Rain/snow/cloud/fog animation and a safe reduced-motion switch.
- Accurate astronomical moon positioning and ephemeris (phase is approximate).
- Individual researched landmark silhouettes or generated city image assets.
- Dynamic autumn trees and animated foliage.
- A verified APK build and an Android Auto integration test.

## Implementation plan — revised after 2026-11-22 audit
1. Diagnose CI/APK failure and implement a versioned render manifest plus loader for three existing BASE layers and one sky. Use reviewed assets, or explicitly labeled non-production fixtures during M0; do not wait for all 49 scenes.
2. Use one common canvas transform, manual layer/state controls and reference-composite comparison. Verify viewport, alpha handling and memory before scaling content production.
3. Accept one complete pilot while asset work continues. Exercise local occlusion, day/night lighting, one fog/rain pass and vegetation placement.
4. Produce the basic REF+BASE catalog for all 49 existing locations independently of the pilot, when each scene has verified inputs and full native QA; church and a water-region scene remain useful contract tests. Integrate the catalog into the app only after a tested loader/contract. Add seasons/effects in batches with explicit unsupported states.
5. Then connect real weather with a distinct missing-data state, astronomy, location switching and reduced-motion animation. Preserve provenance and timestamps.
6. Test on the phone and in a parked Toyota Corolla; measure the real viewport rather than assuming a head-unit resolution.

The current code has no PNG/manifest loader or verified integration of assets/wallpapers. The listed existing helper functions are not proof of a successful APK build. See [production plan](wallpapers/PRODUCTION-PLAN.md) and [audit](wallpapers/AUDIT-2026-11-22.md).

Detailed target architecture, product screens and integrations: [PRODUCT-SPEC.md](PRODUCT-SPEC.md). Independent production and capability gates: [PRODUCTION-PLAN.md](wallpapers/PRODUCTION-PLAN.md).

## Design constraint
Wallpaper changes must never obscure navigation, media controls, or warnings. No flashing, rapid motion, or interaction with the scenery while driving.
