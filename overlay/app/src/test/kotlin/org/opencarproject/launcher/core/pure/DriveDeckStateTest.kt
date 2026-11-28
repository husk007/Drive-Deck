package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.opencarproject.launcher.core.model.WeatherCondition

class DriveDeckStateTest {
    // A late-November Polish day: about 8 h 10 min of daylight.
    private val sunrise = 1_795_850_000L // any fixed pair works; checks below are relative
    private val sunset = sunrise + 8 * 3600 + 10 * 60

    @Test fun dayPhaseFollowsTheSun() {
        assertEquals(DayPhase.DAWN, DriveDeckRules.dayPhase(sunrise - 20 * 60, sunrise, sunset, 0))
        assertEquals(DayPhase.DAWN, DriveDeckRules.dayPhase(sunrise + 30 * 60, sunrise, sunset, 0))
        assertEquals(DayPhase.DAY, DriveDeckRules.dayPhase(sunrise + 4 * 3600, sunrise, sunset, 0))
        assertEquals(DayPhase.DUSK, DriveDeckRules.dayPhase(sunset - 30 * 60, sunrise, sunset, 0))
        assertEquals(DayPhase.DUSK, DriveDeckRules.dayPhase(sunset + 30 * 60, sunrise, sunset, 0))
        assertEquals(DayPhase.NIGHT, DriveDeckRules.dayPhase(sunset + 3 * 3600, sunrise, sunset, 12))
    }

    @Test fun dayPhaseStillWorksOnLaterDays() {
        val nextDayNoon = sunrise + 24 * 3600 + 4 * 3600
        assertEquals(DayPhase.DAY, DriveDeckRules.dayPhase(nextDayNoon, sunrise, sunset, 0))
        val nextNight = sunset + 2 * 24 * 3600 + 4 * 3600
        assertEquals(DayPhase.NIGHT, DriveDeckRules.dayPhase(nextNight, sunrise, sunset, 12))
    }

    @Test fun withoutSunTimesTheClockDecides() {
        assertEquals(DayPhase.NIGHT, DriveDeckRules.dayPhase(0, null, null, 23))
        assertEquals(DayPhase.DAY, DriveDeckRules.dayPhase(0, null, sunset, 12))
        assertEquals(DayPhase.DAWN, DriveDeckRules.dayPhase(0, sunset, sunrise, 6)) // inverted = garbage
    }

    @Test fun weatherFreshness() {
        val now = 10_000_000_000L
        assertEquals(WeatherFreshness.UNAVAILABLE, DriveDeckRules.freshness(null, now))
        assertEquals(WeatherFreshness.LIVE, DriveDeckRules.freshness(now - 60_000, now))
        assertEquals(WeatherFreshness.STALE, DriveDeckRules.freshness(now - 2 * 3600_000L, now))
        assertEquals(WeatherFreshness.UNAVAILABLE, DriveDeckRules.freshness(now - 7 * 3600_000L, now))
        assertEquals(WeatherFreshness.STALE, DriveDeckRules.freshness(now + 60_000, now))
    }

    @Test fun upstreamConditionsMapWithoutFakeClearSky() {
        assertEquals(SkyCondition.STORM, DriveDeckRules.sky(WeatherCondition.THUNDERSTORM))
        assertEquals(SkyCondition.DRIZZLE, DriveDeckRules.sky(WeatherCondition.DRIZZLE))
        assertEquals(SkyCondition.UNKNOWN, DriveDeckRules.sky(WeatherCondition.UNKNOWN))
        assertEquals(SkyCondition.UNKNOWN, DriveDeckRules.sky(null))
        WeatherCondition.entries.forEach { DriveDeckRules.sky(it) } // exhaustive, no crash
    }

    @Test fun manualSceneWinsThenLocationThenFallback() {
        val krakow = RegionResolver.resolve(50.0647, 19.9450)
        assertEquals("ZYRARDOW" to SceneSource.MANUAL,
            DriveDeckRules.scene("ZYRARDOW", krakow).let { it.first.id to it.second })
        assertEquals(krakow to SceneSource.LOCATION, DriveDeckRules.scene(null, krakow))
        assertEquals(krakow to SceneSource.LOCATION, DriveDeckRules.scene("NO_SUCH_SCENE", krakow))
        assertEquals(RegionResolver.DEFAULT to SceneSource.FALLBACK, DriveDeckRules.scene(null, null))
        assertEquals(RegionResolver.DEFAULT to SceneSource.FALLBACK, DriveDeckRules.scene("", RegionResolver.DEFAULT))
    }

    @Test fun demoOverridesAreExplicit() {
        val auto = DriveDeckRules.resolve(DriveDeckSettings(), null, DayPhase.DAY, Season.AUTUMN,
            SkyCondition.RAIN, WeatherFreshness.LIVE)
        assertFalse(auto.isDemo)
        assertEquals(SkyCondition.RAIN, auto.sky)
        assertEquals(WeatherFreshness.LIVE, auto.weatherFreshness)

        val demo = DriveDeckRules.resolve(
            DriveDeckSettings(demoDayPhase = DayPhase.NIGHT, demoSeason = Season.WINTER, demoSky = SkyCondition.SNOW),
            null, DayPhase.DAY, Season.AUTUMN, SkyCondition.RAIN, WeatherFreshness.LIVE)
        assertTrue(demo.isDemo)
        assertEquals(DayPhase.NIGHT, demo.dayPhase)
        assertEquals(Season.WINTER, demo.season)
        assertEquals(SkyCondition.SNOW, demo.sky)
        assertEquals(WeatherFreshness.DEMO, demo.weatherFreshness)
        assertFalse(DriveDeckSettings(demoSky = SkyCondition.FOG).withoutDemo().isDemo)
    }

    @Test fun tooOldWeatherIsNotDrawn() {
        val state = DriveDeckRules.resolve(DriveDeckSettings(), null, DayPhase.DAY, Season.SUMMER,
            SkyCondition.CLEAR, WeatherFreshness.UNAVAILABLE)
        assertEquals(SkyCondition.UNKNOWN, state.sky)
    }

    @Test fun storedEnumsAreParsedTolerantly() {
        assertEquals(Season.WINTER, DriveDeckRules.parse<Season>("WINTER"))
        assertNull(DriveDeckRules.parse<Season>(""))
        assertNull(DriveDeckRules.parse<Season>(null))
        assertNull(DriveDeckRules.parse<Season>("MONSOON"))
    }

    @Test fun everySceneHasANameAndIsSelectable() {
        val ids = RegionResolver.ALL_SCENES.map { it.id }
        assertEquals(ids.size, ids.toSet().size)
        assertTrue("ZYRARDOW" in ids && "MASURIA" in ids && "POLAND" in ids)
        RegionResolver.ALL_SCENES.forEach {
            assertTrue(it.id, SceneNames.of(it.id) != it.id)
            assertEquals(it, RegionResolver.byId(it.id))
        }
        assertNull(RegionResolver.byId("  "))
    }
}
