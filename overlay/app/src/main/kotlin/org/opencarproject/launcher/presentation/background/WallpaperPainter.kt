package org.opencarproject.launcher.presentation.background

import android.graphics.Bitmap
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ColorMatrix
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.rotate
import org.opencarproject.launcher.core.pure.Astronomy
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.SkyPoint
import org.opencarproject.launcher.core.pure.LandscapeKind
import org.opencarproject.launcher.core.pure.Placement
import org.opencarproject.launcher.core.pure.SceneArt
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.SkyCondition
import org.opencarproject.launcher.core.pure.WallpaperEnvironment
import org.opencarproject.launcher.core.pure.WallpaperState
import kotlin.random.Random

/** Bitmaps converted once for Compose drawing. */
class PreparedArt private constructor(
    val sky: ImageBitmap?,
    val foreground: ImageBitmap?,
    val moon: ImageBitmap?,
    val moonHalo: ImageBitmap?,
    /** Per column (96 across), the first opaque row of the foreground as a fraction of its height. */
    val skyline: FloatArray?,
) {
    constructor(sky: Bitmap?, foreground: Bitmap?, moon: Bitmap? = null, moonHalo: Bitmap? = null) : this(
        sky?.asImageBitmap(), foreground?.asImageBitmap(), moon?.asImageBitmap(), moonHalo?.asImageBitmap(),
        foreground?.let(::skylineOf),
    )

    /** Same sky and Moon textures, no landscape (for the festive scene, drawn as vectors). */
    fun withoutForeground(): PreparedArt = PreparedArt(sky, null, moon, moonHalo, null)
}

/** Where the painted foreground starts in each column: the open sky lies above it. */
private fun skylineOf(bitmap: Bitmap): FloatArray {
    val w = 96
    val h = 54
    val small = Bitmap.createScaledBitmap(bitmap, w, h, true)
    val pixels = IntArray(w * h)
    small.getPixels(pixels, 0, w, 0, 0, w, h)
    return FloatArray(w) { x ->
        var y = 0
        while (y < h && (pixels[y * w + x] ushr 24) < 128) y++
        y.toFloat() / h
    }
}

/** Where and how large a sky body is drawn. */
private data class SkySpot(val center: Offset, val radius: Float)

/**
 * Places a sky body in the open sky of the current scene. Its direction comes from [point] (east
 * left, west right) and the altitude is scaled into the sky above the local skyline. First it
 * looks up to ±12% sideways; if there is no room there (e.g. Tatry, where the peaks fill most of
 * the frame) it moves to the nearest place across the whole width where the sky is visible,
 * shrinking the disc to at most 70% when the sky band is narrow. `null` only if the scene shows
 * no usable sky at all. Without a painted foreground the plain horizon mapping is used.
 */
private fun DrawScope.placeInSky(point: SkyPoint, altitude: Double, art: PreparedArt?, radius: Float): SkySpot? {
    val foreground = art?.foreground
    val skyline = art?.skyline
    if (foreground == null || skyline == null) return SkySpot(Offset(point.x * size.width, point.y * size.height), radius)
    val p = SceneArt.coverBottom(foreground.width, foreground.height, size.width, size.height)
    fun skyBottom(x: Float): Float {
        val column = ((x - p.left) / p.width * skyline.size).toInt().coerceIn(0, skyline.size - 1)
        return p.top + skyline[column] * p.height
    }
    fun clearance(x: Float, r: Float) = minOf(skyBottom(x - r), skyBottom(x), skyBottom(x + r)) - r * 1.3f
    fun fits(x: Float, r: Float) = clearance(x, r) - r * 1.3f >= r * 0.8f

    val baseX = point.x * size.width
    for (scale in floatArrayOf(1f, 0.85f, 0.7f)) {
        val r = radius * scale
        val margin = r * 1.5f
        // Nearby first (keeps the real direction), then the closest open sky anywhere.
        val candidates = (-12..12).map { baseX + it * 0.01f * size.width } + (0..100).map { it * 0.01f * size.width }
        val x = candidates
            .map { it.coerceIn(margin, size.width - margin) }
            .filter { fits(it, r) }
            .minByOrNull { kotlin.math.abs(it - baseX) - clearance(it, r) * 0.25f } ?: continue
        val bottom = clearance(x, r)
        val top = r * 1.3f
        val y = bottom - (bottom - top) * (altitude.coerceIn(0.0, 75.0) / 75.0).toFloat()
        return SkySpot(Offset(x, y), r)
    }
    return null
}

