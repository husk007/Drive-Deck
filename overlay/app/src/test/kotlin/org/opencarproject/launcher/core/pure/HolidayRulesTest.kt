package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

class HolidayRulesTest {
    private fun on(y: Int, m: Int, d: Int) = HolidayRules.holiday(LocalDate.of(y, m, d))

    @Test fun christmasPeriodRunsFrom20DecemberTo6JanuaryAroundNewYear() {
        assertNull(on(2026, 12, 19))
        assertEquals(Holiday.CHRISTMAS, on(2026, 12, 20))
        assertEquals(Holiday.CHRISTMAS, on(2026, 12, 24))
        assertEquals(Holiday.CHRISTMAS, on(2026, 12, 30))
        assertEquals(Holiday.NEW_YEAR, on(2026, 12, 31))
        assertEquals(Holiday.NEW_YEAR, on(2027, 1, 1))
        assertEquals(Holiday.CHRISTMAS, on(2027, 1, 2))
        assertEquals(Holiday.CHRISTMAS, on(2027, 1, 6))
        assertNull(on(2027, 1, 7))
        assertEquals(Holiday.CHRISTMAS, on(2026, 12, 6)) // Mikołajki
        assertTrue(HolidayRules.isChristmas(LocalDate.of(2026, 12, 24)))
        assertFalse(HolidayRules.isChristmas(LocalDate.of(2026, 7, 24)))
    }

    @Test fun easterAndFatThursdayMoveWithEaster() {
        assertEquals(LocalDate.of(2026, 4, 5), HolidayRules.easter(2026))
        assertEquals(LocalDate.of(2027, 3, 28), HolidayRules.easter(2027))
        assertEquals(LocalDate.of(2024, 3, 31), HolidayRules.easter(2024))
        assertEquals(LocalDate.of(2025, 4, 20), HolidayRules.easter(2025))
        assertEquals(Holiday.EASTER, on(2026, 4, 4))
        assertEquals(Holiday.EASTER, on(2026, 4, 6))
        assertNull(on(2026, 4, 7))
        assertEquals(Holiday.FAT_THURSDAY, on(2026, 2, 12))
        assertEquals(Holiday.FAT_THURSDAY, on(2027, 2, 4))
        assertEquals(Holiday.FAT_THURSDAY, on(2025, 2, 27))
    }

    @Test fun fixedDaysOfTheYear() {
        assertEquals(Holiday.VALENTINES, on(2027, 2, 14))
        assertEquals(Holiday.WOMENS_DAY, on(2027, 3, 8))
        assertEquals(Holiday.FLAGS, on(2027, 5, 1))
        assertEquals(Holiday.FLAGS, on(2027, 5, 3))
        assertNull(on(2027, 5, 4))
        assertEquals(Holiday.MOTHERS_DAY, on(2027, 5, 26))
        assertEquals(Holiday.CHILDRENS_DAY, on(2027, 6, 1))
        assertEquals(Holiday.HALLOWEEN, on(2027, 10, 31))
        assertEquals(Holiday.FLAGS, on(2027, 11, 11))
        assertNull(on(2027, 11, 1)) // All Saints' Day stays a regular day: no festive picture
    }

    private fun resolve(settings: DriveDeckSettings, today: Holiday?, located: RegionalScene?) = DriveDeckRules.resolve(
        settings, located, DayPhase.NIGHT, Season.WINTER, SkyCondition.CLEAR, WeatherFreshness.LIVE, today = today,
    )

    @Test fun festiveSceneKeepsThePlaceAndCanBeSwitchedOff() {
        val place = RegionResolver.ALL_SCENES.first()
        val on = resolve(DriveDeckSettings(), Holiday.CHRISTMAS, place)
        assertEquals(Holiday.CHRISTMAS, on.holiday)
        assertEquals(place, on.scene) // place name, weather and news still follow the location
        assertTrue(resolve(DriveDeckSettings(manualSceneId = place.id), Holiday.EASTER, null).festive)
        assertTrue(resolve(DriveDeckSettings(), Holiday.HALLOWEEN, null).festive) // no location at all
        assertFalse(resolve(DriveDeckSettings(showFestive = false), Holiday.CHRISTMAS, place).festive)
        assertFalse(resolve(DriveDeckSettings(), null, place).festive)
    }

    @Test fun demoShowsAnOccasionOnAnyDay() {
        val demo = resolve(DriveDeckSettings(demoHoliday = Holiday.VALENTINES), null, null)
        assertEquals(Holiday.VALENTINES, demo.holiday)
        assertEquals(Holiday.FLAGS, resolve(DriveDeckSettings(showFestive = false, demoHoliday = Holiday.FLAGS), Holiday.CHRISTMAS, null).holiday)
        assertTrue(DriveDeckSettings(demoHoliday = Holiday.EASTER).isDemo)
        assertNull(DriveDeckSettings(demoHoliday = Holiday.EASTER).withoutDemo().demoHoliday)
    }
}
