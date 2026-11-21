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
}
