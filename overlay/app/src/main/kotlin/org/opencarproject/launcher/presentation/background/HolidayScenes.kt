package org.opencarproject.launcher.presentation.background

import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.rotate
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.Holiday
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.SkyCondition
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

/*
 * Festive scenes for popular occasions in Poland, drawn as vectors in a cheerful, commercial
 * style (balloons, sweets, flowers, fireworks; no religious motifs). Each scene has the same
 * structure as the Christmas one: a motif in the open sky (where the car dashboard leaves the
 * wallpaper visible), ground for the season, and objects in the foreground. Static and
 * deterministic; lights glow more at dusk and at night.
 */

/** The scene for [holiday] in place of the place's landscape. */
internal fun DrawScope.drawHolidayScene(holiday: Holiday, horizon: Float, phase: DayPhase, season: Season) {
    if (holiday == Holiday.CHRISTMAS) {
        drawFestiveScene(horizon, phase)
        return
    }
    val k = SceneKit(this, horizon, phase, season)
    when (holiday) {
        Holiday.CHRISTMAS -> Unit
        Holiday.NEW_YEAR -> drawNewYear(k)
        Holiday.VALENTINES -> drawValentines(k)
        Holiday.FAT_THURSDAY -> drawFatThursday(k)
        Holiday.WOMENS_DAY -> drawFlowersDay(k, mothers = false)
        Holiday.MOTHERS_DAY -> drawFlowersDay(k, mothers = true)
        Holiday.EASTER -> drawEaster(k)
        Holiday.FLAGS -> drawFlags(k)
        Holiday.CHILDRENS_DAY -> drawChildrensDay(k)
        Holiday.HALLOWEEN -> drawHalloween(k)
    }
}

/** Falling decoration over the whole picture (snow, confetti, hearts, petals, leaves). */
internal fun DrawScope.drawHolidayParticles(holiday: Holiday, sky: SkyCondition) {
    when (holiday) {
        Holiday.CHRISTMAS -> if (sky != SkyCondition.SNOW) drawFestiveSnow()
        Holiday.NEW_YEAR -> drawConfetti(11, listOf(Gold2, Color(0xFFF5F5F5), Color(0xFFFF4F9A), Color(0xFF59D4FF)), 90)
        Holiday.VALENTINES -> drawFallingHearts(listOf(Color(0xFFFF4D6D), Color(0xFFFF8FAB), Color(0xFFFFFFFF)))
        Holiday.FAT_THURSDAY -> drawConfetti(13, listOf(Color(0xFFFF8A3D), Color(0xFFFFFFFF), Color(0xFFFF5FA2), Color(0xFF7ED957)), 60, small = true)
        Holiday.WOMENS_DAY, Holiday.MOTHERS_DAY -> drawPetals()
        Holiday.EASTER -> Unit
        Holiday.FLAGS -> drawConfetti(17, listOf(Color(0xFFFFFFFF), PolishRed), 70)
        Holiday.CHILDRENS_DAY -> drawConfetti(19, Rainbow, 90)
        Holiday.HALLOWEEN -> drawLeaves()
    }
}

private val Gold2 = Color(0xFFF2C14E)
private val PolishRed = Color(0xFFDC143C)
private val Rainbow = listOf(Color(0xFFFF5A5F), Color(0xFFFFB400), Color(0xFF00A699), Color(0xFF3D7BF7), Color(0xFFB15CFF), Color(0xFF7ED957))

/** Geometry and light shared by the scenes. */
private class SceneKit(val s: DrawScope, val horizon: Float, val phase: DayPhase, val season: Season) {
    val w = s.size.width
    val h = s.size.height
    val u = minOf(w, h)
    val landscape = w >= h
    val narrow = landscape && w < h * 1.5f

    /** Centre and size (in pixels) of the sky motif, clear of the dashboard's clock. */
    val motif: Offset = when {
        narrow -> Offset(w * 0.7f, h * 0.13f)
        landscape -> Offset(w * 0.48f, h * 0.2f)
        else -> Offset(w * 0.5f, h * 0.17f)
    }
    val motifSize: Float = u * (if (narrow) 0.36f else if (landscape) 0.5f else 0.62f)
    val leftX = w * (if (landscape) 0.16f else 0.24f)
    val rightX = w * (if (landscape) 0.86f else 0.8f)

    /** 0 by day .. 1 at night: how much the lights glow. */
    val glow = when (phase) {
        DayPhase.DAY -> 0.25f
        DayPhase.DAWN -> 0.6f
        DayPhase.DUSK -> 0.85f
        DayPhase.NIGHT -> 1f
    }

    private val darkness = when (phase) {
        DayPhase.DAY -> 0f
        DayPhase.DAWN -> 0.2f
        DayPhase.DUSK -> 0.35f
        DayPhase.NIGHT -> 0.58f
    }

    /** [c] as lit by the time of day. */
    fun lit(c: Color): Color = lerpColor(c, Color(0xFF0B1424), darkness)

    var nearTop = horizon
        private set

    /** Hills for the season; returns where the near ground starts. */
    fun ground(trees: Boolean = true): Float = with(s) {
        val winter = season == Season.WINTER
        val (far, mid, near) = when (season) {
            Season.WINTER -> Triple(Color(0xFFC8D7E6), Color(0xFFE3ECF5), Color(0xFFF7FAFD))
            Season.SPRING -> Triple(Color(0xFF7FA86A), Color(0xFF93C46C), Color(0xFFADD877))
            Season.SUMMER -> Triple(Color(0xFF5E8F4E), Color(0xFF72AC52), Color(0xFF8BC45C))
            Season.AUTUMN -> Triple(Color(0xFF8C7A4A), Color(0xFFAE8C45), Color(0xFFC79C52))
        }
        val farTop = horizon - h * 0.05f
        drawPath(ridge(farTop, h * 0.025f, 1.3f, 0.4f), lit(far))
        if (trees) {
            val r = Random(41)
            repeat(40) {
                val x = r.nextFloat() * w
                val y = ridgeY(x, farTop, h * 0.025f, 1.3f, 0.4f) + h * 0.008f
                val size = u * (0.03f + r.nextFloat() * 0.035f)
                if (winter) {
                    drawSpruce(x, y, size, lit(Color(0xFF4E6E78)), lit(Color(0xFFDDE7F0)), tiers = 3, trunk = false)
                } else {
                    val leaf = when (season) {
                        Season.AUTUMN -> listOf(Color(0xFFC0612B), Color(0xFFD89A2B), Color(0xFF8E5A2B))[it % 3]
                        else -> listOf(Color(0xFF3F6F3A), Color(0xFF4E8040), Color(0xFF365F33))[it % 3]
                    }
                    drawRect(lit(Color(0xFF4A3426)), Offset(x - size * 0.05f, y - size * 0.45f), Size(size * 0.1f, size * 0.45f))
                    drawCircle(lit(leaf), size * 0.38f, Offset(x, y - size * 0.62f))
                }
            }
        }
        val midTop = horizon + h * (if (landscape) 0.06f else 0.07f)
        drawPath(ridge(midTop, h * 0.03f, 0.8f, 2.1f), lit(mid))
        nearTop = horizon + h * (if (landscape) 0.15f else 0.16f)
        drawPath(ridge(nearTop, h * 0.018f, 0.6f, 4.0f), Brush.verticalGradient(listOf(lit(near), lit(lerpColor(near, Color.Black, 0.18f))), startY = nearTop, endY = h))
        if (season == Season.SPRING || season == Season.SUMMER) {
            val r = Random(23)
            repeat(70) {
                val x = r.nextFloat() * w
                val y = groundY(x) + r.nextFloat() * (h - groundY(x))
                drawCircle(lit(Rainbow[it % Rainbow.size].copy(alpha = 0.85f)), u * (0.004f + r.nextFloat() * 0.004f), Offset(x, y))
            }
        }
        nearTop
    }

