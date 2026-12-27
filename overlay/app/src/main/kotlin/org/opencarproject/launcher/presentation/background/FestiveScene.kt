package org.opencarproject.launcher.presentation.background

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import org.opencarproject.launcher.core.pure.DayPhase
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

/*
 * Christmas scene (vector, original artwork): Santa's sleigh pulled by four reindeer across the
 * sky with a golden trail, over a snowy village: hills with spruces, a cottage with warm windows
 * and smoke, a decorated Christmas tree with presents and a snowman. Static and deterministic
 * (fixed seeds); lights glow more at dusk and at night. Drawn in place of the place's landscape,
 * on top of the usual sky, Sun/Moon, stars and clouds.
 */

internal class FestivePalette(
    val farSnow: Color,
    val farTree: Color,
    val midSnow: Color,
    val midShadow: Color,
    val nearSnow: Color,
    val nearShadow: Color,
    val tree: Color,
    val treeDark: Color,
    val wall: Color,
    val snowCap: Color,
    /** 0 = daylight (lights barely visible) .. 1 = night (full glow). */
    val glow: Float,
)

internal fun festivePalette(phase: DayPhase): FestivePalette = when (phase) {
    DayPhase.DAY -> FestivePalette(
        Color(0xFFC8D7E6), Color(0xFF4E6E78), Color(0xFFE3ECF5), Color(0xFFB7C9DC),
        Color(0xFFF7FAFD), Color(0xFFCBDAEA), Color(0xFF1E5B3E), Color(0xFF14402C),
        Color(0xFF8A5A3B), Color(0xFFFFFFFF), 0.25f,
    )
    DayPhase.DAWN -> FestivePalette(
        Color(0xFFB9B3C9), Color(0xFF3F4F66), Color(0xFFD9CFDD), Color(0xFFA79BB8),
        Color(0xFFEEE4EA), Color(0xFFB8A9C2), Color(0xFF1A4A38), Color(0xFF11342A),
        Color(0xFF74503A), Color(0xFFF6EEF2), 0.6f,
    )
    DayPhase.DUSK -> FestivePalette(
        Color(0xFF8E87A8), Color(0xFF2E3850), Color(0xFFB9AFC8), Color(0xFF857BA0),
        Color(0xFFD3C9DA), Color(0xFF9A8FB2), Color(0xFF163D31), Color(0xFF0F2B24),
        Color(0xFF5E4033), Color(0xFFE4DCEA), 0.85f,
    )
    DayPhase.NIGHT -> FestivePalette(
        Color(0xFF4A5C7D), Color(0xFF1C2A3F), Color(0xFF6B7FA0), Color(0xFF4C5E80),
        Color(0xFF8FA3C2), Color(0xFF62769A), Color(0xFF0F2E25), Color(0xFF0A1F1A),
        Color(0xFF3E2C26), Color(0xFFB4C4DC), 1f,
    )
}

private val LightColors = listOf(Color(0xFFFFD36B), Color(0xFFFF5A5A), Color(0xFF6EC8FF), Color(0xFF7CF29A), Color(0xFFFFA94D))
private val Gold = Color(0xFFE8B84A)

