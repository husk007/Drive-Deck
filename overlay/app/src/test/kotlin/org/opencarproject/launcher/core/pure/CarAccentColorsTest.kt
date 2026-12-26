package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class CarAccentColorsTest {
    private fun r(c: Int) = (c shr 16) and 0xFF
    private fun g(c: Int) = (c shr 8) and 0xFF
    private fun b(c: Int) = c and 0xFF

    @Test fun accentFollowsTheSettingHue() {
        assertEquals(CarAccentColors.DEFAULT, CarAccentColors.accent(null))
        val orange = CarAccentColors.accent(28f)
        assertTrue(r(orange) > g(orange) && g(orange) > b(orange))
        val teal = CarAccentColors.accent(175f)
        assertTrue(g(teal) > r(teal))
        // Readable on the dark cards (black at ~65% over the wallpaper).
        assertTrue(AccentPalette.contrast(orange, 0xFF1A1A1A.toInt()) >= 4.5)
    }

    @Test fun buttonIsOnlyGentlyTinted() {
        val accent = CarAccentColors.accent(5f)
        val button = CarAccentColors.button(accent)
        assertNotEquals(0xFF3A4350.toInt(), button)
        assertTrue(r(button) in 0x3A..r(accent))
        assertEquals(0x99, (CarAccentColors.ring(accent) ushr 24) and 0xFF)
        assertEquals(0xFF7F7F7F.toInt(), CarAccentColors.blend(0xFF000000.toInt(), 0xFFFFFFFF.toInt(), 0.5f))
    }
}
