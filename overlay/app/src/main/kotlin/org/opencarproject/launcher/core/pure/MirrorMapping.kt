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

    /**
     * Where to put the 1x1 keep-awake pixel so nobody can see it: the centre of the camera
     * cut-out (the screen shows nothing there), the largest one if several; without a cut-out
     * the top-left corner (under the status bar and the rounded screen corner).
     * Rects are [left, top, right, bottom] in screen pixels of the current rotation.
     */
    fun hiddenPixelSpot(cutouts: List<IntArray>): Pair<Int, Int> {
        val rect = cutouts.filter { it.size == 4 && it[2] > it[0] && it[3] > it[1] }
            .maxByOrNull { (it[2] - it[0]) * (it[3] - it[1]) } ?: return 0 to 0
        return (rect[0] + rect[2]) / 2 to (rect[1] + rect[3]) / 2
    }
}
