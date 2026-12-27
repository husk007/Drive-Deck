package org.opencarproject.launcher.core.pure

/**
 * Accent colors of the car screen, from the launcher's accent setting. The car screen is always
 * dark, so the dark-theme tones are used: light accent text on dark cards.
 */
object CarAccentColors {
    /** The launcher's original blue (dark theme primary), also used for "Material You" fallback. */
    const val DEFAULT: Int = 0xFF8CD0FF.toInt()

    private const val BUTTON_BASE: Int = 0xFF3A4350.toInt()

    /** Accent for a setting's hue; `null` (original blue or a custom palette) = [DEFAULT]. */
    fun accent(hue: Float?): Int = hue?.let { AccentPalette.tones(it, dark = true).primary } ?: DEFAULT

    /** Round button fill: the neutral grey, gently tinted with [accent]. */
    fun button(accent: Int): Int = blend(BUTTON_BASE, accent, 0.3f)

    /** Thin ring around a button: [accent] at 60% opacity. */
    fun ring(accent: Int): Int = (accent and 0x00FFFFFF) or (0x99 shl 24)

    /** Opaque mix of two ARGB colors, [t] = share of [b]. */
    fun blend(a: Int, b: Int, t: Float): Int {
        fun ch(shift: Int) = (((a shr shift) and 0xFF) * (1 - t) + ((b shr shift) and 0xFF) * t).toInt().coerceIn(0, 255)
        return (0xFF shl 24) or (ch(16) shl 16) or (ch(8) shl 8) or ch(0)
    }
}