    /** Top of the near ground at [x]. */
    fun groundY(x: Float): Float = with(s) { ridgeY(x, nearTop, h * 0.018f, 0.6f, 4.0f) }
}

// --- shared shapes -------------------------------------------------------------------------------

private fun heartPath(c: Offset, s: Float) = Path().apply {
    moveTo(c.x, c.y + s * 0.9f)
    cubicTo(c.x - s * 1.35f, c.y + s * 0.05f, c.x - s * 0.95f, c.y - s * 1.05f, c.x, c.y - s * 0.38f)
    cubicTo(c.x + s * 0.95f, c.y - s * 1.05f, c.x + s * 1.35f, c.y + s * 0.05f, c.x, c.y + s * 0.9f)
    close()
}

private fun DrawScope.balloon(c: Offset, r: Float, color: Color, anchor: Offset?, heart: Boolean = false) {
    val bottom = Offset(c.x, c.y + r * (if (heart) 0.9f else 1.05f))
    if (anchor != null) {
        drawPath(Path().apply {
            moveTo(bottom.x, bottom.y)
            cubicTo(bottom.x + r * 0.4f, bottom.y + (anchor.y - bottom.y) * 0.3f, anchor.x - r * 0.4f, bottom.y + (anchor.y - bottom.y) * 0.65f, anchor.x, anchor.y)
        }, Color.White.copy(alpha = 0.7f), style = Stroke(maxOf(1f, r * 0.04f)))
    }
    if (heart) {
        drawPath(heartPath(c, r), color)
    } else {
        drawOval(color, Offset(c.x - r * 0.86f, c.y - r), Size(r * 1.72f, r * 2.05f))
    }
    drawPath(Path().apply {
        moveTo(bottom.x, bottom.y - r * 0.02f)
        lineTo(bottom.x - r * 0.12f, bottom.y + r * 0.14f)
        lineTo(bottom.x + r * 0.12f, bottom.y + r * 0.14f)
        close()
    }, lerpColor(color, Color.Black, 0.2f))
    drawOval(Color.White.copy(alpha = 0.42f), Offset(c.x - r * 0.5f, c.y - r * 0.72f), Size(r * 0.38f, r * 0.55f))
}

private fun DrawScope.drawConfetti(seed: Int, colors: List<Color>, count: Int, small: Boolean = false) {
    val r = Random(seed)
    val unit = minOf(size.width, size.height)
    repeat(count) { i ->
        val c = Offset(r.nextFloat() * size.width, r.nextFloat() * size.height)
        val w = unit * (if (small) 0.006f else 0.01f) * (0.7f + r.nextFloat() * 0.6f)
        rotate(r.nextFloat() * 360f, c) {
            drawRect(colors[i % colors.size].copy(alpha = 0.85f), Offset(c.x - w / 2, c.y - w * 0.25f), Size(w, w * 0.5f))
        }
    }
}

private fun DrawScope.drawFallingHearts(colors: List<Color>) {
    val r = Random(29)
    val unit = minOf(size.width, size.height)
    repeat(40) { i ->
        val c = Offset(r.nextFloat() * size.width, r.nextFloat() * size.height)
        drawPath(heartPath(c, unit * (0.007f + r.nextFloat() * 0.008f)), colors[i % colors.size].copy(alpha = 0.75f))
    }
}

private fun DrawScope.drawPetals() {
    val r = Random(31)
    val unit = minOf(size.width, size.height)
    val colors = listOf(Color(0xFFFF8FB1), Color(0xFFFFC2D4), Color(0xFFFFFFFF), Color(0xFFFF5C8A))
    repeat(55) { i ->
        val c = Offset(r.nextFloat() * size.width, r.nextFloat() * size.height)
        val s = unit * (0.008f + r.nextFloat() * 0.008f)
        rotate(r.nextFloat() * 360f, c) {
            drawOval(colors[i % colors.size].copy(alpha = 0.8f), Offset(c.x - s, c.y - s * 0.5f), Size(s * 2f, s))
        }
    }
}

private fun DrawScope.drawLeaves() {
    val r = Random(37)
    val unit = minOf(size.width, size.height)
    val colors = listOf(Color(0xFFE07B24), Color(0xFFC4501F), Color(0xFFE8B23A), Color(0xFF8E4A22))
    repeat(45) { i ->
        val c = Offset(r.nextFloat() * size.width, r.nextFloat() * size.height)
        val s = unit * (0.008f + r.nextFloat() * 0.008f)
        rotate(r.nextFloat() * 360f, c) {
            drawOval(colors[i % colors.size].copy(alpha = 0.85f), Offset(c.x - s, c.y - s * 0.45f), Size(s * 2f, s * 0.9f))
            drawLine(Color(0xFF5A3418).copy(alpha = 0.7f), Offset(c.x - s, c.y), Offset(c.x + s * 1.2f, c.y), strokeWidth = s * 0.15f)
        }
    }
}

private fun DrawScope.giftBox(left: Float, bottom: Float, w: Float, h: Float, box: Color, ribbon: Color) {
    val top = bottom - h
    drawRect(box, Offset(left, top), Size(w, h))
    drawRect(lerpColor(box, Color.White, 0.15f), Offset(left - w * 0.05f, top - h * 0.18f), Size(w * 1.1f, h * 0.22f))
    drawRect(ribbon, Offset(left + w * 0.44f, top - h * 0.18f), Size(w * 0.12f, h * 1.18f))
    drawCircle(ribbon, w * 0.12f, Offset(left + w * 0.38f, top - h * 0.26f), style = Stroke(w * 0.06f))
    drawCircle(ribbon, w * 0.12f, Offset(left + w * 0.62f, top - h * 0.26f), style = Stroke(w * 0.06f))
}

// --- New Year: city skyline, fireworks, champagne ------------------------------------------------

private fun DrawScope.drawNewYear(k: SceneKit) {
    // A festive night feel even before midnight: darker sky behind the fireworks.
    drawRect(Color(0xFF0A0F2C).copy(alpha = 0.35f + 0.25f * (1f - k.glow)))
    val bursts = listOf(
        Triple(Offset(k.motif.x, k.motif.y), 0.42f, Gold2),
        Triple(Offset(k.motif.x - k.motifSize * 0.55f, k.motif.y + k.motifSize * 0.12f), 0.28f, Color(0xFFFF4F9A)),
        Triple(Offset(k.motif.x + k.motifSize * 0.5f, k.motif.y + k.motifSize * 0.2f), 0.3f, Color(0xFF59D4FF)),
        Triple(Offset(k.motif.x + k.motifSize * 0.2f, k.motif.y - k.motifSize * 0.12f), 0.2f, Color(0xFF7CF29A)),
        Triple(Offset(k.motif.x - k.motifSize * 0.25f, k.motif.y - k.motifSize * 0.18f), 0.18f, Color(0xFFFF9A3D)),
    )
    bursts.forEach { (c, r, color) -> firework(c, k.motifSize * r, color) }
    k.ground(trees = false)
    // Skyline on the far hills with lit windows.
    val r = Random(3)
    var x = 0f
    val base = k.horizon + k.h * 0.02f
    while (x < k.w) {
        val bw = k.w * (0.035f + r.nextFloat() * 0.05f)
        val bh = k.u * (0.06f + r.nextFloat() * 0.18f)
        drawRect(Color(0xFF141B33), Offset(x, base - bh), Size(bw, bh + k.h * 0.06f))
        val cell = k.u * 0.018f
        var wy = base - bh + cell
        while (wy < base - cell) {
            var wx = x + cell * 0.6f
            while (wx < x + bw - cell) {
                if (r.nextFloat() < 0.45f) drawRect(Color(0xFFFFD27A).copy(alpha = 0.5f + 0.4f * k.glow), Offset(wx, wy), Size(cell * 0.55f, cell * 0.6f))
                wx += cell
            }
            wy += cell * 1.2f
        }
        x += bw + k.w * 0.004f
    }
    k.ground(trees = false) // near snow again, over the foot of the skyline
    // Champagne: two glasses clinking on the left, the bottle with a popping cork on the right.
    val gy = k.groundY(k.leftX) + k.u * 0.02f
    flute(Offset(k.leftX - k.u * 0.05f, gy), k.u * 0.26f, -14f)
    flute(Offset(k.leftX + k.u * 0.05f, gy), k.u * 0.26f, 14f)
    val clink = Offset(k.leftX, gy - k.u * 0.3f)
    drawPath(sparkle(clink, k.u * 0.035f), Color(0xFFFFF4C8))
    bottle(Offset(k.rightX, k.groundY(k.rightX) + k.u * 0.02f), k.u * 0.3f)
}

