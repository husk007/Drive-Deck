# DriveDeck — dynamic wallpaper implementation status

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

## Implementation plan
1. Connect the existing Open Car Project WeatherSource to wallpaper environment; distinguish missing observations from clear skies, cache with timestamp, and limit API calls.
2. Add lightweight low-contrast animation layers, throttled while driving and disabled in reduced-motion mode.
3. Replace generic CITY rectangles with landmark-specific vector/image assets, starting with Zyrardow's red-brick industrial architecture; validate landmark accuracy.
4. Build test APK through GitHub Actions; inspect compilation logs and fix failures.
5. Test in a parked Toyota Corolla, measure actual Android Auto viewport and touch targets.

## Design constraint
Wallpaper changes must never obscure navigation, media controls, or warnings. No flashing, rapid motion, or interaction with the scenery while driving.
