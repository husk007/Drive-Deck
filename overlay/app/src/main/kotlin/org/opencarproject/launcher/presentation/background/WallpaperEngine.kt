package org.opencarproject.launcher.presentation.background

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationManager
import org.opencarproject.launcher.core.pure.Astronomy
import org.opencarproject.launcher.core.pure.DriveDeckRules
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.core.pure.RegionResolver
import org.opencarproject.launcher.core.pure.RegionalScene
import org.opencarproject.launcher.core.pure.SceneStabilizer
import org.opencarproject.launcher.core.pure.WallpaperEnvironment
import org.opencarproject.launcher.core.pure.WallpaperEnvironmentResolver
import org.opencarproject.launcher.core.pure.WallpaperState
import java.time.Instant
import java.time.ZoneId

/** Everything one frame needs: explicit state plus the (approximate) Moon. */
data class WallpaperFrame(val state: WallpaperState, val environment: WallpaperEnvironment)

/**
 * Turns clock, approximate location, weather and preferences into a [WallpaperFrame]. Shared by
 * the phone wallpaper and the Android Auto screen so both always agree. No coordinates are kept
 * or logged; only the stabilised scene ID.
 */
class WallpaperEngine(context: Context) {
    private val app = context.applicationContext
    private val stabilizer = SceneStabilizer()

    val located: RegionalScene? get() = stabilizer.current

    // Observer for the Sun/Moon, rounded to ~10 km and kept in memory only (never stored or logged).
    private var observerLat = Astronomy.DEFAULT_LATITUDE
    private var observerLon = Astronomy.DEFAULT_LONGITUDE

    /** Blocking; call off the main thread. */
    fun updateLocation() {
        val location = recentLocation() ?: return
        stabilizer.offer(RegionResolver.resolve(location.latitude, location.longitude))
        observerLat = Math.round(location.latitude * 10.0) / 10.0
        observerLon = Math.round(location.longitude * 10.0) / 10.0
    }

    fun frame(settings: DriveDeckSettings, weather: TimedWeather?, nowMs: Long): WallpaperFrame {
        val environment = WallpaperEnvironmentResolver.resolve(
            Instant.ofEpochMilli(nowMs), ZoneId.systemDefault(), null, observerLat, observerLon,
        )
        val w = weather?.weather
        val bodies = environment.bodies
        val state = DriveDeckRules.resolve(
            settings = settings,
            located = stabilizer.current,
            // From the Sun's altitude (offline, any day); Open-Meteo sun times only as a fallback.
            automaticPhase = bodies?.let(Astronomy::dayPhase)
                ?: DriveDeckRules.dayPhase(nowMs / 1000, w?.sunriseSeconds, w?.sunsetSeconds, environment.hour),
            automaticSeason = environment.season,
            observedSky = DriveDeckRules.sky(w?.condition),
            freshness = DriveDeckRules.freshness(weather?.receivedAtMs, nowMs),
        )
        return WallpaperFrame(state, environment)
    }

    private fun recentLocation(): Location? {
        val granted = app.checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
            app.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        if (!granted) return null
        val manager = app.getSystemService(LocationManager::class.java) ?: return null
        val latest = manager.getProviders(true)
            .mapNotNull { provider -> runCatching { manager.getLastKnownLocation(provider) }.getOrNull() }
            .maxByOrNull { it.elapsedRealtimeNanos }
        return latest?.takeIf { System.currentTimeMillis() - it.time in 0..(15 * 60 * 1000L) }
    }
}
