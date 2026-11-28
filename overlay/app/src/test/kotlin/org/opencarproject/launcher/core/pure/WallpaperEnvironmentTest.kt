package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

class WallpaperEnvironmentTest {
    @Test fun polishSeasons() {
        assertEquals(Season.AUTUMN, WallpaperEnvironmentResolver.season(LocalDate.of(2026, 11, 21)))
        assertEquals(Season.WINTER, WallpaperEnvironmentResolver.season(LocalDate.of(2026, 12, 21)))
        assertEquals(Season.SPRING, WallpaperEnvironmentResolver.season(LocalDate.of(2026, 4, 1)))
    }

    @Test fun weatherCodes() {
        assertEquals(SkyCondition.CLEAR, WallpaperEnvironmentResolver.fromWmoCode(0))
        assertEquals(SkyCondition.RAIN, WallpaperEnvironmentResolver.fromWmoCode(63))
        assertEquals(SkyCondition.SNOW, WallpaperEnvironmentResolver.fromWmoCode(75))
        assertEquals(SkyCondition.STORM, WallpaperEnvironmentResolver.fromWmoCode(95))
        assertEquals(SkyCondition.DRIZZLE, WallpaperEnvironmentResolver.fromWmoCode(53))
        assertEquals(SkyCondition.CLOUDY, WallpaperEnvironmentResolver.fromWmoCode(3))
    }

    @Test fun missingOrUnknownWeatherIsNeverClear() {
        assertEquals(SkyCondition.UNKNOWN, WallpaperEnvironmentResolver.fromWmoCode(null))
        assertEquals(SkyCondition.UNKNOWN, WallpaperEnvironmentResolver.fromWmoCode(42))
        assertEquals(SkyCondition.UNKNOWN, WallpaperEnvironmentResolver.resolve(Instant.EPOCH, ZoneId.of("UTC"), null).sky)
    }

    @Test fun moonIlluminationIsBounded() {
        val now = Instant.parse("2026-11-21T22:38:00Z")
        assertTrue(WallpaperEnvironmentResolver.illumination(now) in 0.0..1.0)
        val env = WallpaperEnvironmentResolver.resolve(now, ZoneId.of("Europe/Warsaw"), null)
        assertEquals(23, env.hour)
        assertEquals(Season.AUTUMN, env.season)
    }

    @Test fun includesZyrardow() {
        assertEquals("ZYRARDOW", RegionResolver.resolve(52.0488, 20.4459).id)
    }
}
