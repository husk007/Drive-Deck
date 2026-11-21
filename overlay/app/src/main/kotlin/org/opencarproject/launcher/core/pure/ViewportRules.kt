package org.opencarproject.launcher.core.pure

/**
 * Uses the app's actual viewport, not the Toyota model year or diagonal inches.
 * Width/height are pixels and dpi is supplied by the display hosting this view.
 */
data class ViewportLayout(
    val widthDp: Float,
    val heightDp: Float,
    val suggestedColumns: Int,
    val compact: Boolean,
    val edgePaddingDp: Int,
    val minimumTouchDp: Int,
    val horizonFraction: Float
)

object ViewportRules {
    fun fromPixels(widthPx: Int, heightPx: Int, dpi: Int): ViewportLayout {
        val safeDpi = dpi.takeIf { it in 80..1000 } ?: 160
        val width = widthPx.coerceAtLeast(1) * 160f / safeDpi
        val height = heightPx.coerceAtLeast(1) * 160f / safeDpi
        val compact = width < 640f || height < 360f
        val columns = when {
            width < 600f -> 2
            width < 930f -> 3
            else -> 4
        }
        return ViewportLayout(
            widthDp = width,
            heightDp = height,
            suggestedColumns = columns,
            compact = compact,
            edgePaddingDp = if (compact) 12 else 16,
            minimumTouchDp = 48,
            horizonFraction = if (height < 400f) 0.74f else 0.66f
        )
    }
}