/** Landscape and the flying sleigh; [horizon] in pixels from the top. */
internal fun DrawScope.drawFestiveScene(horizon: Float, phase: DayPhase) {
    val c = festivePalette(phase)
    val w = size.width
    val h = size.height
    val u = minOf(w, h)
    val landscape = w >= h

    // A narrow landscape card (car split screen): smaller sleigh on the right, clear of the clock.
    val narrow = landscape && w < h * 1.5f
    drawSleighFlight(
        center = when {
            narrow -> Offset(w * 0.7f, h * 0.1f)
            landscape -> Offset(w * 0.48f, h * 0.2f)
            else -> Offset(w * 0.5f, h * 0.17f)
        },
        k = u * (if (narrow) 0.36f else if (landscape) 0.5f else 0.62f) / 300f,
        glow = c.glow,
    )

    // Far ridge with a band of small spruces.
    val farTop = horizon - h * 0.05f
    drawPath(ridge(farTop, h * 0.025f, 1.3f, 0.4f), Brush.verticalGradient(listOf(c.farSnow, c.midShadow), startY = farTop - h * 0.03f, endY = h))
    val farRandom = Random(41)
    repeat(46) {
        val x = farRandom.nextFloat() * w
        val y = ridgeY(x, farTop, h * 0.025f, 1.3f, 0.4f) + h * 0.008f
        drawSpruce(x, y, u * (0.03f + farRandom.nextFloat() * 0.035f), c.farTree, c.farSnow.copy(alpha = 0.7f), tiers = 3, trunk = false)
    }

    // Middle hill: the cottage and bigger spruces at the sides.
    val midTop = horizon + h * (if (landscape) 0.06f else 0.07f)
    drawPath(ridge(midTop, h * 0.03f, 0.8f, 2.1f), Brush.verticalGradient(listOf(c.midSnow, c.midShadow), startY = midTop - h * 0.04f, endY = h))
    val cottageX = w * (if (landscape) 0.7f else 0.66f)
    drawCottage(cottageX, ridgeY(cottageX, midTop, h * 0.03f, 0.8f, 2.1f) + u * 0.012f, u * 0.15f, c)
    val midRandom = Random(57)
    repeat(14) {
        val left = it % 2 == 0
        val x = if (left) midRandom.nextFloat() * w * 0.42f else w * (0.78f + midRandom.nextFloat() * 0.22f)
        val y = ridgeY(x, midTop, h * 0.03f, 0.8f, 2.1f) + u * 0.02f
        drawSpruce(x, y, u * (0.08f + midRandom.nextFloat() * 0.07f), c.tree, c.snowCap, tiers = 4)
    }

    // Near snow with soft drifts.
    val nearTop = horizon + h * (if (landscape) 0.15f else 0.16f)
    drawPath(ridge(nearTop, h * 0.018f, 0.6f, 4.0f), Brush.verticalGradient(listOf(c.nearSnow, c.nearShadow), startY = nearTop - h * 0.02f, endY = h))
    drawSnowSparkle(nearTop, c)

    // The Christmas tree with presents, and a snowman.
    val treeX = w * (if (landscape) 0.16f else 0.24f)
    val treeBase = ridgeY(treeX, nearTop, h * 0.018f, 0.6f, 4.0f) + u * 0.03f
    drawChristmasTree(treeX, treeBase, u * (if (landscape) 0.5f else 0.42f), c)
    val snowmanX = w * (if (landscape) 0.88f else 0.82f)
    drawSnowman(snowmanX, ridgeY(snowmanX, nearTop, h * 0.018f, 0.6f, 4.0f) + u * 0.02f, u * 0.15f, c)
}

/** Light snowfall over the festive scene (bigger, softer flakes than the weather snow). */
internal fun DrawScope.drawFestiveSnow() {
    val random = Random(73)
    val unit = minOf(size.width, size.height)
    repeat(110) {
        val center = Offset(random.nextFloat() * size.width, random.nextFloat() * size.height)
        val r = unit * (0.0025f + random.nextFloat() * 0.005f)
        drawCircle(
            Brush.radialGradient(listOf(Color.White.copy(alpha = 0.85f), Color.White.copy(alpha = 0f)), center, r * 1.6f),
            r * 1.6f, center,
        )
    }
}

// --- landscape ---------------------------------------------------------------------------------

internal fun DrawScope.ridgeY(x: Float, top: Float, amplitude: Float, frequency: Float, phase: Float): Float {
    val t = x / size.width * 2f * PI.toFloat()
    return top + amplitude * (sin(t * frequency + phase) * 0.6f + sin(t * frequency * 2.7f + phase * 1.7f) * 0.4f)
}

internal fun DrawScope.ridge(top: Float, amplitude: Float, frequency: Float, phase: Float): Path = Path().apply {
    moveTo(0f, size.height)
    val steps = 64
    for (i in 0..steps) {
        val x = size.width * i / steps
        lineTo(x, ridgeY(x, top, amplitude, frequency, phase))
    }
    lineTo(size.width, size.height)
    close()
}

private fun DrawScope.drawSnowSparkle(top: Float, c: FestivePalette) {
    val random = Random(19)
    val unit = minOf(size.width, size.height)
    repeat(60) {
        val x = random.nextFloat() * size.width
        val y = top + random.nextFloat() * (size.height - top)
        drawCircle(Color.White.copy(alpha = 0.25f + 0.5f * random.nextFloat() * (0.4f + c.glow * 0.6f)), unit * 0.0016f, Offset(x, y))
    }
}