private data class SceneryColors(val skyTop: Color, val skyBottom: Color, val land: Color, val accent: Color)

private fun colors(phase: DayPhase): SceneryColors = when (phase) {
    DayPhase.DAWN -> SceneryColors(Color(0xFF26334D), Color(0xFF745B64), Color(0xFF243847), Color(0xFF8DA7B5))
    DayPhase.DAY -> SceneryColors(Color(0xFF29445A), Color(0xFF587884), Color(0xFF243F48), Color(0xFF83A4AD))
    DayPhase.DUSK -> SceneryColors(Color(0xFF222943), Color(0xFF775261), Color(0xFF273140), Color(0xFF977C94))
    DayPhase.NIGHT -> SceneryColors(Color(0xFF0B1625), Color(0xFF263045), Color(0xFF131F2E), Color(0xFF4A627C))
}

// ---------------------------------------------------------------------------------------------
// Drawing. Everything is proportional to the Canvas and deterministic (fixed seeds), so the same
// state always gives the same static picture.
// ---------------------------------------------------------------------------------------------

private val SkyCondition.cloudiness: Float get() = when (this) {
    SkyCondition.CLEAR -> 0f
    SkyCondition.PARTLY_CLOUDY -> 0.15f
    SkyCondition.UNKNOWN -> 0.25f // neutral, deliberately not sunny
    SkyCondition.CLOUDY -> 0.45f
    SkyCondition.SNOW -> 0.5f
    SkyCondition.DRIZZLE -> 0.5f
    SkyCondition.FOG -> 0.55f
    SkyCondition.RAIN -> 0.6f
    SkyCondition.STORM -> 0.75f
}

private val SkyCondition.isClearish get() = this == SkyCondition.CLEAR || this == SkyCondition.PARTLY_CLOUDY
private val SkyCondition.isWet get() = this == SkyCondition.RAIN || this == SkyCondition.DRIZZLE || this == SkyCondition.STORM

/**
 * Draws one static wallpaper frame into any DrawScope (phone Compose Canvas or the car surface).
 * With [art] the painted sky/foreground replace the vector sky/landscape; celestial bodies,
 * clouds, precipitation, fog and the readability veil are drawn in both cases.
 */
