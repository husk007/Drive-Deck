package org.opencarproject.launcher.presentation.background

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationManager
import android.util.Log
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.DriveDeckRules
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.core.pure.LandscapeKind
import org.opencarproject.launcher.core.pure.LunarPhase
import org.opencarproject.launcher.core.pure.RegionResolver
import org.opencarproject.launcher.core.pure.RegionalScene
import org.opencarproject.launcher.core.pure.SceneNames
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.SkyCondition
import org.opencarproject.launcher.core.pure.ViewportRules
import org.opencarproject.launcher.core.pure.WallpaperEnvironment
import org.opencarproject.launcher.core.pure.WallpaperEnvironmentResolver
import org.opencarproject.launcher.core.pure.WallpaperState
import org.opencarproject.launcher.data.source.DriveDeckPreferences
import org.opencarproject.launcher.data.source.WeatherSource
import org.opencarproject.launcher.presentation.common.CurrentWeather
import java.time.Instant
import java.time.ZoneId
import kotlin.random.Random

private data class SceneryColors(val skyTop: Color, val skyBottom: Color, val land: Color, val accent: Color)

private fun colors(phase: DayPhase): SceneryColors = when (phase) {
    DayPhase.DAWN -> SceneryColors(Color(0xFF26334D), Color(0xFF745B64), Color(0xFF243847), Color(0xFF8DA7B5))
    DayPhase.DAY -> SceneryColors(Color(0xFF29445A), Color(0xFF587884), Color(0xFF243F48), Color(0xFF83A4AD))
    DayPhase.DUSK -> SceneryColors(Color(0xFF222943), Color(0xFF775261), Color(0xFF273140), Color(0xFF977C94))
    DayPhase.NIGHT -> SceneryColors(Color(0xFF0B1625), Color(0xFF263045), Color(0xFF131F2E), Color(0xFF4A627C))
}

/** Own weather refresh only if nobody (the dock pill) delivered weather for this long. */
private const val OWN_WEATHER_AFTER_MS = 20 * 60 * 1000L

/**
 * DriveDeck regional wallpaper: a static vector scene (no downloaded imagery, no animation).
 *
 * Inputs: manual scene or approximate location (stabilised over two checks), clock and the local
 * sunrise/sunset, season, Moon phase (approximate) and the weather already fetched by the dock
 * (Open-Meteo), with its age. Missing or too old weather is drawn as a neutral sky, never as
 * sunshine. Demo overrides from the settings are always marked "DEMO" on screen.
 *
 * The Canvas uses the measured viewport, not an assumed Toyota resolution.
 */
@Composable
fun RegionalWallpaper() {
    val context = LocalContext.current.applicationContext
    val density = LocalDensity.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val prefs = remember { DriveDeckPreferences(context) }
    val settings by prefs.flow.collectAsState(initial = DriveDeckSettings())
    val weather by CurrentWeather.collectAsState()
    var weatherReceivedAt by remember { mutableStateOf<Long?>(null) }
    var located by remember { mutableStateOf<RegionalScene?>(null) }
    var nowMs by remember { mutableLongStateOf(System.currentTimeMillis()) }
    var viewport by remember { mutableStateOf(IntSize.Zero) }

    // Any new value from the dock (or our own fetch) counts as received now.
    LaunchedEffect(weather) { if (weather != null) weatherReceivedAt = System.currentTimeMillis() }

    // One slow tick while Home is visible: clock, location and (if needed) weather.
    LaunchedEffect(context) {
        lifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
            var pending: RegionalScene? = null
            var consecutive = 0
            var lastOwnWeatherAttempt = 0L
            while (true) {
                nowMs = System.currentTimeMillis()
                val location = withContext(Dispatchers.IO) { recentLocation(context) }
                if (location != null) {
                    val next = RegionResolver.resolve(location.latitude, location.longitude)
                    val current = located
                    if (current == null || next == current) {
                        located = next
                        pending = null
                        consecutive = 0
                    } else {
                        consecutive = if (next == pending) consecutive + 1 else 1
                        pending = next
                        if (consecutive >= 2) {
                            located = next
                            pending = null
                            consecutive = 0
                        }
                    }
                }
                val receivedAt = weatherReceivedAt
                val weatherIsOld = receivedAt == null || nowMs - receivedAt > OWN_WEATHER_AFTER_MS
                if (weatherIsOld && nowMs - lastOwnWeatherAttempt > OWN_WEATHER_AFTER_MS) {
                    lastOwnWeatherAttempt = nowMs
                    val source = WeatherSource(context)
                    if (source.hasPermission()) {
                        source.current()?.let { fresh ->
                            CurrentWeather.value = fresh.copy(city = fresh.city ?: CurrentWeather.value?.city)
                            weatherReceivedAt = System.currentTimeMillis()
                        }
                    }
                }
                delay(60_000L)
            }
        }
    }

    val instant = Instant.ofEpochMilli(nowMs)
    val environment = remember(nowMs) { WallpaperEnvironmentResolver.resolve(instant, ZoneId.systemDefault(), null) }
    val currentWeather = weather
    val state = DriveDeckRules.resolve(
        settings = settings,
        located = located,
        automaticPhase = DriveDeckRules.dayPhase(
            nowMs / 1000, currentWeather?.sunriseSeconds, currentWeather?.sunsetSeconds, environment.hour,
        ),
        automaticSeason = environment.season,
        observedSky = DriveDeckRules.sky(currentWeather?.condition),
        freshness = DriveDeckRules.freshness(if (currentWeather != null) weatherReceivedAt else null, nowMs),
    )

    // Logged once per change: no coordinates, only what the wallpaper decided.
    LaunchedEffect(state) {
        Log.i(
            "DriveDeck/Scene",
            "scene=" + state.scene.id + " source=" + state.sceneSource + " phase=" + state.dayPhase +
                " season=" + state.season + " sky=" + state.sky + " weather=" + state.weatherFreshness +
                " demo=" + state.isDemo,
        )
    }

    LaunchedEffect(viewport, density.density) {
        if (viewport.width > 0 && viewport.height > 0) {
            val layout = ViewportRules.fromPixels(viewport.width, viewport.height, (density.density * 160f).toInt())
            Log.i(
                "DriveDeck/Viewport",
                "App viewport " + viewport.width + "x" + viewport.height +
                    " px, " + layout.widthDp.toInt() + "x" + layout.heightDp.toInt() +
                    " dp, density=" + density.density + "; suggested columns=" + layout.suggestedColumns,
            )
        }
    }

    Box(Modifier.fillMaxSize()) {
        Canvas(Modifier.fillMaxSize().onSizeChanged { viewport = it }) {
            val viewportSpec = ViewportRules.fromPixels(size.width.toInt(), size.height.toInt(), (density.density * 160f).toInt())
            drawWallpaper(state, environment, size.height * viewportSpec.horizonFraction)
        }
        if (state.isDemo || settings.showDiagnostics) {
            WallpaperBadge(state, showDetails = settings.showDiagnostics, Modifier.align(Alignment.TopCenter))
        }
    }
}

