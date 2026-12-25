package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

class HolidayRulesTest {
    @Test fun christmasPeriodRunsFrom20DecemberTo6January() {
        assertFalse(HolidayRules.isChristmas(LocalDate.of(2026, 12, 19)))
        assertTrue(HolidayRules.isChristmas(LocalDate.of(2026, 12, 20)))
        assertTrue(HolidayRules.isChristmas(LocalDate.of(2026, 12, 24)))
        assertTrue(HolidayRules.isChristmas(LocalDate.of(2026, 12, 31)))
        assertTrue(HolidayRules.isChristmas(LocalDate.of(2027, 1, 1)))
        assertTrue(HolidayRules.isChristmas(LocalDate.of(2027, 1, 6)))
        assertFalse(HolidayRules.isChristmas(LocalDate.of(2027, 1, 7)))
        assertFalse(HolidayRules.isChristmas(LocalDate.of(2026, 7, 24)))
    }

    private fun resolve(settings: DriveDeckSettings, festive: Boolean, located: RegionalScene?) = DriveDeckRules.resolve(
        settings, located, DayPhase.NIGHT, Season.WINTER, SkyCondition.CLEAR, WeatherFreshness.LIVE, festivePeriod = festive,
    )

    @Test fun festiveSceneKeepsThePlaceAndCanBeSwitchedOff() {
        val place = RegionResolver.ALL_SCENES.first()
        val on = resolve(DriveDeckSettings(), true, place)
        assertTrue(on.festive)
        assertEquals(place, on.scene) // place name, weather and news still follow the location
        assertTrue(resolve(DriveDeckSettings(manualSceneId = place.id), true, null).festive)
        assertTrue(resolve(DriveDeckSettings(), true, null).festive) // no location at all
        assertFalse(resolve(DriveDeckSettings(showFestive = false), true, place).festive)
        assertFalse(resolve(DriveDeckSettings(), false, place).festive)
    }
}