private fun DrawScope.firework(c: Offset, r: Float, color: Color) {
    drawCircle(Brush.radialGradient(listOf(color.copy(alpha = 0.45f), Color.Transparent), c, r * 0.7f), r * 0.7f, c)
    val rays = 26
    for (i in 0 until rays) {
        val a = 2.0 * PI * i / rays
        val inner = Offset(c.x + (cos(a) * r * 0.22f).toFloat(), c.y + (sin(a) * r * 0.22f).toFloat())
        val len = if (i % 2 == 0) 1f else 0.82f
        val outer = Offset(c.x + (cos(a) * r * len).toFloat(), c.y + (sin(a) * r * len).toFloat())
        drawLine(color.copy(alpha = 0.85f), inner, outer, strokeWidth = r * 0.025f, cap = StrokeCap.Round)
        drawCircle(lerpColor(color, Color.White, 0.5f), r * 0.03f, outer)
        val mid = Offset(c.x + (cos(a + 0.12) * r * 0.6f).toFloat(), c.y + (sin(a + 0.12) * r * 0.6f).toFloat())
        drawCircle(color.copy(alpha = 0.8f), r * 0.018f, mid)
    }
    drawCircle(Color.White.copy(alpha = 0.9f), r * 0.05f, c)
}

private fun DrawScope.flute(base: Offset, height: Float, tilt: Float) {
    rotate(tilt, base) {
        val w = height * 0.16f
        val bowlTop = base.y - height
        val bowlBottom = base.y - height * 0.45f
        val glass = Color(0xFFE9F3FF)
        drawOval(glass.copy(alpha = 0.8f), Offset(base.x - w * 0.9f, base.y - height * 0.03f), Size(w * 1.8f, height * 0.06f))
        drawLine(glass.copy(alpha = 0.85f), Offset(base.x, base.y), Offset(base.x, bowlBottom), strokeWidth = height * 0.025f)
        val bowl = Path().apply {
            moveTo(base.x - w * 0.5f, bowlTop)
            lineTo(base.x + w * 0.5f, bowlTop)
            cubicTo(base.x + w * 0.55f, bowlBottom - height * 0.12f, base.x + w * 0.3f, bowlBottom, base.x, bowlBottom)
            cubicTo(base.x - w * 0.3f, bowlBottom, base.x - w * 0.55f, bowlBottom - height * 0.12f, base.x - w * 0.5f, bowlTop)
            close()
        }
        drawPath(bowl, glass.copy(alpha = 0.3f))
        clipPath(bowl) {
            drawRect(Brush.verticalGradient(listOf(Color(0xFFFFE08A), Color(0xFFE8A93A))), Offset(base.x - w, bowlTop + height * 0.12f), Size(w * 2f, height))
            val r = Random(tilt.toInt() + 50)
            repeat(10) { drawCircle(Color.White.copy(alpha = 0.7f), height * 0.008f, Offset(base.x + (r.nextFloat() - 0.5f) * w * 0.7f, bowlTop + height * (0.15f + r.nextFloat() * 0.35f))) }
        }
        drawPath(bowl, Color.White.copy(alpha = 0.7f), style = Stroke(height * 0.012f))
    }
}

private fun DrawScope.bottle(base: Offset, height: Float) {
    val w = height * 0.3f
    val green = Color(0xFF1F4D33)
    drawRoundRect(green, Offset(base.x - w / 2, base.y - height * 0.62f), Size(w, height * 0.62f), CornerRadius(w * 0.2f))
    drawPath(Path().apply {
        moveTo(base.x - w / 2, base.y - height * 0.56f)
        cubicTo(base.x - w / 2, base.y - height * 0.75f, base.x - w * 0.16f, base.y - height * 0.78f, base.x - w * 0.16f, base.y - height * 0.9f)
        lineTo(base.x + w * 0.16f, base.y - height * 0.9f)
        cubicTo(base.x + w * 0.16f, base.y - height * 0.78f, base.x + w / 2, base.y - height * 0.75f, base.x + w / 2, base.y - height * 0.56f)
        close()
    }, green)
    drawRect(Gold2, Offset(base.x - w * 0.18f, base.y - height * 0.96f), Size(w * 0.36f, height * 0.14f))
    drawRect(Color(0xFFF4ECD8), Offset(base.x - w * 0.42f, base.y - height * 0.42f), Size(w * 0.84f, height * 0.18f))
    drawRect(Gold2, Offset(base.x - w * 0.42f, base.y - height * 0.36f), Size(w * 0.84f, height * 0.03f))
    // Cork flying off with a spray.
    val cork = Offset(base.x + w * 0.5f, base.y - height * 1.22f)
    drawRoundRect(Color(0xFFC9A26B), Offset(cork.x - w * 0.12f, cork.y - w * 0.16f), Size(w * 0.24f, w * 0.32f), CornerRadius(w * 0.08f))
    val r = Random(9)
    repeat(26) {
        val t = r.nextFloat()
        val p = Offset(base.x + (r.nextFloat() - 0.3f) * w * 1.6f * t, base.y - height * 0.96f - height * 0.3f * t)
        drawCircle(Color(0xFFFFF4C8).copy(alpha = 0.9f - t * 0.5f), height * 0.01f * (1.2f - t), p)
    }
}

// --- Valentine's Day: heart balloons ---------------------------------------------------------

private fun DrawScope.drawValentines(k: SceneKit) {
    // Big glowing heart in the sky with small ones around it.
    val c = k.motif
    val s = k.motifSize * 0.28f
    drawCircle(Brush.radialGradient(listOf(Color(0xFFFF6B8B).copy(alpha = 0.35f), Color.Transparent), c, s * 2.4f), s * 2.4f, c)
    drawPath(heartPath(c, s), Brush.verticalGradient(listOf(Color(0xFFFF4D6D), Color(0xFFC9184A)), startY = c.y - s, endY = c.y + s))
    drawOval(Color.White.copy(alpha = 0.35f), Offset(c.x - s * 0.75f, c.y - s * 0.62f), Size(s * 0.45f, s * 0.32f))
    val r = Random(5)
    repeat(9) { i ->
        val a = 2.0 * PI * i / 9
        val p = Offset(c.x + (cos(a) * s * 1.9f).toFloat(), c.y + (sin(a) * s * 1.5f).toFloat())
        drawPath(heartPath(p, s * (0.14f + r.nextFloat() * 0.12f)), listOf(Color(0xFFFF8FAB), Color.White, Color(0xFFFF4D6D))[i % 3])
    }
    k.ground()
    // Bunch of heart balloons tied to a gift on the left, roses-red gift on the right.
    val anchor = Offset(k.leftX, k.groundY(k.leftX) - k.u * 0.06f)
    val colors = listOf(Color(0xFFFF4D6D), Color(0xFFFF8FAB), Color(0xFFC9184A), Color(0xFFFFB3C6), Color(0xFFE5383B))
    val spots = listOf(-0.12f to -0.62f, 0.02f to -0.72f, 0.14f to -0.6f, -0.05f to -0.5f, 0.09f to -0.46f)
    spots.forEachIndexed { i, (dx, dy) ->
        balloon(Offset(anchor.x + dx * k.u, anchor.y + dy * k.u), k.u * 0.055f, colors[i], anchor, heart = true)
    }
    giftBox(anchor.x - k.u * 0.06f, k.groundY(k.leftX) + k.u * 0.02f, k.u * 0.12f, k.u * 0.09f, Color(0xFFC9184A), Color(0xFFFFFFFF))
    giftBox(k.rightX - k.u * 0.07f, k.groundY(k.rightX) + k.u * 0.02f, k.u * 0.14f, k.u * 0.1f, Color(0xFFFFB3C6), Color(0xFFC9184A))
    drawPath(heartPath(Offset(k.rightX, k.groundY(k.rightX) - k.u * 0.16f), k.u * 0.04f), Color(0xFFFF4D6D))
}

