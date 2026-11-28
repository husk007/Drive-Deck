package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.Duration
import java.time.Instant

/** Ephemeris checked against independent, well-known events (not against itself). */
class AstronomyTest {
    private val warsawLat = 52.23
    private val warsawLon = 21.01

    private fun maxSunAltitude(day: String): Double {
        val start = Instant.parse(day + "T06:00:00Z")
        return (0..360).maxOf { Astronomy.compute(start.plus(Duration.ofMinutes(it.toLong())), warsawLat, warsawLon).sunAltitude }
    }

    @Test fun solsticeAndEquinoxNoonAltitudeInWarsaw() {
        // 90 - latitude + declination: +23.44 at the June solstice, about 0 at the March equinox.
        assertEquals(90 - warsawLat + 23.44, maxSunAltitude("2026-06-21"), 0.3)
        assertEquals(90 - warsawLat, maxSunAltitude("2026-03-20"), 0.7)
        assertEquals(90 - warsawLat - 23.44, maxSunAltitude("2026-12-21"), 0.3)
    }

    @Test fun sunRisesInTheEastAndSetsInTheWest() {
        val morning = Astronomy.compute(Instant.parse("2026-06-21T03:30:00Z"), warsawLat, warsawLon)
        val evening = Astronomy.compute(Instant.parse("2026-06-21T18:30:00Z"), warsawLat, warsawLon)
        assertTrue(morning.sunAzimuth in 30.0..90.0)
        assertTrue(evening.sunAzimuth in 270.0..330.0)
        assertEquals(DayPhase.DAY, Astronomy.dayPhase(Astronomy.compute(Instant.parse("2026-06-21T10:00:00Z"), warsawLat, warsawLon)))
        assertEquals(DayPhase.NIGHT, Astronomy.dayPhase(Astronomy.compute(Instant.parse("2026-12-21T22:00:00Z"), warsawLat, warsawLon)))
    }

    @Test fun lunarEclipseIsFullMoonAndSolarEclipseIsNewMoon() {
        // Total lunar eclipse 2000-01-21 04:44 UTC: Moon opposite the Sun.
        val lunar = Astronomy.compute(Instant.parse("2000-01-21T04:44:00Z"))
        assertTrue("illumination ${lunar.moonIllumination}", lunar.moonIllumination > 0.999)
        assertEquals(LunarPhase.FULL, Astronomy.phase(lunar))
        // Total solar eclipse 2017-08-21 18:26 UTC: Moon in front of the Sun.
        val solar = Astronomy.compute(Instant.parse("2017-08-21T18:26:00Z"))
        assertTrue("illumination ${solar.moonIllumination}", solar.moonIllumination < 0.001)
        assertEquals(LunarPhase.NEW, Astronomy.phase(solar))
    }

    @Test fun publishedFullAndNewMoons() {
        // Full Moon 2024-01-25 17:54 UTC, new Moon 2024-01-11 11:57 UTC, first quarter 2024-01-18 03:53 UTC.
        assertEquals(180.0, Astronomy.compute(Instant.parse("2024-01-25T17:54:00Z")).moonAge, 1.0)
        val newMoon = Astronomy.compute(Instant.parse("2024-01-11T11:57:00Z")).moonAge
        assertTrue("age $newMoon", newMoon < 1.0 || newMoon > 359.0)
        val quarter = Astronomy.compute(Instant.parse("2024-01-18T03:53:00Z"))
        assertEquals(90.0, quarter.moonAge, 1.0)
        assertEquals(0.5, quarter.moonIllumination, 0.02)
        assertTrue(quarter.waxing)
    }

    @Test fun waxingMoonInTheEveningIsLitFromTheWest() {
        // Evening after first quarter: the Sun has set in the west (screen right), so the
        // bright limb of the Moon points right on a south-facing wallpaper.
        val evening = Astronomy.compute(Instant.parse("2024-01-18T16:30:00Z"), warsawLat, warsawLon)
        assertTrue("moon altitude ${evening.moonAltitude}", evening.moonAltitude > 20)
        val angle = Math.toRadians(evening.moonBrightLimbScreenAngle)
        assertTrue("angle ${evening.moonBrightLimbScreenAngle}", kotlin.math.cos(angle) > 0.5)
        // Morning before last quarter: Sun rising in the east, bright limb points left.
        val morning = Astronomy.compute(Instant.parse("2024-02-02T06:00:00Z"), warsawLat, warsawLon)
        assertTrue(morning.moonAltitude > 5)
        assertTrue("angle ${morning.moonBrightLimbScreenAngle}", kotlin.math.cos(Math.toRadians(morning.moonBrightLimbScreenAngle)) < -0.3)
    }

    @Test fun screenMappingForASouthFacingView() {
        val south = assertNotNullAnd(Astronomy.toScreen(30.0, 180.0, 0.66f))
        assertEquals(0.5f, south.x, 0.001f)
        assertTrue(south.y < 0.66f)
        val east = assertNotNullAnd(Astronomy.toScreen(10.0, 95.0, 0.66f))
        assertTrue(east.x < 0.1f) // east = left
        val west = assertNotNullAnd(Astronomy.toScreen(10.0, 265.0, 0.66f))
        assertTrue(west.x > 0.9f) // west = right
        assertNull(Astronomy.toScreen(-5.0, 180.0, 0.66f)) // below the horizon
        assertNull(Astronomy.toScreen(40.0, 0.0, 0.66f)) // behind the viewer (north)
        assertTrue(assertNotNullAnd(Astronomy.toScreen(89.0, 180.0, 0.66f)).y > 0f)
    }

    @Test fun environmentUsesTheEphemeris() {
        val env = WallpaperEnvironmentResolver.resolve(Instant.parse("2000-01-21T04:44:00Z"), java.time.ZoneId.of("UTC"), null)
        assertEquals(LunarPhase.FULL, env.phase)
        assertNotNull(env.bodies)
    }

    private fun <T> assertNotNullAnd(value: T?): T {
        assertNotNull(value)
        return value!!
    }
}
