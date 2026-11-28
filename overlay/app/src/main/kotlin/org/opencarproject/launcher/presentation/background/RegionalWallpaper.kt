package org.opencarproject.launcher.presentation.background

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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.core.pure.SceneNames
import org.opencarproject.launcher.core.pure.ViewportRules
import org.opencarproject.launcher.core.pure.WallpaperState
import org.opencarproject.launcher.data.source.DriveDeckPreferences
import org.opencarproject.launcher.presentation.common.CurrentWeather

/**
 * DriveDeck regional wallpaper on the phone: painted scene (assets/drivedeck) or vector fallback,
 * static (no animation). Inputs: manual scene or approximate location (stabilised over two
 * checks), clock and local sunrise/sunset, season, approximate Moon, and the weather with its age.
 * Missing or too old weather is drawn as a neutral sky, never as sunshine. Demo overrides are
 * always marked "DEMO". The Canvas uses the measured viewport, not an assumed car resolution.
 */
@Composable
fun RegionalWallpaper() {
    val context = LocalContext.current.applicationContext
    val density = LocalDensity.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val prefs = remember { DriveDeckPreferences(context) }
    val engine = remember { WallpaperEngine(context) }
    val settings by prefs.flow.collectAsState(initial = DriveDeckSettings())
    val dockWeather by CurrentWeather.collectAsState()
    val weather by DriveDeckWeather.state.collectAsState()
    var nowMs by remember { mutableLongStateOf(System.currentTimeMillis()) }
    var locationTick by remember { mutableLongStateOf(0L) }
    var viewport by remember { mutableStateOf(IntSize.Zero) }
    var art by remember { mutableStateOf<PreparedArt?>(null) }

    LaunchedEffect(dockWeather) { dockWeather?.let(DriveDeckWeather::onDockWeather) }

    // One slow tick while Home is visible: clock, location and (if needed) weather.
    LaunchedEffect(context) {
        lifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
            while (true) {
                withContext(Dispatchers.IO) { engine.updateLocation() }
                locationTick++
                nowMs = System.currentTimeMillis()
                DriveDeckWeather.refreshIfOld(context)
                delay(60_000L)
            }
        }
    }

    val frame = remember(settings, weather, nowMs, locationTick) { engine.frame(settings, weather, nowMs) }
    val state = frame.state

    // Painted scene: both images are decoded off the main thread and swapped in together, so
    // layers of two different places are never mixed. No artwork = vector scene.
    LaunchedEffect(state.scene.id, state.season, state.dayPhase, settings.useArtwork) {
        art = if (!settings.useArtwork) {
            null
        } else {
            val loaded = withContext(Dispatchers.IO) {
                SceneArtRepository.load(context, state.scene.id, state.season, state.dayPhase)
            }
            PreparedArt(loaded.sky, loaded.foreground).takeIf { loaded.sky != null || loaded.foreground != null }
        }
    }

    // Logged once per change: no coordinates, only what the wallpaper decided.
    LaunchedEffect(state, art) {
        Log.i(
            "DriveDeck/Scene",
            "scene=" + state.scene.id + " source=" + state.sceneSource + " phase=" + state.dayPhase +
                " season=" + state.season + " sky=" + state.sky + " weather=" + state.weatherFreshness +
                " demo=" + state.isDemo + " painted=" + (art?.foreground != null),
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
            val spec = ViewportRules.fromPixels(size.width.toInt(), size.height.toInt(), (density.density * 160f).toInt())
            drawWallpaper(state, frame.environment, spec.horizonFraction, art)
        }
        if (state.isDemo || settings.showDiagnostics) {
            WallpaperBadge(state, painted = art?.foreground != null, showDetails = settings.showDiagnostics, Modifier.align(Alignment.TopCenter))
        }
    }
}

/** Small, high-contrast label over the wallpaper: DEMO marker and optional diagnostics. */
@Composable
private fun WallpaperBadge(state: WallpaperState, painted: Boolean, showDetails: Boolean, modifier: Modifier) {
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
            Text(
                stringResource(if (painted) R.string.drivedeck_diag_painted else R.string.drivedeck_diag_vector),
                color = Color.White, style = small,
            )
        }
    }
}