// --- Fat Thursday: doughnuts (pączki) ----------------------------------------------------------

private fun DrawScope.paczek(c: Offset, r: Float, seed: Int) {
    drawOval(Color.Black.copy(alpha = 0.15f), Offset(c.x - r * 0.95f, c.y + r * 0.45f), Size(r * 1.9f, r * 0.4f))
    drawOval(
        Brush.radialGradient(listOf(Color(0xFFE9A85A), Color(0xFFB8692E)), Offset(c.x - r * 0.2f, c.y - r * 0.3f), r * 1.3f),
        Offset(c.x - r, c.y - r * 0.75f), Size(r * 2f, r * 1.5f),
    )
    // The light ring around the middle.
    drawOval(Color(0xFFF3D199).copy(alpha = 0.85f), Offset(c.x - r * 0.98f, c.y + r * 0.02f), Size(r * 1.96f, r * 0.3f))
    // Icing on top with orange peel.
    drawPath(Path().apply {
        moveTo(c.x - r * 0.78f, c.y - r * 0.28f)
        cubicTo(c.x - r * 0.7f, c.y - r * 0.8f, c.x + r * 0.7f, c.y - r * 0.8f, c.x + r * 0.78f, c.y - r * 0.28f)
        cubicTo(c.x + r * 0.6f, c.y - r * 0.1f, c.x + r * 0.5f, c.y - r * 0.32f, c.x + r * 0.35f, c.y - r * 0.12f)
        cubicTo(c.x + r * 0.2f, c.y - r * 0.3f, c.x - r * 0.1f, c.y - r * 0.05f, c.x - r * 0.25f, c.y - r * 0.2f)
        cubicTo(c.x - r * 0.4f, c.y - r * 0.05f, c.x - r * 0.6f, c.y - r * 0.12f, c.x - r * 0.78f, c.y - r * 0.28f)
        close()
    }, Color(0xFFFFF6EC))
    val rnd = Random(seed)
    repeat(6) {
        val p = Offset(c.x + (rnd.nextFloat() - 0.5f) * r * 1.1f, c.y - r * (0.35f + rnd.nextFloat() * 0.3f))
        rotate(rnd.nextFloat() * 180f, p) { drawRect(Color(0xFFFF8A3D), Offset(p.x - r * 0.07f, p.y - r * 0.02f), Size(r * 0.14f, r * 0.04f)) }
    }
}

private fun DrawScope.drawFatThursday(k: SceneKit) {
    // A happy doughnut with little wings flying in the sky.
    val c = k.motif
    val r = k.motifSize * 0.22f
    for (side in listOf(-1f, 1f)) {
        rotate(side * -25f, Offset(c.x + side * r * 0.8f, c.y - r * 0.2f)) {
            drawOval(Color.White.copy(alpha = 0.92f), Offset(c.x + side * r * 0.8f - (if (side < 0) r * 1.1f else 0f), c.y - r * 0.55f), Size(r * 1.1f, r * 0.55f))
        }
    }
    paczek(c, r, 1)
    drawCircle(Color(0xFF3A2416), r * 0.07f, Offset(c.x - r * 0.28f, c.y + r * 0.22f))
    drawCircle(Color(0xFF3A2416), r * 0.07f, Offset(c.x + r * 0.28f, c.y + r * 0.22f))
    drawArc(Color(0xFF3A2416), 20f, 140f, false, Offset(c.x - r * 0.22f, c.y + r * 0.2f), Size(r * 0.44f, r * 0.3f), style = Stroke(r * 0.06f, cap = StrokeCap.Round))
    repeat(3) { i -> drawLine(Color.White.copy(alpha = 0.6f), Offset(c.x - r * (1.5f + i * 0.25f), c.y + r * (-0.2f + i * 0.2f)), Offset(c.x - r * (2.2f + i * 0.25f), c.y + r * (-0.1f + i * 0.2f)), strokeWidth = r * 0.06f, cap = StrokeCap.Round) }
    k.ground()
    // Cake stand with a pyramid of doughnuts on the left.
    val base = k.groundY(k.leftX) + k.u * 0.02f
    val pr = k.u * 0.055f
    val plateY = base - k.u * 0.1f
    drawRect(Color(0xFFE8E2DA), Offset(k.leftX - k.u * 0.012f, plateY), Size(k.u * 0.024f, base - plateY))
    drawOval(Color(0xFFE8E2DA), Offset(k.leftX - k.u * 0.07f, base - k.u * 0.02f), Size(k.u * 0.14f, k.u * 0.03f))
    drawOval(Color(0xFFF7F3EE), Offset(k.leftX - k.u * 0.2f, plateY - k.u * 0.02f), Size(k.u * 0.4f, k.u * 0.05f))
    val row1 = plateY - pr * 0.6f
    listOf(-1.9f, 0f, 1.9f).forEachIndexed { i, dx -> paczek(Offset(k.leftX + dx * pr, row1), pr, 10 + i) }
    listOf(-0.95f, 0.95f).forEachIndexed { i, dx -> paczek(Offset(k.leftX + dx * pr, row1 - pr * 1.15f), pr, 20 + i) }
    paczek(Offset(k.leftX, row1 - pr * 2.3f), pr, 30)
    // Coffee on the right.
    val cx = k.rightX
    val cy = k.groundY(cx) + k.u * 0.02f
    val cw = k.u * 0.12f
    drawOval(Color(0xFFF7F3EE), Offset(cx - cw * 0.9f, cy - cw * 0.12f), Size(cw * 1.8f, cw * 0.24f))
    drawPath(Path().apply {
        moveTo(cx - cw * 0.5f, cy - cw * 0.85f)
        lineTo(cx + cw * 0.5f, cy - cw * 0.85f)
        cubicTo(cx + cw * 0.5f, cy - cw * 0.2f, cx + cw * 0.3f, cy - cw * 0.05f, cx, cy - cw * 0.05f)
        cubicTo(cx - cw * 0.3f, cy - cw * 0.05f, cx - cw * 0.5f, cy - cw * 0.2f, cx - cw * 0.5f, cy - cw * 0.85f)
        close()
    }, Color(0xFFFFFFFF))
    drawCircle(Color(0xFFFFFFFF), cw * 0.17f, Offset(cx + cw * 0.55f, cy - cw * 0.55f), style = Stroke(cw * 0.07f))
    drawOval(Color(0xFF6B3E26), Offset(cx - cw * 0.46f, cy - cw * 0.9f), Size(cw * 0.92f, cw * 0.14f))
    drawRect(Color(0xFFFF8A3D), Offset(cx - cw * 0.5f, cy - cw * 0.6f), Size(cw, cw * 0.1f))
    repeat(3) { i ->
        val sx = cx + (i - 1) * cw * 0.25f
        drawPath(Path().apply {
            moveTo(sx, cy - cw)
            cubicTo(sx + cw * 0.12f, cy - cw * 1.15f, sx - cw * 0.12f, cy - cw * 1.3f, sx, cy - cw * 1.45f)
        }, Color.White.copy(alpha = 0.55f), style = Stroke(cw * 0.04f, cap = StrokeCap.Round))
    }
}

