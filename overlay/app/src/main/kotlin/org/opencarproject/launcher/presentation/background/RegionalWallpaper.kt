package org.opencarproject.launcher.presentation.background

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationManager
import android.util.Log
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.IntSize
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.withContext
import org.opencarproject.launcher.core.pure.LandscapeKind
import org.opencarproject.launcher.core.pure.RegionResolver
import org.opencarproject.launcher.core.pure.RegionalScene
import org.opencarproject.launcher.core.pure.ViewportRules
import java.util.Calendar
import java.time.Instant
import java.time.ZoneId
import org.opencarproject.launcher.core.pure.WallpaperEnvironmentResolver
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.LunarPhase
import org.opencarproject.launcher.core.pure.WallpaperEnvironment

private enum class DayPhase { DAWN, DAY, DUSK, NIGHT }

private data class SceneryColors(val skyTop: Color, val skyBottom: Color, val land: Color, val accent: Color)

private fun colors(phase: DayPhase): SceneryColors = when (phase) {
    DayPhase.DAWN -> SceneryColors(Color(0xFF26334D), Color(0xFF745B64), Color(0xFF243847), Color(0xFF8DA7B5))
    DayPhase.DAY -> SceneryColors(Color(0xFF29445A), Color(0xFF587884), Color(0xFF243F48), Color(0xFF83A4AD))
    DayPhase.DUSK -> SceneryColors(Color(0xFF222943), Color(0xFF775261), Color(0xFF273140), Color(0xFF977C94))
    DayPhase.NIGHT -> SceneryColors(Color(0xFF0B1625), Color(0xFF263045), Color(0xFF131F2E), Color(0xFF4A627C))
}

/**
 * No downloaded imagery and no animated transitions. Canvas uses its measured viewport
 * size, not an assumed Toyota screen resolution. Regional switch is stabilised over
 * consecutive location checks so crossing a city boundary does not cause flicker.
 */
@Composable
fun RegionalWallpaper() {
    val context = LocalContext.current.applicationContext
    val density = LocalDensity.current
    var scene by remember { mutableStateOf(RegionResolver.DEFAULT) }
    var phase by remember { mutableStateOf(dayPhase()) }
    var viewport by remember { mutableStateOf(IntSize.Zero) }
    var environment by remember { mutableStateOf(WallpaperEnvironmentResolver.resolve(Instant.now(), ZoneId.systemDefault(), null)) }

    LaunchedEffect(context) {
        var firstFix = true
        var pending: RegionalScene? = null
        var consecutive = 0
        while (isActive) {
            phase = dayPhase()
            environment = WallpaperEnvironmentResolver.resolve(Instant.now(), ZoneId.systemDefault(), null)
            val location = withContext(Dispatchers.IO) { recentLocation(context) }
            if (location != null) {
                val next = RegionResolver.resolve(location.latitude, location.longitude)
                if (firstFix) {
                    scene = next
                    firstFix = false
                } else if (next == scene) {
                    pending = null
                    consecutive = 0
                } else {
                    consecutive = if (next == pending) consecutive + 1 else 1
                    pending = next
                    if (consecutive >= 2) {
                        scene = next
                        pending = null
                        consecutive = 0
                    }
                }
            }
            delay(60_000L)
        }
    }

    LaunchedEffect(viewport, density.density) {
        if (viewport.width > 0 && viewport.height > 0) {
            val layout = ViewportRules.fromPixels(
                viewport.width, viewport.height, (density.density * 160f).toInt()
            )
            Log.i("DriveDeck/Viewport",
                "App viewport " + viewport.width + "x" + viewport.height +
                " px, " + layout.widthDp.toInt() + "x" + layout.heightDp.toInt() +
                " dp; suggested columns=" + layout.suggestedColumns
            )
        }
    }

    Canvas(Modifier.fillMaxSize().onSizeChanged { viewport = it }) {
        val viewportSpec = ViewportRules.fromPixels(
            size.width.toInt(), size.height.toInt(), (density.density * 160f).toInt()
        )
        val palette = seasonalColors(colors(phase), environment.season)
        if (phase == DayPhase.NIGHT && environment.phase != LunarPhase.NEW) {
            drawMoon(environment, palette)
        }
        drawRect(brush = Brush.verticalGradient(listOf(palette.skyTop, palette.skyBottom)))
        val horizon = size.height * viewportSpec.horizonFraction
        when (scene.kind) {
            LandscapeKind.SEA -> drawSea(horizon, palette)
            LandscapeKind.MOUNTAINS -> drawMountains(horizon, palette)
            LandscapeKind.LAKES -> drawLakes(horizon, palette)
            LandscapeKind.CITY -> drawCity(horizon, palette, scene.id)
            LandscapeKind.FIELDS -> drawFields(horizon, palette)
        }
        // Readability veil: central icons/text must remain dominant over decoration.
        drawRect(brush = Brush.verticalGradient(listOf(
            Color.Black.copy(alpha = 0.38f),
            Color.Black.copy(alpha = 0.16f),
            Color.Black.copy(alpha = 0.38f)
        )))
    }
}

