package org.opencarproject.launcher.core.pure

/**
 * Screen mirroring geometry: the phone screen is scaled to fit the car surface keeping its
 * aspect ratio and centred (bars on the sides or top/bottom). Maps a tap on the car surface to
 * the phone screen; `null` when the tap lands on a bar.
 */
object MirrorMapping {
    data class Fit(val scale: Float, val offsetX: Float, val offsetY: Float)

    fun fit(carWidth: Int, carHeight: Int, phoneWidth: Int, phoneHeight: Int): Fit {
        val scale = minOf(carWidth.toFloat() / phoneWidth, carHeight.toFloat() / phoneHeight)
        return Fit(scale, (carWidth - phoneWidth * scale) / 2f, (carHeight - phoneHeight * scale) / 2f)
    }

    fun toPhone(x: Float, y: Float, carWidth: Int, carHeight: Int, phoneWidth: Int, phoneHeight: Int): Pair<Float, Float>? {
        if (carWidth <= 0 || carHeight <= 0 || phoneWidth <= 0 || phoneHeight <= 0) return null
        val f = fit(carWidth, carHeight, phoneWidth, phoneHeight)
        val px = (x - f.offsetX) / f.scale
        val py = (y - f.offsetY) / f.scale
        if (px < 0f || py < 0f || px > phoneWidth || py > phoneHeight) return null
        return px to py
    }
}