// --- Women's Day and Mother's Day: tulips ------------------------------------------------------

private fun DrawScope.tulip(stem: Offset, head: Offset, size: Float, color: Color) {
    drawLine(Color(0xFF3E8E41), stem, head, strokeWidth = size * 0.12f, cap = StrokeCap.Round)
    drawPath(Path().apply {
        val mid = Offset((stem.x + head.x) / 2f, (stem.y + head.y) / 2f)
        moveTo(mid.x, mid.y)
        cubicTo(mid.x - size * 0.9f, mid.y - size * 0.4f, mid.x - size * 0.9f, mid.y - size * 1.4f, mid.x - size * 0.3f, mid.y - size * 1.6f)
        cubicTo(mid.x - size * 0.5f, mid.y - size * 1.0f, mid.x - size * 0.2f, mid.y - size * 0.4f, mid.x, mid.y)
        close()
    }, Color(0xFF4CA64F))
    val w = size * 0.5f
    val h = size * 0.8f
    drawPath(Path().apply {
        moveTo(head.x - w, head.y - h * 0.6f)
        cubicTo(head.x - w * 1.05f, head.y + h * 0.55f, head.x + w * 1.05f, head.y + h * 0.55f, head.x + w, head.y - h * 0.6f)
        lineTo(head.x + w * 0.45f, head.y - h * 0.15f)
        lineTo(head.x, head.y - h * 0.8f)
        lineTo(head.x - w * 0.45f, head.y - h * 0.15f)
        close()
    }, color)
    drawPath(Path().apply {
        moveTo(head.x - w * 0.35f, head.y - h * 0.2f)
        cubicTo(head.x - w * 0.2f, head.y + h * 0.3f, head.x + w * 0.2f, head.y + h * 0.3f, head.x + w * 0.35f, head.y - h * 0.2f)
    }, lerpColor(color, Color.Black, 0.18f), style = Stroke(size * 0.05f))
}

private fun DrawScope.bouquet(x: Float, bottom: Float, height: Float, colors: List<Color>) {
    val waist = Offset(x, bottom - height * 0.35f)
    val heads = listOf(-0.32f to 0.86f, -0.12f to 1f, 0.1f to 0.95f, 0.3f to 0.84f, -0.22f to 0.7f, 0.0f to 0.78f, 0.2f to 0.68f)
    heads.forEachIndexed { i, (dx, dy) ->
        tulip(waist, Offset(x + dx * height, bottom - dy * height), height * 0.17f, colors[i % colors.size])
    }
    // Wrapping paper cone and a ribbon.
    drawPath(Path().apply {
        moveTo(x - height * 0.3f, bottom - height * 0.62f)
        lineTo(x + height * 0.3f, bottom - height * 0.62f)
        lineTo(x + height * 0.05f, bottom)
        lineTo(x - height * 0.05f, bottom)
        close()
    }, Brush.horizontalGradient(listOf(Color(0xFFF4D6C6), Color(0xFFE6B8A2)), startX = x - height * 0.3f, endX = x + height * 0.3f))
    drawLine(Color(0xFFD9A08A), Offset(x - height * 0.3f, bottom - height * 0.62f), Offset(x + height * 0.3f, bottom - height * 0.62f), strokeWidth = height * 0.01f)
    val bow = Offset(x, bottom - height * 0.3f)
    val ribbon = Color(0xFFE91E63)
    drawOval(ribbon, Offset(bow.x - height * 0.12f, bow.y - height * 0.04f), Size(height * 0.11f, height * 0.08f), style = Stroke(height * 0.022f))
    drawOval(ribbon, Offset(bow.x + height * 0.01f, bow.y - height * 0.04f), Size(height * 0.11f, height * 0.08f), style = Stroke(height * 0.022f))
    drawLine(ribbon, bow, Offset(bow.x - height * 0.06f, bow.y + height * 0.13f), strokeWidth = height * 0.02f, cap = StrokeCap.Round)
    drawLine(ribbon, bow, Offset(bow.x + height * 0.07f, bow.y + height * 0.12f), strokeWidth = height * 0.02f, cap = StrokeCap.Round)
    drawCircle(ribbon, height * 0.022f, bow)
}

private fun DrawScope.drawFlowersDay(k: SceneKit, mothers: Boolean) {
    val c = k.motif
    if (mothers) {
        // Two heart balloons drifting together.
        balloon(Offset(c.x - k.motifSize * 0.1f, c.y), k.motifSize * 0.13f, Color(0xFFFF4D6D), Offset(c.x, c.y + k.motifSize * 0.42f), heart = true)
        balloon(Offset(c.x + k.motifSize * 0.14f, c.y - k.motifSize * 0.06f), k.motifSize * 0.11f, Color(0xFFFF8FAB), Offset(c.x, c.y + k.motifSize * 0.42f), heart = true)
    } else {
        // Three balloons in spring colours.
        listOf(Color(0xFFB15CFF), Color(0xFFFF5C8A), Color(0xFFFFC2D4)).forEachIndexed { i, color ->
            balloon(Offset(c.x + (i - 1) * k.motifSize * 0.17f, c.y - (if (i == 1) k.motifSize * 0.08f else 0f)), k.motifSize * 0.1f, color, Offset(c.x, c.y + k.motifSize * 0.42f))
        }
    }
    k.ground()
    val colors = if (mothers) listOf(Color(0xFFFF4D6D), Color(0xFFFF8FAB), Color(0xFFFFFFFF), Color(0xFFE91E63))
    else listOf(Color(0xFFE53935), Color(0xFFFF8FB1), Color(0xFFFFD54F), Color(0xFFFF7043), Color(0xFFEC407A))
    bouquet(k.leftX, k.groundY(k.leftX) + k.u * 0.03f, k.u * 0.5f, colors)
    giftBox(k.rightX - k.u * 0.07f, k.groundY(k.rightX) + k.u * 0.02f, k.u * 0.14f, k.u * 0.11f, Color(0xFFB15CFF), Color(0xFFFFD54F))
    if (mothers) drawPath(heartPath(Offset(k.rightX, k.groundY(k.rightX) - k.u * 0.18f), k.u * 0.04f), Color(0xFFFF4D6D))
}

// --- Easter: bunny, painted eggs, chicks -------------------------------------------------------

private fun DrawScope.egg(c: Offset, h: Float, base: Color, stripe: Color, seed: Int, angle: Float = 0f) {
    val w = h * 0.76f
    val shape = Path().apply {
        moveTo(c.x, c.y - h / 2)
        cubicTo(c.x + w * 0.62f, c.y - h / 2, c.x + w * 0.55f, c.y + h / 2, c.x, c.y + h / 2)
        cubicTo(c.x - w * 0.55f, c.y + h / 2, c.x - w * 0.62f, c.y - h / 2, c.x, c.y - h / 2)
        close()
    }
    rotate(angle, c) {
        drawPath(shape, base)
        clipPath(shape) {
            val zig = Path().apply {
                moveTo(c.x - w, c.y)
                var x = c.x - w
                var up = true
                while (x < c.x + w) {
                    x += w * 0.18f
                    lineTo(x, c.y + if (up) -h * 0.08f else h * 0.08f)
                    up = !up
                }
            }
            drawPath(zig, stripe, style = Stroke(h * 0.07f, join = StrokeJoin.Round))
            drawRect(stripe.copy(alpha = 0.8f), Offset(c.x - w, c.y - h * 0.3f), Size(w * 2f, h * 0.05f))
            drawRect(stripe.copy(alpha = 0.8f), Offset(c.x - w, c.y + h * 0.25f), Size(w * 2f, h * 0.05f))
            val r = Random(seed)
            repeat(5) { drawCircle(Color.White.copy(alpha = 0.8f), h * 0.035f, Offset(c.x + (r.nextFloat() - 0.5f) * w * 0.7f, c.y - h * (0.2f + r.nextFloat() * 0.18f))) }
        }
        drawOval(Color.White.copy(alpha = 0.3f), Offset(c.x - w * 0.3f, c.y - h * 0.38f), Size(w * 0.18f, h * 0.22f))
    }
}