internal fun DrawScope.drawWallpaper(
    state: WallpaperState,
    env: WallpaperEnvironment,
    horizonFraction: Float,
    art: PreparedArt? = null,
    veil: Boolean = true,
) {
    if (state.festive && art?.foreground != null) {
        drawWallpaper(state, env, horizonFraction, art.withoutForeground(), veil)
        return
    }
    val horizon = size.height * horizonFraction
    val base = seasonalColors(colors(state.dayPhase), state.season)
    val overcast = if (state.dayPhase == DayPhase.NIGHT) Color(0xFF1A2230) else Color(0xFF5E6872)
    val grey = state.sky.cloudiness
    val palette = base.copy(
        skyTop = lerp(base.skyTop, overcast, grey),
        skyBottom = lerp(base.skyBottom, overcast, grey),
        land = if (state.sky.isWet) lerp(base.land, Color.Black, 0.18f) else base.land,
    )
    val skyImage = art?.sky
    if (skyImage != null) {
        drawCover(skyImage, SceneArt.coverCenter(skyImage.width, skyImage.height, size.width, size.height))
        if (grey > 0f) drawRect(overcast.copy(alpha = grey * 0.85f))
    } else {
        drawRect(brush = Brush.verticalGradient(listOf(palette.skyTop, palette.skyBottom), endY = horizon * 1.1f))
    }

    if (state.sky.isClearish) {
        if (state.dayPhase == DayPhase.NIGHT) drawStars(horizon) else drawSun(state, env, horizonFraction, art)
        // The Moon also shows by day; drawn before the foreground, so buildings and hills hide it.
        drawMoon(state, env, horizonFraction, art)
    }
    drawClouds(state.sky, state.dayPhase, horizon)

    val foreground = art?.foreground
    val holiday = state.holiday
    if (holiday != null) {
        drawHolidayScene(holiday, horizon, state.dayPhase, state.season)
    } else if (foreground != null) {
        val tint = SceneArt.tint(state.dayPhase, state.sky)
        drawCover(
            foreground,
            SceneArt.coverBottom(foreground.width, foreground.height, size.width, size.height),
            ColorFilter.colorMatrix(ColorMatrix(SceneArt.colorMatrix(tint))),
        )
    } else {
        val lit = state.dayPhase == DayPhase.NIGHT || state.dayPhase == DayPhase.DUSK
        when (state.scene.kind) {
            LandscapeKind.SEA -> drawSea(horizon, palette)
            LandscapeKind.MOUNTAINS -> drawMountains(horizon, palette, snowCaps = state.season == Season.WINTER)
            LandscapeKind.LAKES -> drawLakes(horizon, palette)
            LandscapeKind.CITY -> drawCity(horizon, palette, state.scene.id, lit)
            LandscapeKind.FIELDS -> drawFields(horizon, palette)
        }
    }

    when (state.sky) {
        SkyCondition.FOG -> drawFog(horizon)
        SkyCondition.DRIZZLE -> drawRain(count = 70, lengthFactor = 0.022f, alpha = 0.22f, width = 1f)
        SkyCondition.RAIN -> drawRain(count = 150, lengthFactor = 0.04f, alpha = 0.30f, width = 1.4f)
        SkyCondition.STORM -> drawRain(count = 230, lengthFactor = 0.055f, alpha = 0.36f, width = 1.7f)
        SkyCondition.SNOW -> drawSnow()
        else -> Unit
    }
    // Festive decoration falling over the picture (Christmas: light snow unless it really snows).
    if (holiday != null) drawHolidayParticles(holiday, state.sky)

    // Readability veil: central icons/text must remain dominant over decoration.
    if (veil) {
        drawRect(
            brush = Brush.verticalGradient(
                listOf(Color.Black.copy(alpha = 0.38f), Color.Black.copy(alpha = 0.16f), Color.Black.copy(alpha = 0.38f)),
            ),
        )
    }
}

private fun DrawScope.drawCover(image: ImageBitmap, p: Placement, filter: ColorFilter? = null) {
    drawImage(
        image = image,
        srcOffset = IntOffset.Zero,
        srcSize = IntSize(image.width, image.height),
        dstOffset = IntOffset(p.left.toInt(), p.top.toInt()),
        dstSize = IntSize(kotlin.math.ceil(p.width).toInt() + 1, kotlin.math.ceil(p.height).toInt() + 1),
        colorFilter = filter,
        filterQuality = FilterQuality.Medium,
    )
}

private fun DrawScope.drawStars(horizon: Float) {
    val random = Random(7)
    repeat(90) {
        val x = random.nextFloat() * size.width
        val y = random.nextFloat() * horizon * 0.8f
        val r = minOf(size.width, size.height) * (0.0015f + random.nextFloat() * 0.0025f)
        drawCircle(Color.White.copy(alpha = 0.35f + random.nextFloat() * 0.45f), r, Offset(x, y))
    }
}

