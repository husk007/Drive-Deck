package org.opencarproject.launcher.car

import android.content.Context
import android.os.Build
import org.opencarproject.launcher.core.model.AccentColor
import org.opencarproject.launcher.core.pure.CarAccentColors

/**
 * The accent of the car screen, following the launcher's "Accent color" setting (also "Material
 * You" wallpaper colors on Android 12+). Painters read [color] when they draw.
 */
object CarAccent {
    @Volatile var color: Int = CarAccentColors.DEFAULT
        private set

    /** Returns true if the color changed (the screen then needs a redraw). */
    fun update(context: Context, accent: AccentColor): Boolean {
        val next = of(context, accent)
        if (next == color) return false
        color = next
        return true
    }

    fun of(context: Context, accent: AccentColor): Int = when {
        accent == AccentColor.DYNAMIC && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S ->
            runCatching { context.getColor(android.R.color.system_accent1_200) }.getOrDefault(CarAccentColors.DEFAULT)
        else -> CarAccentColors.accent(accent.hue)
    }

    val button: Int get() = CarAccentColors.button(color)
    val ring: Int get() = CarAccentColors.ring(color)
}