private fun DrawScope.chick(c: Offset, r: Float) {
    drawCircle(Color(0xFFFFD43B), r, c)
    drawCircle(Color(0xFFFFD43B), r * 0.62f, Offset(c.x - r * 0.55f, c.y - r * 0.8f))
    drawOval(Color(0xFFFAB005), Offset(c.x - r * 0.1f, c.y - r * 0.35f), Size(r * 0.8f, r * 0.55f))
    drawPath(Path().apply {
        moveTo(c.x - r * 1.1f, c.y - r * 0.85f)
        lineTo(c.x - r * 1.45f, c.y - r * 0.72f)
        lineTo(c.x - r * 1.1f, c.y - r * 0.62f)
        close()
    }, Color(0xFFFF8C1A))
    drawCircle(Color(0xFF222222), r * 0.1f, Offset(c.x - r * 0.75f, c.y - r * 0.9f))
}

private fun DrawScope.bunny(c: Offset, h: Float) {
    val fur = Color(0xFFEDE6DD)
    val shade = Color(0xFFD5CBBF)
    val pink = Color(0xFFF7B6C2)
    // Ears.
    for ((dx, rot) in listOf(0.02f to 14f, -0.1f to -4f)) {
        val p = Offset(c.x + dx * h - h * 0.18f, c.y - h * 0.72f)
        rotate(rot, Offset(p.x, p.y + h * 0.22f)) {
            drawOval(if (dx > 0) shade else fur, Offset(p.x - h * 0.07f, p.y - h * 0.2f), Size(h * 0.14f, h * 0.42f))
            drawOval(pink, Offset(p.x - h * 0.035f, p.y - h * 0.14f), Size(h * 0.07f, h * 0.3f))
        }
    }
    drawCircle(Color.White, h * 0.09f, Offset(c.x + h * 0.32f, c.y - h * 0.08f))
    drawOval(fur, Offset(c.x - h * 0.2f, c.y - h * 0.45f), Size(h * 0.55f, h * 0.48f))
    drawOval(shade, Offset(c.x + h * 0.02f, c.y - h * 0.18f), Size(h * 0.3f, h * 0.2f))
    drawOval(fur, Offset(c.x - h * 0.12f, c.y - h * 0.05f), Size(h * 0.2f, h * 0.09f))
    // Head.
    val head = Offset(c.x - h * 0.2f, c.y - h * 0.5f)
    drawCircle(fur, h * 0.17f, head)
    drawCircle(Color(0xFF2B2B2B), h * 0.025f, Offset(head.x - h * 0.06f, head.y - h * 0.02f))
    drawCircle(Color.White, h * 0.009f, Offset(head.x - h * 0.066f, head.y - h * 0.03f))
    drawCircle(pink, h * 0.022f, Offset(head.x - h * 0.16f, head.y + h * 0.04f))
    drawCircle(pink.copy(alpha = 0.5f), h * 0.035f, Offset(head.x - h * 0.04f, head.y + h * 0.07f))
    for (dy in listOf(0.03f, 0.06f)) {
        drawLine(Color(0xFF9E9E9E), Offset(head.x - h * 0.15f, head.y + h * dy), Offset(head.x - h * 0.3f, head.y + h * (dy - 0.02f)), strokeWidth = h * 0.006f)
    }
}

private fun DrawScope.basket(c: Offset, w: Float) {
    val rim = c.y - w * 0.2f
    // Eggs sitting in the basket.
    val colors = listOf(Color(0xFFE53935) to Color(0xFFFFD54F), Color(0xFF3D7BF7) to Color(0xFFFFFFFF), Color(0xFF7ED957) to Color(0xFFB15CFF), Color(0xFFFFB400) to Color(0xFFE53935), Color(0xFFB15CFF) to Color(0xFF7ED957))
    colors.forEachIndexed { i, (b, s) -> egg(Offset(c.x + (i - 2) * w * 0.17f, rim - w * 0.06f - (if (i % 2 == 0) 0f else w * 0.05f)), w * 0.24f, b, s, i, (i - 2) * 8f) }
    drawArc(Color(0xFF9C6B3C), 180f, 180f, false, Offset(c.x - w * 0.42f, rim - w * 0.55f), Size(w * 0.84f, w * 0.9f), style = Stroke(w * 0.035f))
    val bowl = Path().apply {
        moveTo(c.x - w / 2, rim)
        lineTo(c.x + w / 2, rim)
        cubicTo(c.x + w * 0.48f, c.y + w * 0.12f, c.x + w * 0.3f, c.y + w * 0.18f, c.x, c.y + w * 0.18f)
        cubicTo(c.x - w * 0.3f, c.y + w * 0.18f, c.x - w * 0.48f, c.y + w * 0.12f, c.x - w / 2, rim)
        close()
    }
    drawPath(bowl, Color(0xFFB07A44))
    clipPath(bowl) {
        var y = rim + w * 0.05f
        while (y < c.y + w * 0.2f) {
            drawLine(Color(0xFF8A5A2E), Offset(c.x - w / 2, y), Offset(c.x + w / 2, y), strokeWidth = w * 0.012f)
            y += w * 0.07f
        }
        var x = c.x - w / 2
        while (x < c.x + w / 2) {
            drawLine(Color(0xFF8A5A2E).copy(alpha = 0.6f), Offset(x, rim), Offset(x, c.y + w * 0.2f), strokeWidth = w * 0.008f)
            x += w * 0.08f
        }
    }
    drawRoundRect(Color(0xFFC08A52), Offset(c.x - w * 0.52f, rim - w * 0.025f), Size(w * 1.04f, w * 0.05f), CornerRadius(w * 0.025f))
    drawCircle(Color(0xFFFFD54F), w * 0.035f, Offset(c.x - w * 0.42f, rim + w * 0.02f))
}

private fun DrawScope.butterfly(c: Offset, s: Float, color: Color, angle: Float) {
    rotate(angle, c) {
        drawOval(color, Offset(c.x - s, c.y - s * 0.8f), Size(s * 0.95f, s * 0.85f))
        drawOval(color, Offset(c.x + s * 0.05f, c.y - s * 0.8f), Size(s * 0.95f, s * 0.85f))
        drawOval(lerpColor(color, Color.White, 0.3f), Offset(c.x - s * 0.75f, c.y - s * 0.05f), Size(s * 0.7f, s * 0.6f))
        drawOval(lerpColor(color, Color.White, 0.3f), Offset(c.x + s * 0.05f, c.y - s * 0.05f), Size(s * 0.7f, s * 0.6f))
        drawLine(Color(0xFF3A2A22), Offset(c.x, c.y - s * 0.7f), Offset(c.x, c.y + s * 0.5f), strokeWidth = s * 0.12f, cap = StrokeCap.Round)
    }
}