/** Sun at its real position (south-facing view); demo day without a visible Sun gets a fixed one. */
private fun DrawScope.drawSun(state: WallpaperState, env: WallpaperEnvironment, horizonFraction: Float, art: PreparedArt?) {
    val bodies = env.bodies
    val point = bodies?.let { Astronomy.toScreen(it.sunAltitude, it.sunAzimuth, horizonFraction) }
        ?: if (state.isDemo) demoSunPoint(state.dayPhase, horizonFraction) else return
    val altitude = bodies?.sunAltitude ?: 20.0
    val tint = when {
        altitude < 3.0 -> Color(0xFFFFB38A)
        altitude < 12.0 -> Color(0xFFFFD2A6)
        else -> Color(0xFFFFF1C8)
    }
    val spot = placeInSky(point, altitude, art, minOf(size.width, size.height) * 0.05f) ?: return
    val center = spot.center
    val radius = spot.radius
    drawCircle(
        Brush.radialGradient(listOf(tint.copy(alpha = 0.35f), Color.Transparent), center, radius * 4f),
        radius * 4f, center,
    )
    drawCircle(tint.copy(alpha = 0.9f), radius, center)
}

private fun demoSunPoint(phase: DayPhase, horizonFraction: Float): SkyPoint = when (phase) {
    DayPhase.DAWN -> SkyPoint(0.18f, horizonFraction * 0.82f)
    DayPhase.DUSK -> SkyPoint(0.80f, horizonFraction * 0.80f)
    else -> SkyPoint(0.62f, horizonFraction * 0.28f)
}

private fun DrawScope.drawClouds(sky: SkyCondition, phase: DayPhase, horizon: Float) {
    val (count, alpha) = when (sky) {
        SkyCondition.CLEAR -> return
        SkyCondition.PARTLY_CLOUDY -> 3 to 0.42f
        SkyCondition.UNKNOWN -> 2 to 0.22f
        SkyCondition.FOG -> 3 to 0.30f
        SkyCondition.STORM -> 8 to 0.70f
        else -> 6 to 0.55f
    }
    val tone = when {
        sky == SkyCondition.STORM -> Color(0xFF39424D)
        phase == DayPhase.NIGHT -> Color(0xFF465266)
        phase == DayPhase.DUSK || phase == DayPhase.DAWN -> Color(0xFFC9B8BE)
        else -> Color(0xFFE6EAEE)
    }
    val random = Random(11)
    val unit = size.width * 0.07f
    repeat(count) { index ->
        val cx = size.width * ((index + 0.5f) / count) + (random.nextFloat() - 0.5f) * size.width * 0.12f
        val cy = horizon * (0.10f + random.nextFloat() * 0.40f)
        val scale = 0.8f + random.nextFloat() * 0.9f
        // A cloud = several soft puffs (radial fade, no hard outline), wider than tall.
        repeat(7) { puff ->
            val px = cx + (random.nextFloat() - 0.5f) * unit * 3.2f * scale
            val py = cy + (random.nextFloat() - 0.5f) * unit * 0.7f * scale - (if (puff % 3 == 0) unit * 0.25f * scale else 0f)
            val r = unit * (0.55f + random.nextFloat() * 0.5f) * scale
            val center = Offset(px, py)
            drawCircle(
                brush = Brush.radialGradient(
                    0f to tone.copy(alpha = alpha * 0.55f),
                    0.55f to tone.copy(alpha = alpha * 0.32f),
                    1f to Color.Transparent,
                    center = center,
                    radius = r,
                ),
                radius = r,
                center = center,
            )
        }
    }
}

private fun DrawScope.drawRain(count: Int, lengthFactor: Float, alpha: Float, width: Float) {
    val random = Random(23)
    val length = size.height * lengthFactor
    val color = Color(0xFFCFE0EE).copy(alpha = alpha)
    repeat(count) {
        val x = random.nextFloat() * size.width
        val y = random.nextFloat() * size.height
        drawLine(color, Offset(x, y), Offset(x - length * 0.25f, y + length), strokeWidth = width * density, cap = StrokeCap.Round)
    }
}

private fun DrawScope.drawSnow() {
    val random = Random(31)
    val unit = minOf(size.width, size.height)
    repeat(140) {
        val x = random.nextFloat() * size.width
        val y = random.nextFloat() * size.height
        drawCircle(Color.White.copy(alpha = 0.55f + random.nextFloat() * 0.35f), unit * (0.002f + random.nextFloat() * 0.004f), Offset(x, y))
    }
}

