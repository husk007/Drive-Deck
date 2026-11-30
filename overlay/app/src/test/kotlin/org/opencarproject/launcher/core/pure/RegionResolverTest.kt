package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Test

class RegionResolverTest {
    @Test fun citiesTakePrecedenceOverLandscapes() {
        assertEquals("WARSAW", RegionResolver.resolve(52.2297, 21.0122).id)
        assertEquals("GDANSK", RegionResolver.resolve(54.3520, 18.6466).id)
        assertEquals("KRAKOW", RegionResolver.resolve(50.0647, 19.9450).id)
    }

    @Test fun recognisesCharacteristicPolishRegions() {
        assertEquals(LandscapeKind.SEA, RegionResolver.resolve(54.61, 18.80).kind)
        assertEquals(LandscapeKind.LAKES, RegionResolver.resolve(53.78, 21.55).kind)
        assertEquals(LandscapeKind.MOUNTAINS, RegionResolver.resolve(49.30, 19.95).kind)
    }

    @Test fun hasSafeOfflineFallback() {
        assertEquals(RegionResolver.DEFAULT, RegionResolver.resolve(null, null))
        assertEquals(RegionResolver.DEFAULT, RegionResolver.resolve(48.0, 11.0))
        assertEquals(RegionResolver.DEFAULT, RegionResolver.resolve(Double.NaN, 19.0))
    }

    @Test fun townsAroundZyrardowAreSeparateScenes() {
        assertEquals("ZYRARDOW", RegionResolver.resolve(52.0488, 20.4459).id)
        assertEquals("WISKITKI", RegionResolver.resolve(52.0880, 20.3897).id)
        assertEquals("MSZCZONOW", RegionResolver.resolve(51.9737, 20.5221).id)
        assertEquals("GRODZISK_MAZOWIECKI", RegionResolver.resolve(52.1099, 20.6292).id)
        assertEquals("SKIERNIEWICE", RegionResolver.resolve(51.9547, 20.1585).id)
        // Between Żyrardów and Wiskitki the zones touch: the nearer town wins.
        assertEquals("WISKITKI", RegionResolver.resolve(52.0800, 20.4000).id)
        assertEquals("ZYRARDOW", RegionResolver.resolve(52.0600, 20.4300).id)
        // Open country between the towns: Mazowsze, so leaving a town is visible.
        assertEquals("MAZOVIA", RegionResolver.resolve(52.0790, 20.5400).id)
        assertEquals("MAZOVIA", RegionResolver.resolve(52.0000, 20.3000).id)
        // Grodzisk is not swallowed by the large Warsaw zone.
        assertEquals("GRODZISK_MAZOWIECKI", RegionResolver.resolve(52.1150, 20.6400).id)
    }
}