private fun DrawScope.drawEaster(k: SceneKit) {
    val c = k.motif
    butterfly(c, k.motifSize * 0.13f, Color(0xFFFFB400), -15f)
    butterfly(Offset(c.x - k.motifSize * 0.36f, c.y + k.motifSize * 0.14f), k.motifSize * 0.09f, Color(0xFFB15CFF), 10f)
    butterfly(Offset(c.x + k.motifSize * 0.34f, c.y + k.motifSize * 0.08f), k.motifSize * 0.1f, Color(0xFF3D7BF7), 20f)
    butterfly(Offset(c.x + k.motifSize * 0.12f, c.y - k.motifSize * 0.2f), k.motifSize * 0.07f, Color(0xFFFF5C8A), -25f)
    k.ground()
    val by = k.groundY(k.leftX) + k.u * 0.02f
    basket(Offset(k.leftX, by - k.u * 0.05f), k.u * 0.3f)
    chick(Offset(k.leftX + k.u * 0.22f, by - k.u * 0.025f), k.u * 0.035f)
    chick(Offset(k.leftX - k.u * 0.2f, by - k.u * 0.02f), k.u * 0.03f)
    bunny(Offset(k.rightX, k.groundY(k.rightX) + k.u * 0.03f), k.u * 0.36f)
    val r = Random(77)
    val eggColors = listOf(Color(0xFFE53935), Color(0xFF3D7BF7), Color(0xFF7ED957), Color(0xFFFFB400), Color(0xFFB15CFF), Color(0xFFFF5C8A))
    repeat(6) { i ->
        val x = k.w * (0.34f + r.nextFloat() * 0.38f)
        egg(Offset(x, k.groundY(x) + k.u * (0.03f + r.nextFloat() * 0.05f)), k.u * 0.07f, eggColors[i], eggColors[(i + 3) % 6], 40 + i, (r.nextFloat() - 0.5f) * 40f)
    }
}

// --- White-red: flags and bunting --------------------------------------------------------------

private fun DrawScope.flag(pole: Offset, height: Float, seed: Float) {
    drawLine(Color(0xFFB0B7BF), pole, Offset(pole.x, pole.y - height), strokeWidth = height * 0.02f, cap = StrokeCap.Round)
    drawCircle(Gold2, height * 0.025f, Offset(pole.x, pole.y - height))
    val fw = height * 0.55f
    val fh = height * 0.34f
    val top = pole.y - height * 0.97f
    fun edge(y0: Float) = (0..12).map { i ->
        val t = i / 12f
        Offset(pole.x + fw * t, y0 + sin(t * 2f * PI.toFloat() * 1.2f + seed) * fh * 0.12f * t)
    }
    val upper = edge(top)
    val middle = edge(top + fh / 2f)
    val lower = edge(top + fh)
    fun band(a: List<Offset>, b: List<Offset>) = Path().apply {
        moveTo(a[0].x, a[0].y)
        a.drop(1).forEach { lineTo(it.x, it.y) }
        b.reversed().forEach { lineTo(it.x, it.y) }
        close()
    }
    drawPath(band(upper, middle), Color(0xFFF5F5F5))
    drawPath(band(middle, lower), PolishRed)
}

private fun DrawScope.drawFlags(k: SceneKit) {
    // Bunting across the sky.
    val y0 = k.h * 0.02f
    val sag = k.h * 0.05f
    fun curve(t: Float) = Offset(k.w * t, y0 + sag * 4f * t * (1f - t))
    drawPath(Path().apply {
        moveTo(0f, y0)
        for (i in 1..40) curve(i / 40f).let { lineTo(it.x, it.y) }
    }, Color.White.copy(alpha = 0.8f), style = Stroke(k.u * 0.004f))
    val n = 18
    for (i in 0 until n) {
        val a = curve((i + 0.1f) / n)
        val b = curve((i + 0.9f) / n)
        val tip = Offset((a.x + b.x) / 2f, (a.y + b.y) / 2f + k.u * 0.055f)
        drawPath(Path().apply { moveTo(a.x, a.y); lineTo(b.x, b.y); lineTo(tip.x, tip.y); close() }, if (i % 2 == 0) Color(0xFFF5F5F5) else PolishRed)
    }
    // White and red balloons.
    val c = k.motif
    listOf(Color(0xFFF5F5F5), PolishRed, Color(0xFFF5F5F5), PolishRed).forEachIndexed { i, color ->
        val dx = (i - 1.5f) * k.motifSize * 0.13f
        balloon(Offset(c.x + dx, c.y + k.motifSize * 0.14f - (if (i % 2 == 0) k.motifSize * 0.05f else 0f)), k.motifSize * 0.085f, color, Offset(c.x, c.y + k.motifSize * 0.42f))
    }
    k.ground()
    flag(Offset(k.leftX, k.groundY(k.leftX) + k.u * 0.03f), k.u * 0.5f, 0f)
    flag(Offset(k.rightX - k.u * 0.12f, k.groundY(k.rightX) + k.u * 0.03f), k.u * 0.38f, 1.3f)
}

// --- Children's Day: kite, balloons, toys --------------------------------------------------------

private fun DrawScope.drawChildrensDay(k: SceneKit) {
    val c = k.motif
    // Bunch of balloons floating up.
    val knot = Offset(c.x + k.motifSize * 0.05f, c.y + k.motifSize * 0.38f)
    val spots = listOf(-0.2f to -0.02f, -0.07f to -0.12f, 0.07f to -0.06f, 0.2f to -0.14f, 0.0f to 0.06f, 0.14f to 0.05f)
    spots.forEachIndexed { i, (dx, dy) ->
        balloon(Offset(c.x + dx * k.motifSize, c.y + dy * k.motifSize), k.motifSize * 0.07f, Rainbow[i], knot)
    }
    k.ground()
    // Kite on the left with its tail and string.
    val kc = Offset(k.leftX + k.u * 0.05f, k.horizon - k.h * 0.28f)
    val ks = k.u * 0.09f
    val top = Offset(kc.x, kc.y - ks)
    val right = Offset(kc.x + ks * 0.7f, kc.y - ks * 0.2f)
    val bottom = Offset(kc.x, kc.y + ks)
    val left = Offset(kc.x - ks * 0.7f, kc.y - ks * 0.2f)
    val mid = Offset(kc.x, kc.y - ks * 0.2f)
    listOf(listOf(top, right, mid) to Color(0xFFFF5A5F), listOf(right, bottom, mid) to Color(0xFFFFB400), listOf(bottom, left, mid) to Color(0xFF00A699), listOf(left, top, mid) to Color(0xFF3D7BF7)).forEach { (p, color) ->
        drawPath(Path().apply { moveTo(p[0].x, p[0].y); lineTo(p[1].x, p[1].y); lineTo(p[2].x, p[2].y); close() }, color)
    }
    drawPath(Path().apply {
        moveTo(bottom.x, bottom.y)
        cubicTo(bottom.x - ks * 0.6f, bottom.y + ks * 0.8f, bottom.x + ks * 0.6f, bottom.y + ks * 1.4f, bottom.x - ks * 0.2f, bottom.y + ks * 2.2f)
    }, Color.White.copy(alpha = 0.8f), style = Stroke(ks * 0.03f))
    listOf(0.35f, 0.65f, 0.95f).forEachIndexed { i, t ->
        val p = Offset(bottom.x + sin(t * 6f) * ks * 0.3f, bottom.y + ks * 2.2f * t)
        drawPath(Path().apply { moveTo(p.x, p.y); lineTo(p.x - ks * 0.15f, p.y - ks * 0.08f); lineTo(p.x - ks * 0.15f, p.y + ks * 0.08f); close() }, Rainbow[i + 2])
        drawPath(Path().apply { moveTo(p.x, p.y); lineTo(p.x + ks * 0.15f, p.y - ks * 0.08f); lineTo(p.x + ks * 0.15f, p.y + ks * 0.08f); close() }, Rainbow[i + 2])
    }
    drawLine(Color.White.copy(alpha = 0.6f), mid, Offset(k.leftX - k.u * 0.05f, k.groundY(k.leftX)), strokeWidth = k.u * 0.003f)
    // Beach ball and a pinwheel.
    val ball = Offset(k.leftX + k.u * 0.12f, k.groundY(k.leftX + k.u * 0.12f) + k.u * 0.01f)
    val br = k.u * 0.06f
    listOf(Color(0xFFFF5A5F), Color(0xFFFFFFFF), Color(0xFF3D7BF7), Color(0xFFFFB400), Color(0xFFFFFFFF), Color(0xFF00A699)).forEachIndexed { i, color ->
        drawArc(color, i * 60f, 60f, true, Offset(ball.x - br, ball.y - br * 2f), Size(br * 2f, br * 2f))
    }
    drawCircle(Color.White, br * 0.18f, Offset(ball.x, ball.y - br))
    val pin = Offset(k.rightX, k.groundY(k.rightX) - k.u * 0.22f)
    drawLine(Color(0xFF8D6E63), Offset(pin.x, pin.y), Offset(pin.x, k.groundY(k.rightX) + k.u * 0.03f), strokeWidth = k.u * 0.01f)
    for (i in 0 until 4) {
        rotate(i * 90f + 20f, pin) {
            drawPath(Path().apply {
                moveTo(pin.x, pin.y)
                lineTo(pin.x, pin.y - k.u * 0.08f)
                cubicTo(pin.x + k.u * 0.06f, pin.y - k.u * 0.07f, pin.x + k.u * 0.06f, pin.y - k.u * 0.02f, pin.x, pin.y)
                close()
            }, Rainbow[i])
        }
    }
    drawCircle(Color(0xFFFFD54F), k.u * 0.01f, pin)
}