/** Spruce of [height] standing at ([x], [baseY]), tiers with snowy tips. */
internal fun DrawScope.drawSpruce(x: Float, baseY: Float, height: Float, color: Color, snow: Color, tiers: Int, trunk: Boolean = true) {
    if (trunk) drawRect(Color(0xFF3B2A20), Offset(x - height * 0.04f, baseY - height * 0.12f), Size(height * 0.08f, height * 0.12f))
    val body = height * (if (trunk) 0.9f else 1f)
    val top = baseY - height
    for (i in 0 until tiers) {
        val tierTop = top + i * body * 0.62f / tiers
        val tierBottom = tierTop + body * 0.5f
        val half = height * (0.14f + 0.24f * (i + 1) / tiers)
        drawPath(Path().apply {
            moveTo(x, tierTop)
            lineTo(x + half, tierBottom)
            cubicTo(x + half * 0.5f, tierBottom - body * 0.05f, x - half * 0.5f, tierBottom - body * 0.05f, x - half, tierBottom)
            close()
        }, color)
        // Snow lying on the tier: a lighter wedge along the upper part.
        drawPath(Path().apply {
            val d = (tierBottom - tierTop) * 0.42f
            val sw = half * 0.42f
            moveTo(x, tierTop)
            lineTo(x + sw, tierTop + d)
            cubicTo(x + sw * 0.5f, tierTop + d * 0.8f, x + sw * 0.3f, tierTop + d * 1.05f, x, tierTop + d * 0.85f)
            cubicTo(x - sw * 0.3f, tierTop + d * 1.05f, x - sw * 0.5f, tierTop + d * 0.8f, x - sw, tierTop + d)
            close()
        }, snow)
    }
}

internal fun DrawScope.glowDot(center: Offset, radius: Float, color: Color, glow: Float) {
    if (glow > 0.05f) {
        drawCircle(Brush.radialGradient(listOf(color.copy(alpha = 0.55f * glow), Color.Transparent), center, radius * 4.5f), radius * 4.5f, center)
    }
    drawCircle(color.copy(alpha = 0.65f + 0.35f * glow), radius, center)
}