private fun DrawScope.drawFog(horizon: Float) {
    drawRect(
        brush = Brush.verticalGradient(
            0f to Color.Transparent,
            (horizon / size.height * 0.75f) to Color(0xFFC9D1D8).copy(alpha = 0.30f),
            (horizon / size.height).coerceAtMost(1f) to Color(0xFFC9D1D8).copy(alpha = 0.50f),
            1f to Color(0xFFC9D1D8).copy(alpha = 0.32f),
        ),
    )
}

private fun DrawScope.drawSea(horizon: Float, c: SceneryColors) {
    drawRect(c.land, topLeft = Offset(0f, horizon), size = Size(size.width, size.height - horizon))
    repeat(5) { n ->
        val y = horizon + (size.height - horizon) * (n + 1) / 7f
        val start = size.width * (0.12f + (n % 3) * 0.14f)
        drawLine(
            c.accent.copy(alpha = 0.18f), Offset(start, y),
            Offset((start + size.width * 0.24f).coerceAtMost(size.width), y),
            strokeWidth = 1.5f,
        )
    }
}

private fun DrawScope.drawMountains(horizon: Float, c: SceneryColors, snowCaps: Boolean) {
    val far = Path().apply {
        moveTo(0f, size.height)
        lineTo(0f, horizon + size.height * 0.08f)
        lineTo(size.width * 0.18f, horizon - size.height * 0.25f)
        lineTo(size.width * 0.42f, horizon + size.height * 0.03f)
        lineTo(size.width * 0.66f, horizon - size.height * 0.30f)
        lineTo(size.width, horizon + size.height * 0.06f)
        lineTo(size.width, size.height)
        close()
    }
    drawPath(far, c.accent.copy(alpha = 0.42f))
    if (snowCaps) {
        // Winter: peaks of the far range only (lying snow in valleys is not claimed).
        fun cap(px: Float, py: Float, leftX: Float, rightX: Float) {
            val depth = size.height * 0.07f
            drawPath(
                Path().apply {
                    moveTo(size.width * px, horizon + size.height * py)
                    lineTo(size.width * leftX, horizon + size.height * py + depth)
                    lineTo(size.width * rightX, horizon + size.height * py + depth)
                    close()
                },
                Color.White.copy(alpha = 0.55f),
            )
        }
        cap(0.18f, -0.25f, 0.137f, 0.229f)
        cap(0.66f, -0.30f, 0.623f, 0.708f)
    }
    val near = Path().apply {
        moveTo(0f, size.height)
        lineTo(0f, horizon + size.height * 0.07f)
        lineTo(size.width * 0.28f, horizon - size.height * 0.11f)
        lineTo(size.width * 0.52f, horizon + size.height * 0.08f)
        lineTo(size.width * 0.81f, horizon - size.height * 0.14f)
        lineTo(size.width, horizon)
        lineTo(size.width, size.height)
        close()
    }
    drawPath(near, c.land)
}

private fun DrawScope.drawLakes(horizon: Float, c: SceneryColors) {
    drawFields(horizon, c)
    drawOval(
        c.accent.copy(alpha = 0.45f),
        topLeft = Offset(size.width * 0.22f, horizon + size.height * 0.045f),
        size = Size(size.width * 0.56f, size.height * 0.16f),
    )
}