private fun dayPhase(): DayPhase = when (Calendar.getInstance().get(Calendar.HOUR_OF_DAY)) {
    in 5..8 -> DayPhase.DAWN
    in 9..16 -> DayPhase.DAY
    in 17..20 -> DayPhase.DUSK
    else -> DayPhase.NIGHT
}

private fun recentLocation(context: Context): Location? {
    val granted = context.checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) ==
        PackageManager.PERMISSION_GRANTED ||
        context.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
    if (!granted) return null
    val manager = context.getSystemService(LocationManager::class.java) ?: return null
    val latest = manager.getProviders(true)
        .mapNotNull { provider -> runCatching { manager.getLastKnownLocation(provider) }.getOrNull() }
        .maxByOrNull { it.elapsedRealtimeNanos }
    return latest?.takeIf { System.currentTimeMillis() - it.time in 0..(15 * 60 * 1000L) }
}

private fun DrawScope.drawSea(horizon: Float, c: SceneryColors) {
    drawRect(c.land, topLeft = Offset(0f, horizon), size = Size(size.width, size.height - horizon))
    repeat(5) { n ->
        val y = horizon + (size.height - horizon) * (n + 1) / 7f
        val start = size.width * (0.12f + (n % 3) * 0.14f)
        drawLine(c.accent.copy(alpha = 0.18f), Offset(start, y),
            Offset((start + size.width * 0.24f).coerceAtMost(size.width), y),
            strokeWidth = 1.5f)
    }
}

private fun DrawScope.drawMountains(horizon: Float, c: SceneryColors) {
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
    drawOval(c.accent.copy(alpha = 0.45f),
        topLeft = Offset(size.width * 0.22f, horizon + size.height * 0.045f),
        size = Size(size.width * 0.56f, size.height * 0.16f))
}

private fun DrawScope.drawCity(horizon: Float, c: SceneryColors, code: String) {
    val heights = when (code) {
        "WARSAW" -> listOf(.13f,.19f,.24f,.38f,.29f,.49f,.22f,.34f,.17f,.25f)
        "KRAKOW" -> listOf(.16f,.25f,.19f,.31f,.35f,.25f,.23f,.26f,.17f,.15f)
        else -> listOf(.16f,.21f,.28f,.35f,.19f,.26f,.30f,.21f,.24f,.17f)
    }
    drawRect(c.land, topLeft = Offset(0f, horizon + size.height * .13f),
        size = Size(size.width, size.height - horizon))
    val cell = size.width / heights.size
    heights.forEachIndexed { idx, level ->
        val top = (horizon + size.height * .16f) - size.height * level
        drawRect(c.land, topLeft = Offset(idx * cell + cell * .08f, top),
            size = Size(cell * .86f, size.height - top))
    }
}

private fun DrawScope.drawFields(horizon: Float, c: SceneryColors) {
    val hills = Path().apply {
        moveTo(0f, horizon + size.height * .08f)
        cubicTo(size.width * .23f, horizon - size.height * .06f,
            size.width * .42f, horizon + size.height * .10f,
            size.width * .64f, horizon + size.height * .02f)
        cubicTo(size.width * .83f, horizon - size.height * .03f,
            size.width * .93f, horizon + size.height * .04f,
            size.width, horizon)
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

/** Approximate illuminated disk, clipped to the circular Moon silhouette. */
private fun DrawScope.drawMoon(env: WallpaperEnvironment, palette: SceneryColors) {
    val radius = minOf(size.width, size.height) * 0.045f
    val center = Offset(size.width * 0.83f, size.height * 0.17f)
    drawCircle(Color(0xFF36445B), radius, center)
    val waxing = env.phase == LunarPhase.WAXING_CRESCENT ||
        env.phase == LunarPhase.FIRST_QUARTER || env.phase == LunarPhase.WAXING_GIBBOUS
    val illumination = env.illuminatedFraction.toFloat().coerceIn(0f, 1f)
    val lit = Color(0xFFE2DCC9)
    // Simple clipped vertical strips produce a recognisable phase without bitmap assets.
    val slices = 48
    for (i in 0 until slices) {
        val x = -radius + 2f * radius * (i + 0.5f) / slices
        val norm = x / radius
        val edge = kotlin.math.sqrt((1f - norm * norm).coerceAtLeast(0f)) * radius
        val litSide = if (waxing) norm > 1f - 2f * illumination else norm < 2f * illumination - 1f
        if (litSide) {
            drawLine(lit, Offset(center.x + x, center.y - edge),
                Offset(center.x + x, center.y + edge), strokeWidth = radius * 2f / slices)
        }
    }
}