private fun DrawScope.drawCottage(cx: Float, baseY: Float, width: Float, c: FestivePalette) {
    val wallH = width * 0.55f
    val left = cx - width / 2f
    val wallTop = baseY - wallH
    // Chimney and smoke.
    drawRect(Color(0xFF5B5552), Offset(cx + width * 0.18f, wallTop - width * 0.42f), Size(width * 0.1f, width * 0.3f))
    drawRect(c.snowCap, Offset(cx + width * 0.17f, wallTop - width * 0.44f), Size(width * 0.12f, width * 0.04f))
    repeat(5) { i ->
        val p = Offset(cx + width * (0.24f + i * 0.07f), wallTop - width * (0.5f + i * 0.12f))
        drawCircle(Color(0xFFDDE3EA).copy(alpha = 0.32f - i * 0.05f), width * (0.05f + i * 0.018f), p)
    }
    // Walls with planks.
    drawRect(c.wall, Offset(left, wallTop), Size(width, wallH))
    for (i in 1..5) {
        val y = wallTop + wallH * i / 6f
        drawLine(Color.Black.copy(alpha = 0.18f), Offset(left, y), Offset(left + width, y), strokeWidth = width * 0.008f)
    }
    // Windows (warm light) and door with a wreath.
    val windowColor = lerpColor(Color(0xFFF2DDAE), Color(0xFFFFC75A), c.glow)
    for (wx in listOf(left + width * 0.12f, left + width * 0.66f)) {
        val rect = Rect(wx, wallTop + wallH * 0.28f, wx + width * 0.22f, wallTop + wallH * 0.62f)
        if (c.glow > 0.3f) {
            drawCircle(
                Brush.radialGradient(listOf(Color(0xFFFFC75A).copy(alpha = 0.45f * c.glow), Color.Transparent), rect.center, width * 0.35f),
                width * 0.35f, rect.center,
            )
        }
        drawRect(windowColor, rect.topLeft, rect.size)
        drawLine(c.wall, Offset(rect.center.x, rect.top), Offset(rect.center.x, rect.bottom), strokeWidth = width * 0.016f)
        drawLine(c.wall, Offset(rect.left, rect.center.y), Offset(rect.right, rect.center.y), strokeWidth = width * 0.016f)
        drawRect(c.snowCap, Offset(rect.left - width * 0.01f, rect.bottom), Size(rect.width + width * 0.02f, width * 0.025f))
    }
    val doorLeft = left + width * 0.41f
    drawRoundRect(
        Color(0xFF4A2E22), Offset(doorLeft, wallTop + wallH * 0.36f), Size(width * 0.18f, wallH * 0.64f),
        androidx.compose.ui.geometry.CornerRadius(width * 0.03f),
    )
    val wreath = Offset(doorLeft + width * 0.09f, wallTop + wallH * 0.52f)
    drawCircle(Color(0xFF2E7D4F), width * 0.04f, wreath, style = Stroke(width * 0.018f))
    drawCircle(Color(0xFFD32F2F), width * 0.014f, Offset(wreath.x, wreath.y + width * 0.035f))
    // Roof with a thick layer of snow.
    val eave = width * 0.1f
    val roofTop = wallTop - width * 0.36f
    drawPath(Path().apply {
        moveTo(left - eave, wallTop + width * 0.02f)
        lineTo(cx, roofTop)
        lineTo(left + width + eave, wallTop + width * 0.02f)
        close()
    }, Color(0xFF4A2E25))
    drawPath(Path().apply {
        moveTo(left - eave * 1.1f, wallTop - width * 0.0f)
        lineTo(cx, roofTop - width * 0.05f)
        lineTo(left + width + eave * 1.1f, wallTop)
        cubicTo(left + width + eave * 0.6f, wallTop + width * 0.05f, left + width * 0.8f, wallTop - width * 0.02f, left + width * 0.7f, wallTop + width * 0.03f)
        cubicTo(left + width * 0.6f, wallTop - width * 0.06f, left + width * 0.35f, wallTop + width * 0.02f, left + width * 0.25f, wallTop - width * 0.03f)
        cubicTo(left + width * 0.1f, wallTop + width * 0.04f, left - eave * 0.4f, wallTop + width * 0.02f, left - eave * 1.1f, wallTop)
        close()
    }, c.snowCap)
    // String of lights along the eave.
    val lights = 11
    for (i in 0 until lights) {
        val t = i / (lights - 1f)
        val x = left - eave * 0.8f + (width + eave * 1.6f) * t
        val y = wallTop + width * 0.035f + sin(t * PI.toFloat() * 4f) * width * 0.012f
        glowDot(Offset(x, y), width * 0.014f, LightColors[i % LightColors.size], c.glow)
    }
}