private fun DrawScope.drawCity(horizon: Float, c: SceneryColors, code: String, lit: Boolean) {
    val heights = when (code) {
        "WARSAW" -> listOf(.13f, .19f, .24f, .38f, .29f, .49f, .22f, .34f, .17f, .25f)
        "KRAKOW" -> listOf(.16f, .25f, .19f, .31f, .35f, .25f, .23f, .26f, .17f, .15f)
        "ZYRARDOW" -> listOf(.12f, .17f, .30f, .14f, .21f, .16f, .33f, .15f, .19f, .13f)
        // Any other city: its own skyline from its ID (same city = same picture), small towns lower.
        else -> Random(code.hashCode() * 31 + 7).let { r ->
            val scale = SMALL_TOWNS[code] ?: 1f
            List(10) { (0.10f + r.nextFloat() * 0.24f) * scale }
        }
    }
    drawRect(
        c.land, topLeft = Offset(0f, horizon + size.height * .13f),
        size = Size(size.width, size.height - horizon),
    )
    val cell = size.width / heights.size
    val windows = Random(code.hashCode())
    val windowColor = Color(0xFFFFD58A).copy(alpha = 0.55f)
    heights.forEachIndexed { idx, level ->
        val top = (horizon + size.height * .16f) - size.height * level
        val left = idx * cell + cell * .08f
        val width = cell * .86f
        drawRect(c.land, topLeft = Offset(left, top), size = Size(width, size.height - top))
        if (CHURCH_TOWER[code] == idx) drawChurchTower(left + width / 2f, top, cell, c.land)
        if (lit) {
            // A few warm windows per building; positions fixed per city.
            val w = width * 0.12f
            val h = size.height * 0.012f
            var y = top + size.height * 0.03f
            while (y < horizon + size.height * 0.12f) {
                for (col in 0 until 3) {
                    if (windows.nextFloat() < 0.28f) {
                        drawRect(windowColor, Offset(left + width * (0.18f + col * 0.27f), y), Size(w, h))
                    }
                }
                y += size.height * 0.035f
            }
        }
    }
}

/** Smaller towns get a lower skyline (fraction of the default building height). */
private val SMALL_TOWNS = mapOf("WISKITKI" to 0.55f, "MSZCZONOW" to 0.65f, "GRODZISK_MAZOWIECKI" to 0.85f, "SKIERNIEWICE" to 0.9f)

/** Towns near Żyrardów: index of the building that carries a church tower (a landmark to tell them apart). */
private val CHURCH_TOWER = mapOf("WISKITKI" to 4, "MSZCZONOW" to 6, "GRODZISK_MAZOWIECKI" to 3, "SKIERNIEWICE" to 7)

/** Square tower with a pointed spire and a small cross, standing on a building. */
private fun DrawScope.drawChurchTower(centreX: Float, baseY: Float, cell: Float, color: Color) {
    val towerWidth = cell * 0.42f
    val towerHeight = size.height * 0.16f
    val towerTop = baseY - towerHeight
    drawRect(color, topLeft = Offset(centreX - towerWidth / 2f, towerTop), size = Size(towerWidth, towerHeight + 1f))
    val spireTop = towerTop - size.height * 0.11f
    drawPath(
        Path().apply {
            moveTo(centreX - towerWidth * 0.6f, towerTop)
            lineTo(centreX, spireTop)
            lineTo(centreX + towerWidth * 0.6f, towerTop)
            close()
        },
        color,
    )
    val stroke = size.height * 0.006f
    drawLine(color, Offset(centreX, spireTop), Offset(centreX, spireTop - size.height * 0.035f), strokeWidth = stroke)
    drawLine(color, Offset(centreX - size.height * 0.012f, spireTop - size.height * 0.024f), Offset(centreX + size.height * 0.012f, spireTop - size.height * 0.024f), strokeWidth = stroke)
}

private fun DrawScope.drawFields(horizon: Float, c: SceneryColors) {
    val hills = Path().apply {
        moveTo(0f, horizon + size.height * .08f)
        cubicTo(
            size.width * .23f, horizon - size.height * .06f,
            size.width * .42f, horizon + size.height * .10f,
            size.width * .64f, horizon + size.height * .02f,
        )
        cubicTo(
            size.width * .83f, horizon - size.height * .03f,
            size.width * .93f, horizon + size.height * .04f,
            size.width, horizon,
        )
        lineTo(size.width, size.height)
        lineTo(0f, size.height)
        close()
    }
    drawPath(hills, c.land)
}

private fun seasonalColors(base: SceneryColors, season: Season): SceneryColors = when (season) {
    Season.SPRING -> base.copy(land = Color(0xFF315247), accent = Color(0xFF9EBF9B))
    Season.SUMMER -> base.copy(land = Color(0xFF274A39), accent = Color(0xFF80AB83))
    Season.AUTUMN -> base.copy(land = Color(0xFF5A3B2C), accent = Color(0xFFC78A4B))
    Season.WINTER -> base.copy(land = Color(0xFF4A5B68), accent = Color(0xFFB5CAD5))
}

