package org.opencarproject.launcher.presentation.background

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationManager
import org.opencarproject.launcher.core.pure.Astronomy
import org.opencarproject.launcher.core.pure.DriveDeckRules
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.core.pure.HolidayRules
import org.opencarproject.launcher.core.pure.LastPlace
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
 * the phone wallpaper and the Android Auto screen so both always agree. Without a current fix
 * the last known place is shown: its scene ID and the observer rounded to 0.1° (about 10 km)
 * are kept in the app's private preferences on the phone only. Never logged or sent anywhere.
 */
class WallpaperEngine(context: Context) {
    private val app = context.applicationContext
    private val stabilizer = SceneStabilizer()

    private val store = app.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    /** Scene from a current location fix (this session); `null` until there is one. */
    val located: RegionalScene? get() = stabilizer.current

    /** Last place stored on the phone (by this or the other screen); used while there is no fix. */
    @Volatile var remembered: LastPlace? = LastPlace.decode(store.getString(KEY, null))
        private set

    // Observer for the Sun/Moon, rounded to ~10 km.
    private var observerLat = remembered?.latitude ?: Astronomy.DEFAULT_LATITUDE
    private var observerLon = remembered?.longitude ?: Astronomy.DEFAULT_LONGITUDE

    /** Blocking; call off the main thread. */
    fun updateLocation() {
        val location = recentLocation()
        if (location == null) {
            // No fix now: keep showing the last place (the car screen may have saved a newer one).
            if (stabilizer.current == null) {
                remembered = LastPlace.decode(store.getString(KEY, null))
                remembered?.let { observerLat = it.latitude; observerLon = it.longitude }
            }
            return
        }
        val scene = stabilizer.offer(RegionResolver.resolve(location.latitude, location.longitude))
        val place = LastPlace.of(scene, location.latitude, location.longitude, System.currentTimeMillis())
        observerLat = place.latitude
        observerLon = place.longitude
        val previous = remembered
        if (previous == null || previous.sceneId != place.sceneId || previous.latitude != place.latitude || previous.longitude != place.longitude) {
            store.edit().putString(KEY, place.encode()).apply()
        }
        remembered = place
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
            remembered = remembered?.scene,
            // From the Sun's altitude (offline, any day); Open-Meteo sun times only as a fallback.
            automaticPhase = bodies?.let(Astronomy::dayPhase)
                ?: DriveDeckRules.dayPhase(nowMs / 1000, w?.sunriseSeconds, w?.sunsetSeconds, environment.hour),
            automaticSeason = environment.season,
            observedSky = DriveDeckRules.sky(w?.condition),
            freshness = DriveDeckRules.freshness(weather?.receivedAtMs, nowMs),
            festivePeriod = HolidayRules.isChristmas(Instant.ofEpochMilli(nowMs).atZone(ZoneId.systemDefault()).toLocalDate()),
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

    private companion object {
        const val PREFS = "drivedeck_last_place"
        const val KEY = "place"
    }
}