private fun DrawScope.drawChristmasTree(x: Float, baseY: Float, height: Float, c: FestivePalette) {
    // Presents first (in front of the trunk, below the lowest branches they are drawn again).
    drawSpruce(x, baseY, height, c.tree, c.snowCap.copy(alpha = 0.85f), tiers = 5)
    val random = Random(5)
    val top = baseY - height
    fun spot(): Offset {
        val v = 0.12f + random.nextFloat() * 0.74f // depth along the tree
        val half = height * (0.06f + 0.36f * v)
        return Offset(x + (random.nextFloat() * 2f - 1f) * half * 0.85f, top + height * 0.9f * v + height * 0.06f)
    }
    // Garland: gold swags across the tree.
    for (i in 1..4) {
        val v = i / 5f
        val y = top + height * 0.9f * v
        val half = height * (0.06f + 0.36f * v) * 0.9f
        drawPath(Path().apply {
            moveTo(x - half, y - height * 0.02f)
            cubicTo(x - half * 0.3f, y + height * 0.05f, x + half * 0.3f, y + height * 0.05f, x + half, y - height * 0.02f)
        }, Gold.copy(alpha = 0.9f), style = Stroke(height * 0.008f, cap = StrokeCap.Round))
    }
    // Baubles.
    val baubles = listOf(Color(0xFFD32F2F), Color(0xFFE8B84A), Color(0xFF3F7FD6), Color(0xFFC2185B))
    repeat(16) { i ->
        val p = spot()
        val r = height * 0.02f
        drawCircle(baubles[i % baubles.size], r, p)
        drawCircle(Color.White.copy(alpha = 0.6f), r * 0.35f, Offset(p.x - r * 0.35f, p.y - r * 0.35f))
    }
    // Lights.
    repeat(26) { i -> glowDot(spot(), height * 0.008f, LightColors[i % LightColors.size], c.glow) }
    // Star on top.
    val star = Offset(x, top - height * 0.02f)
    drawCircle(
        Brush.radialGradient(listOf(Color(0xFFFFE08A).copy(alpha = 0.35f + 0.45f * c.glow), Color.Transparent), star, height * 0.16f),
        height * 0.16f, star,
    )
    drawPath(starPath(star, height * 0.065f, height * 0.027f), Color(0xFFFFD54F))
    // Presents under the tree.
    val gifts = listOf(Triple(-0.2f, Color(0xFFC62828), Color(0xFFFFD54F)), Triple(0.12f, Color(0xFF2E7D4F), Color(0xFFF5F5F5)), Triple(-0.02f, Color(0xFF3F51B5), Color(0xFFE8B84A)))
    gifts.forEachIndexed { i, (dx, box, ribbon) ->
        val gw = height * (0.13f - i * 0.02f)
        val gh = height * (0.09f - i * 0.01f)
        val gx = x + dx * height - gw / 2f
        val gy = baseY - gh + height * 0.01f
        drawRect(box, Offset(gx, gy), Size(gw, gh))
        drawRect(ribbon, Offset(gx + gw * 0.44f, gy), Size(gw * 0.12f, gh))
        drawRect(ribbon, Offset(gx, gy + gh * 0.4f), Size(gw, gh * 0.14f))
        drawCircle(ribbon, gw * 0.09f, Offset(gx + gw * 0.42f, gy - gw * 0.04f), style = Stroke(gw * 0.05f))
        drawCircle(ribbon, gw * 0.09f, Offset(gx + gw * 0.58f, gy - gw * 0.04f), style = Stroke(gw * 0.05f))
    }
}

private fun DrawScope.drawSnowman(x: Float, baseY: Float, height: Float, c: FestivePalette) {
    val r1 = height * 0.24f
    val r2 = height * 0.18f
    val r3 = height * 0.13f
    val c1 = Offset(x, baseY - r1)
    val c2 = Offset(x, c1.y - r1 - r2 * 0.7f)
    val c3 = Offset(x, c2.y - r2 - r3 * 0.7f)
    // Arms (twigs).
    val twig = Color(0xFF5A3D2B)
    drawLine(twig, Offset(x - r2 * 0.8f, c2.y), Offset(x - r2 * 2.1f, c2.y - r2 * 0.9f), strokeWidth = height * 0.025f, cap = StrokeCap.Round)
    drawLine(twig, Offset(x + r2 * 0.8f, c2.y), Offset(x + r2 * 2.0f, c2.y - r2 * 1.1f), strokeWidth = height * 0.025f, cap = StrokeCap.Round)
    for (center in listOf(c1 to r1, c2 to r2, c3 to r3)) {
        drawCircle(
            Brush.radialGradient(listOf(c.nearSnow, c.nearShadow), Offset(center.first.x - center.second * 0.3f, center.first.y - center.second * 0.4f), center.second * 1.4f),
            center.second, center.first,
        )
    }
    // Scarf, face, buttons, hat.
    drawRoundRect(Color(0xFFD32F2F), Offset(x - r3 * 1.05f, c3.y + r3 * 0.6f), Size(r3 * 2.1f, r3 * 0.38f), androidx.compose.ui.geometry.CornerRadius(r3 * 0.2f))
    drawRect(Color(0xFFD32F2F), Offset(x + r3 * 0.35f, c3.y + r3 * 0.8f), Size(r3 * 0.32f, r3 * 0.9f))
    drawCircle(Color(0xFF222222), r3 * 0.1f, Offset(x - r3 * 0.35f, c3.y - r3 * 0.2f))
    drawCircle(Color(0xFF222222), r3 * 0.1f, Offset(x + r3 * 0.35f, c3.y - r3 * 0.2f))
    drawPath(Path().apply {
        moveTo(x, c3.y - r3 * 0.05f)
        lineTo(x + r3 * 0.85f, c3.y + r3 * 0.12f)
        lineTo(x, c3.y + r3 * 0.18f)
        close()
    }, Color(0xFFF57C00))
    for (i in 0..2) drawCircle(Color(0xFF222222), r2 * 0.09f, Offset(x, c2.y - r2 * 0.45f + i * r2 * 0.45f))
    drawRect(Color(0xFF1E1E22), Offset(x - r3 * 1.0f, c3.y - r3 * 0.95f), Size(r3 * 2.0f, r3 * 0.16f))
    drawRect(Color(0xFF1E1E22), Offset(x - r3 * 0.65f, c3.y - r3 * 1.75f), Size(r3 * 1.3f, r3 * 0.85f))
    drawRect(Color(0xFFC62828), Offset(x - r3 * 0.65f, c3.y - r3 * 1.1f), Size(r3 * 1.3f, r3 * 0.16f))
}