// --- Halloween: pumpkins, bats, bare tree --------------------------------------------------------

private fun DrawScope.pumpkin(c: Offset, r: Float, glow: Float) {
    val orange = Color(0xFFF57C00)
    val dark = Color(0xFFC75B00)
    drawRoundRect(Color(0xFF5D7B2F), Offset(c.x - r * 0.08f, c.y - r * 1.05f), Size(r * 0.16f, r * 0.3f), CornerRadius(r * 0.05f))
    for ((dx, wf) in listOf(-0.55f to 0.75f, 0.55f to 0.75f, -0.25f to 0.8f, 0.25f to 0.8f, 0f to 0.7f)) {
        drawOval(if (dx == 0f) orange else lerpColor(orange, dark, 0.35f), Offset(c.x + dx * r - wf * r * 0.6f, c.y - r * 0.85f), Size(wf * r * 1.2f, r * 1.7f))
    }
    val light = Color(0xFFFFD36B)
    if (glow > 0.3f) drawCircle(Brush.radialGradient(listOf(light.copy(alpha = 0.35f * glow), Color.Transparent), c, r * 2f), r * 2f, c)
    fun tri(a: Offset, b: Offset, d: Offset) = Path().apply { moveTo(a.x, a.y); lineTo(b.x, b.y); lineTo(d.x, d.y); close() }
    drawPath(tri(Offset(c.x - r * 0.45f, c.y - r * 0.1f), Offset(c.x - r * 0.15f, c.y - r * 0.1f), Offset(c.x - r * 0.3f, c.y - r * 0.4f)), light)
    drawPath(tri(Offset(c.x + r * 0.15f, c.y - r * 0.1f), Offset(c.x + r * 0.45f, c.y - r * 0.1f), Offset(c.x + r * 0.3f, c.y - r * 0.4f)), light)
    drawPath(Path().apply {
        moveTo(c.x - r * 0.5f, c.y + r * 0.2f)
        listOf(-0.35f to 0.32f, -0.2f to 0.22f, -0.05f to 0.35f, 0.1f to 0.22f, 0.25f to 0.33f, 0.5f to 0.2f).forEach { (x, y) -> lineTo(c.x + x * r, c.y + y * r) }
        cubicTo(c.x + r * 0.35f, c.y + r * 0.6f, c.x - r * 0.35f, c.y + r * 0.6f, c.x - r * 0.5f, c.y + r * 0.2f)
        close()
    }, light)
}

private fun DrawScope.bat(c: Offset, s: Float) {
    val color = Color(0xFF1A1424)
    drawPath(Path().apply {
        moveTo(c.x, c.y)
        cubicTo(c.x - s * 0.4f, c.y - s * 0.5f, c.x - s * 0.8f, c.y - s * 0.55f, c.x - s, c.y - s * 0.3f)
        cubicTo(c.x - s * 0.8f, c.y - s * 0.2f, c.x - s * 0.75f, c.y, c.x - s * 0.62f, c.y + s * 0.1f)
        cubicTo(c.x - s * 0.5f, c.y - s * 0.05f, c.x - s * 0.4f, c.y, c.x - s * 0.3f, c.y + s * 0.15f)
        cubicTo(c.x - s * 0.2f, c.y + s * 0.05f, c.x - s * 0.1f, c.y + s * 0.1f, c.x, c.y + s * 0.2f)
        cubicTo(c.x + s * 0.1f, c.y + s * 0.1f, c.x + s * 0.2f, c.y + s * 0.05f, c.x + s * 0.3f, c.y + s * 0.15f)
        cubicTo(c.x + s * 0.4f, c.y, c.x + s * 0.5f, c.y - s * 0.05f, c.x + s * 0.62f, c.y + s * 0.1f)
        cubicTo(c.x + s * 0.75f, c.y, c.x + s * 0.8f, c.y - s * 0.2f, c.x + s, c.y - s * 0.3f)
        cubicTo(c.x + s * 0.8f, c.y - s * 0.55f, c.x + s * 0.4f, c.y - s * 0.5f, c.x, c.y)
        close()
    }, color)
    drawCircle(color, s * 0.14f, Offset(c.x, c.y - s * 0.02f))
}

private fun DrawScope.branch(from: Offset, angle: Float, length: Float, depth: Int, width: Float, color: Color) {
    val to = Offset(from.x + cos(angle) * length, from.y + sin(angle) * length)
    drawLine(color, from, to, strokeWidth = width, cap = StrokeCap.Round)
    if (depth == 0) return
    branch(to, angle - 0.45f, length * 0.72f, depth - 1, width * 0.68f, color)
    branch(to, angle + 0.38f, length * 0.68f, depth - 1, width * 0.68f, color)
}

private fun DrawScope.drawHalloween(k: SceneKit) {
    drawRect(Color(0xFF3A1D5C).copy(alpha = 0.22f + 0.12f * (1f - k.glow)))
    // A big orange moon behind a flight of bats.
    val c = k.motif
    val mr = k.motifSize * 0.16f
    drawCircle(Brush.radialGradient(listOf(Color(0xFFFFC46B).copy(alpha = 0.4f), Color.Transparent), c, mr * 2.4f), mr * 2.4f, c)
    drawCircle(Color(0xFFFFD58A), mr, c)
    drawCircle(Color(0xFFF2B65E).copy(alpha = 0.6f), mr * 0.18f, Offset(c.x - mr * 0.3f, c.y - mr * 0.2f))
    drawCircle(Color(0xFFF2B65E).copy(alpha = 0.6f), mr * 0.12f, Offset(c.x + mr * 0.35f, c.y + mr * 0.3f))
    listOf(-0.05f to 0.02f to 0.09f, -0.38f to 0.08f to 0.06f, 0.32f to -0.08f to 0.07f, 0.45f to 0.12f to 0.05f, -0.25f to -0.14f to 0.05f).forEach { (p, s) ->
        bat(Offset(c.x + p.first * k.motifSize, c.y + p.second * k.motifSize), k.motifSize * s)
    }
    k.ground()
    branch(Offset(k.leftX - k.u * 0.12f, k.groundY(k.leftX) + k.u * 0.02f), -PI.toFloat() / 2f + 0.08f, k.u * 0.2f, 5, k.u * 0.035f, Color(0xFF2A1F2D))
    pumpkin(Offset(k.leftX + k.u * 0.04f, k.groundY(k.leftX) - k.u * 0.04f), k.u * 0.08f, k.glow)
    pumpkin(Offset(k.rightX, k.groundY(k.rightX) - k.u * 0.05f), k.u * 0.1f, k.glow)
    pumpkin(Offset(k.rightX - k.u * 0.17f, k.groundY(k.rightX - k.u * 0.17f) - k.u * 0.02f), k.u * 0.06f, k.glow)
}