/**
 * The Moon at its real position with its real phase: lit part bounded by the terminator ellipse
 * and turned towards the Sun (bright limb). Uses the shared lunar texture when packaged; the dark
 * part keeps a faint earthshine. Demo night without a visible Moon gets a fixed position.
 */
private fun DrawScope.drawMoon(state: WallpaperState, env: WallpaperEnvironment, horizonFraction: Float, art: PreparedArt?) {
    val bodies = env.bodies ?: return
    val lit = bodies.moonIllumination.toFloat().coerceIn(0f, 1f)
    if (lit < 0.02f) return
    val point = Astronomy.toScreen(bodies.moonAltitude, bodies.moonAzimuth, horizonFraction)
        ?: if (state.isDemo && state.dayPhase == DayPhase.NIGHT) SkyPoint(0.78f, horizonFraction * 0.3f) else return
    val alpha = when (state.dayPhase) {
        DayPhase.NIGHT -> 1f
        DayPhase.DAWN, DayPhase.DUSK -> 0.85f
        DayPhase.DAY -> 0.5f
    }
    val altitude = if (bodies.moonAltitude > -0.5) bodies.moonAltitude else 35.0
    val spot = placeInSky(point, altitude, art, minOf(size.width, size.height) * 0.045f) ?: return
    val center = spot.center
    val radius = spot.radius
    val texture = art?.moon

    if (state.dayPhase != DayPhase.DAY) {
        val halo = art?.moonHalo
        val haloRadius = radius * 4.5f
        if (halo != null) {
            drawImage(
                halo, IntOffset.Zero, IntSize(halo.width, halo.height),
                IntOffset((center.x - haloRadius).toInt(), (center.y - haloRadius).toInt()),
                IntSize((haloRadius * 2).toInt(), (haloRadius * 2).toInt()),
                alpha = 0.6f * lit * alpha,
            )
        } else {
            drawCircle(
                Brush.radialGradient(listOf(Color(0x40DDE6F2), Color.Transparent), center, haloRadius),
                haloRadius, center, alpha = lit * alpha,
            )
        }
    }

    // Lit shape in a frame where the bright limb points to +x; rotated onto the real direction.
    val k = lit
    val rx = radius * kotlin.math.abs(2f * k - 1f)
    val disc = androidx.compose.ui.geometry.Rect(center.x - radius, center.y - radius, center.x + radius, center.y + radius)
    val terminator = androidx.compose.ui.geometry.Rect(center.x - rx, center.y - radius, center.x + rx, center.y + radius)
    val litPath = Path().apply {
        moveTo(center.x, center.y - radius)
        arcTo(disc, -90f, 180f, false)
        if (k < 0.5f) arcTo(terminator, 90f, -180f, false) else arcTo(terminator, 90f, 180f, false)
        close()
    }
    val angle = bodies.moonBrightLimbScreenAngle.toFloat()

    fun drawDisc(a: Float) {
        if (texture != null) {
            drawImage(
                texture, IntOffset.Zero, IntSize(texture.width, texture.height),
                IntOffset(disc.left.toInt(), disc.top.toInt()), IntSize((radius * 2).toInt(), (radius * 2).toInt()),
                alpha = a, filterQuality = FilterQuality.Medium,
            )
        } else {
            drawCircle(Color(0xFFE2DCC9), radius, center, alpha = a)
        }
    }

    // The dark side hides the stars behind it and keeps a faint earthshine.
    if (state.dayPhase != DayPhase.DAY) {
        drawCircle(Color(0xFF0A1222), radius * 0.99f, center, alpha = 0.92f * alpha)
        drawDisc(0.12f * alpha)
    }
    rotate(angle, center) {
        clipPath(litPath) {
            rotate(-angle, center) { drawDisc(alpha) }
        }
    }
}