internal fun starPath(center: Offset, outer: Float, inner: Float): Path = Path().apply {
    for (i in 0 until 10) {
        val r = if (i % 2 == 0) outer else inner
        val a = -PI / 2 + i * PI / 5
        val p = Offset(center.x + (r * cos(a)).toFloat(), center.y + (r * sin(a)).toFloat())
        if (i == 0) moveTo(p.x, p.y) else lineTo(p.x, p.y)
    }
    close()
}

internal fun lerpColor(a: Color, b: Color, t: Float) = androidx.compose.ui.graphics.lerp(a, b, t.coerceIn(0f, 1f))

// --- Santa's sleigh ---------------------------------------------------------------------------
// Drawn in its own units: the group (sleigh and four reindeer) spans about x -150..150, y -60..30,
// heading right and slightly upwards.

private fun DrawScope.drawSleighFlight(center: Offset, k: Float, glow: Float) {
    withTransform({
        translate(center.x, center.y)
        rotate(-9f, Offset.Zero)
        scale(k, k, Offset.Zero)
    }) {
        // Soft halo so the group reads against any sky.
        drawCircle(
            Brush.radialGradient(listOf(Color(0xFFFFF3C4).copy(alpha = 0.08f + 0.10f * glow), Color.Transparent), Offset(-20f, -12f), 150f),
            150f, Offset(-20f, -12f),
        )
        drawTrail()
        drawReindeer(Offset(94f, -12f), far = true)
        drawReindeer(Offset(18f, -8f), far = true)
        drawHarness()
        drawSleigh()
        drawReindeer(Offset(84f, -2f), far = false)
        drawReindeer(Offset(8f, 2f), far = false)
    }
}

private fun DrawScope.drawTrail() {
    val random = Random(5)
    repeat(70) {
        val t = random.nextFloat()
        val x = -150f - t * 240f + (random.nextFloat() - 0.5f) * 14f
        val y = 16f + t * t * 120f + (random.nextFloat() - 0.5f) * (6f + t * 22f)
        val r = 2.6f * (1f - t) + 0.6f
        val color = if (it % 3 == 0) Color.White else Color(0xFFFFE08A)
        drawCircle(color.copy(alpha = 0.95f * (1f - t)), r, Offset(x, y))
    }
    repeat(7) {
        val t = 0.08f + it * 0.12f
        val center = Offset(-150f - t * 240f, 12f + t * t * 120f - 6f)
        drawPath(sparkle(center, 7f * (1f - t) + 2f), Color(0xFFFFF4C8).copy(alpha = 0.95f * (1f - t * 0.8f)))
    }
}

internal fun sparkle(c: Offset, r: Float) = Path().apply {
    moveTo(c.x, c.y - r)
    cubicTo(c.x + r * 0.12f, c.y - r * 0.12f, c.x + r * 0.12f, c.y - r * 0.12f, c.x + r, c.y)
    cubicTo(c.x + r * 0.12f, c.y + r * 0.12f, c.x + r * 0.12f, c.y + r * 0.12f, c.x, c.y + r)
    cubicTo(c.x - r * 0.12f, c.y + r * 0.12f, c.x - r * 0.12f, c.y + r * 0.12f, c.x - r, c.y)
    cubicTo(c.x - r * 0.12f, c.y - r * 0.12f, c.x - r * 0.12f, c.y - r * 0.12f, c.x, c.y - r)
    close()
}