/** Small, high-contrast label over the wallpaper: DEMO marker and optional diagnostics. */
@Composable
private fun WallpaperBadge(state: WallpaperState, showDetails: Boolean, modifier: Modifier) {
    Column(
        modifier
            .statusBarsPadding()
            .padding(top = 6.dp)
            .background(Color.Black.copy(alpha = 0.55f), RoundedCornerShape(10.dp))
            .padding(horizontal = 10.dp, vertical = 4.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (state.isDemo) {
            Text(
                stringResource(R.string.drivedeck_demo_badge),
                color = Color(0xFFFFC857),
                fontWeight = FontWeight.Bold,
                style = MaterialTheme.typography.labelLarge,
            )
        }
        if (showDetails) {
            val small = MaterialTheme.typography.labelMedium
            Text(
                stringResource(R.string.drivedeck_diag_scene, SceneNames.of(state.scene.id), stringResource(DriveDeckLabels.of(state.sceneSource))),
                color = Color.White, style = small,
            )
            Text(
                stringResource(R.string.drivedeck_diag_weather, stringResource(DriveDeckLabels.of(state.sky)), stringResource(DriveDeckLabels.of(state.weatherFreshness))),
                color = Color.White, style = small,
            )
            Text(
                stringResource(R.string.drivedeck_diag_time, stringResource(DriveDeckLabels.of(state.dayPhase)), stringResource(DriveDeckLabels.of(state.season))),
                color = Color.White, style = small,
            )
        }
    }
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

private fun DrawScope.drawWallpaper(state: WallpaperState, env: WallpaperEnvironment, horizon: Float) {
    val base = seasonalColors(colors(state.dayPhase), state.season)
    val overcast = if (state.dayPhase == DayPhase.NIGHT) Color(0xFF1A2230) else Color(0xFF5E6872)
    val grey = state.sky.cloudiness
    val palette = base.copy(
        skyTop = lerp(base.skyTop, overcast, grey),
        skyBottom = lerp(base.skyBottom, overcast, grey),
        land = if (state.sky.isWet) lerp(base.land, Color.Black, 0.18f) else base.land,
    )
    drawRect(brush = Brush.verticalGradient(listOf(palette.skyTop, palette.skyBottom), endY = horizon * 1.1f))

    if (state.sky.isClearish) {
        if (state.dayPhase == DayPhase.NIGHT) {
            drawStars(horizon)
            if (env.phase != LunarPhase.NEW) drawMoon(env)
        } else {
            drawSun(state.dayPhase, horizon)
        }
    }
    drawClouds(state.sky, state.dayPhase, horizon)

    val lit = state.dayPhase == DayPhase.NIGHT || state.dayPhase == DayPhase.DUSK
    when (state.scene.kind) {
        LandscapeKind.SEA -> drawSea(horizon, palette)
        LandscapeKind.MOUNTAINS -> drawMountains(horizon, palette, snowCaps = state.season == Season.WINTER)
        LandscapeKind.LAKES -> drawLakes(horizon, palette)
        LandscapeKind.CITY -> drawCity(horizon, palette, state.scene.id, lit)
        LandscapeKind.FIELDS -> drawFields(horizon, palette)
    }

    when (state.sky) {
        SkyCondition.FOG -> drawFog(horizon)
        SkyCondition.DRIZZLE -> drawRain(count = 70, lengthFactor = 0.022f, alpha = 0.22f, width = 1f)
        SkyCondition.RAIN -> drawRain(count = 150, lengthFactor = 0.04f, alpha = 0.30f, width = 1.4f)
        SkyCondition.STORM -> drawRain(count = 230, lengthFactor = 0.055f, alpha = 0.36f, width = 1.7f)
        SkyCondition.SNOW -> drawSnow()
        else -> Unit
    }

    // Readability veil: central icons/text must remain dominant over decoration.
    drawRect(
        brush = Brush.verticalGradient(
            listOf(Color.Black.copy(alpha = 0.38f), Color.Black.copy(alpha = 0.16f), Color.Black.copy(alpha = 0.38f)),
        ),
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

/** Approximate sun placement by phase (not an ephemeris): low-left at dawn, high at day, low-right at dusk. */
private fun DrawScope.drawSun(phase: DayPhase, horizon: Float) {
    val (fx, fy, tint) = when (phase) {
        DayPhase.DAWN -> Triple(0.18f, 0.82f, Color(0xFFFFC9A0))
        DayPhase.DUSK -> Triple(0.80f, 0.80f, Color(0xFFFFB38A))
        else -> Triple(0.70f, 0.28f, Color(0xFFFFF1C8))
    }
    val center = Offset(size.width * fx, horizon * fy)
    val radius = minOf(size.width, size.height) * 0.05f
    drawCircle(
        Brush.radialGradient(listOf(tint.copy(alpha = 0.35f), Color.Transparent), center, radius * 4f),
        radius * 4f, center,
    )
    drawCircle(tint.copy(alpha = 0.9f), radius, center)
}

private fun DrawScope.drawClouds(sky: SkyCondition, phase: DayPhase, horizon: Float) {
    val (count, alpha) = when (sky) {
        SkyCondition.CLEAR -> return
        SkyCondition.PARTLY_CLOUDY -> 3 to 0.30f
        SkyCondition.UNKNOWN -> 2 to 0.18f
        SkyCondition.FOG -> 3 to 0.25f
        SkyCondition.STORM -> 8 to 0.62f
        else -> 6 to 0.45f
    }
    val tone = when {
        sky == SkyCondition.STORM -> Color(0xFF2E3640)
        phase == DayPhase.NIGHT -> Color(0xFF3A4556)
        else -> Color(0xFFD9DEE3)
    }
    val random = Random(11)
    val unit = size.width * 0.06f
    repeat(count) { index ->
        val cx = size.width * ((index + 0.5f) / count) + (random.nextFloat() - 0.5f) * size.width * 0.12f
        val cy = horizon * (0.12f + random.nextFloat() * 0.45f)
        val scale = 0.8f + random.nextFloat() * 0.9f
        val color = tone.copy(alpha = alpha)
        drawOval(color, Offset(cx - unit * 1.6f * scale, cy - unit * 0.35f * scale), Size(unit * 3.2f * scale, unit * 0.8f * scale))
        drawCircle(color, unit * 0.55f * scale, Offset(cx - unit * 0.6f * scale, cy - unit * 0.25f * scale))
        drawCircle(color, unit * 0.75f * scale, Offset(cx + unit * 0.3f * scale, cy - unit * 0.4f * scale))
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
        else -> listOf(.16f, .21f, .28f, .35f, .19f, .26f, .30f, .21f, .24f, .17f)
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

/** Approximate illuminated disk, clipped to the circular Moon silhouette. */
private fun DrawScope.drawMoon(env: WallpaperEnvironment) {
    val radius = minOf(size.width, size.height) * 0.045f
    val center = Offset(size.width * 0.83f, size.height * 0.17f)
    drawCircle(Color(0xFF36445B), radius, center)
    val waxing = env.phase == LunarPhase.WAXING_CRESCENT ||
        env.phase == LunarPhase.FIRST_QUARTER || env.phase == LunarPhase.WAXING_GIBBOUS
    val illumination = env.illuminatedFraction.toFloat().coerceIn(0f, 1f)
    val lit = Color(0xFFE2DCC9)
    // Simple clipped vertical strips produce a recognisable phase without bitmap assets.
    val slices = 64
    for (i in 0 until slices) {
        val x = -radius + 2f * radius * (i + 0.5f) / slices
        val norm = x / radius
        val edge = kotlin.math.sqrt((1f - norm * norm).coerceAtLeast(0f)) * radius
        val litSide = if (waxing) norm > 1f - 2f * illumination else norm < 2f * illumination - 1f
        if (litSide) {
            drawLine(
                lit, Offset(center.x + x, center.y - edge),
                // Slightly wider than a slice so neighbours overlap: no visible gaps between strips.
                Offset(center.x + x, center.y + edge), strokeWidth = radius * 2f / slices + 1.5f,
            )
        }
    }
}