private fun DrawScope.drawHarness() {
    val strap = Stroke(1.6f, cap = StrokeCap.Round)
    // Traces from the sleigh's front to both pairs, and the reins from Santa's hands.
    for (target in listOf(Offset(-6f, 0f), Offset(70f, -4f))) {
        drawLine(Color(0xFF6D3B1F), Offset(-70f, 2f), target, strokeWidth = 2.2f, cap = StrokeCap.Round)
    }
    drawPath(Path().apply {
        moveTo(-98f, -12f)
        cubicTo(-60f, -16f, -20f, -14f, 30f, -24f)
    }, Gold, style = strap)
    drawPath(Path().apply {
        moveTo(-98f, -12f)
        cubicTo(-40f, -20f, 40f, -22f, 104f, -32f)
    }, Gold, style = strap)
}

private fun DrawScope.drawSleigh() {
    val red = Color(0xFFC62828)
    val redDark = Color(0xFF8E1C1C)
    // Sack of presents behind Santa.
    drawOval(Color(0xFF7B5B3A), Offset(-156f, -46f), Size(28f, 34f))
    drawRect(Color(0xFF2E7D4F), Offset(-150f, -56f), Size(10f, 10f))
    drawRect(Color(0xFFE8B84A), Offset(-141f, -60f), Size(9f, 12f))
    drawRect(Color(0xFFC2185B), Offset(-132f, -54f), Size(8f, 8f))
    // Santa: coat, arm, head with beard and hat.
    drawOval(Color(0xFFD32F2F), Offset(-132f, -34f), Size(30f, 34f))
    drawRect(Color(0xFF222222), Offset(-131f, -16f), Size(28f, 4f))
    drawRect(Gold, Offset(-120f, -17f), Size(6f, 6f))
    drawLine(Color(0xFFD32F2F), Offset(-110f, -24f), Offset(-99f, -13f), strokeWidth = 7f, cap = StrokeCap.Round)
    drawCircle(Color(0xFFF5F5F5), 3.6f, Offset(-100f, -14f))
    drawCircle(Color(0xFF2B2B2B), 3.2f, Offset(-97f, -12f))
    drawCircle(Color(0xFFF1C6A8), 8f, Offset(-115f, -42f))
    drawPath(Path().apply {
        moveTo(-124f, -42f)
        cubicTo(-125f, -24f, -105f, -24f, -106f, -42f)
        cubicTo(-109f, -38f, -121f, -38f, -124f, -42f)
        close()
    }, Color(0xFFF5F5F5))
    drawOval(Color(0xFFF5F5F5), Offset(-119f, -41.5f), Size(10f, 4f))
    drawCircle(Color(0xFFE8998A), 2f, Offset(-112f, -42.5f))
    drawCircle(Color(0xFF2B2B2B), 1.1f, Offset(-113f, -46f))
    drawPath(Path().apply {
        moveTo(-124f, -48f)
        cubicTo(-124f, -60f, -112f, -62f, -106f, -50f)
        cubicTo(-118f, -54f, -128f, -56f, -134f, -54f)
        close()
    }, Color(0xFFD32F2F))
    drawRoundRect(Color(0xFFF5F5F5), Offset(-126f, -51f), Size(22f, 5f), androidx.compose.ui.geometry.CornerRadius(2.5f))
    drawCircle(Color(0xFFF5F5F5), 3.8f, Offset(-135f, -53f))
    // Sleigh body with a gold trim and a curled front.
    val body = Path().apply {
        moveTo(-152f, -30f)
        cubicTo(-147f, -12f, -149f, 6f, -140f, 12f)
        lineTo(-88f, 12f)
        cubicTo(-76f, 12f, -68f, 4f, -66f, -8f)
        cubicTo(-64f, -18f, -72f, -24f, -78f, -18f)
        cubicTo(-83f, -12f, -86f, -6f, -96f, -6f)
        lineTo(-134f, -6f)
        cubicTo(-140f, -6f, -142f, -22f, -152f, -30f)
        close()
    }
    drawPath(body, red)
    drawPath(Path().apply {
        moveTo(-142f, 6f)
        lineTo(-90f, 6f)
        cubicTo(-80f, 6f, -74f, 0f, -72f, -8f)
        lineTo(-72f, 12f)
        lineTo(-140f, 12f)
        close()
    }, redDark)
    drawPath(body, Gold, style = Stroke(2.2f, join = StrokeJoin.Round))
    drawCircle(Gold, 2.4f, Offset(-77f, -16f))
    // Runners.
    val runner = Stroke(3f, cap = StrokeCap.Round)
    drawLine(Gold, Offset(-138f, 12f), Offset(-138f, 22f), strokeWidth = 2.4f)
    drawLine(Gold, Offset(-96f, 12f), Offset(-96f, 22f), strokeWidth = 2.4f)
    drawPath(Path().apply {
        moveTo(-154f, 22f)
        lineTo(-82f, 22f)
        cubicTo(-68f, 22f, -60f, 12f, -66f, 5f)
    }, Gold, style = runner)
}

private fun DrawScope.drawReindeer(at: Offset, far: Boolean) {
    val fur = if (far) Color(0xFF6B4430) else Color(0xFF8B5A3C)
    val belly = if (far) Color(0xFF8A6A52) else Color(0xFFC79A72)
    val antler = if (far) Color(0xFFB8A27F) else Color(0xFFDCC7A2)
    val hoof = Color(0xFF3A2A22)
    val leg = Stroke(4f, cap = StrokeCap.Round, join = StrokeJoin.Round)
    fun p(x: Float, y: Float) = Offset(at.x + x, at.y + y)
    fun legPath(points: List<Offset>) = Path().apply {
        moveTo(points[0].x, points[0].y)
        for (i in 1 until points.size) lineTo(points[i].x, points[i].y)
    }
    // Legs in a flying gallop: front ones reach forward, hind ones stretch back.
    drawPath(legPath(listOf(p(-14f, 4f), p(-26f, 12f), p(-37f, 10f))), fur, style = leg)
    drawPath(legPath(listOf(p(-10f, 6f), p(-20f, 15f), p(-29f, 18f))), fur, style = leg)
    drawPath(legPath(listOf(p(13f, 4f), p(25f, 0f), p(31f, 6f))), fur, style = leg)
    drawPath(legPath(listOf(p(10f, 7f), p(22f, 10f), p(26f, 17f))), fur, style = leg)
    for (h in listOf(p(-37f, 10f), p(-29f, 18f), p(31f, 6f), p(26f, 17f))) drawCircle(hoof, 2.4f, h)
    // Body, belly, tail.
    drawOval(fur, p(-23f, -9f), Size(46f, 19f))
    drawOval(belly.copy(alpha = 0.7f), p(-15f, 1f), Size(30f, 7f))
    drawOval(Color(0xFFF3EDE4), p(-27f, -10f), Size(7f, 5f))
    // Neck and head.
    drawPath(Path().apply {
        moveTo(12f + at.x, -7f + at.y)
        cubicTo(18f + at.x, -14f + at.y, 23f + at.x, -21f + at.y, 27f + at.x, -25f + at.y)
        lineTo(34f + at.x, -21f + at.y)
        cubicTo(28f + at.x, -14f + at.y, 24f + at.x, -4f + at.y, 18f + at.x, 4f + at.y)
        close()
    }, fur)
    drawOval(fur, p(25f, -31f), Size(17f, 10f))
    drawOval(belly, p(37f, -28f), Size(8f, 6f))
    drawCircle(Color(0xFF2B1D16), 1.6f, p(44.5f, -25.5f))
    drawCircle(Color(0xFF1B1B1B), 1.1f, p(31f, -28f))
    drawOval(fur, p(22f, -33f), Size(7f, 4f))
    // Collar with a bell.
    drawLine(Color(0xFFC62828), p(21f, -15f), p(27f, -9f), strokeWidth = 3.2f, cap = StrokeCap.Round)
    drawCircle(Gold, 2f, p(26f, -7f))
    // Antlers.
    val horn = Stroke(2f, cap = StrokeCap.Round, join = StrokeJoin.Round)
    drawPath(legPath(listOf(p(29f, -30f), p(25f, -38f), p(19f, -44f))), antler, style = horn)
    drawPath(legPath(listOf(p(25f, -38f), p(29f, -45f))), antler, style = horn)
    drawPath(legPath(listOf(p(22f, -41f), p(21f, -48f))), antler, style = horn)
    drawPath(legPath(listOf(p(32f, -31f), p(31f, -39f), p(27f, -46f))), antler.copy(alpha = 0.8f), style = horn)
    drawPath(legPath(listOf(p(31f, -39f), p(35f, -45f))), antler.copy(alpha = 0.8f), style = horn)
}
