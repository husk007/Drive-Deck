package org.opencarproject.launcher.presentation.background

import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import org.opencarproject.launcher.core.model.Weather
import org.opencarproject.launcher.core.pure.RegionResolver
import org.opencarproject.launcher.core.pure.SceneNames
import org.opencarproject.launcher.core.pure.WeatherCodes
import java.net.HttpURLConnection
import java.net.URL
import java.util.Locale
import org.opencarproject.launcher.data.source.WeatherSource
import org.opencarproject.launcher.presentation.common.CurrentWeather

/** Weather with the moment it reached DriveDeck (to tell live from stale). */
data class TimedWeather(val weather: Weather, val receivedAtMs: Long)

/**
 * Single weather state for the phone wallpaper and the car screen. The dock pill feeds it when
 * Home is open; otherwise (car only, or pill hidden) [refreshIfOld] fetches from Open-Meteo itself.
 */
object DriveDeckWeather {
    private const val OWN_FETCH_AFTER_MS = 20 * 60 * 1000L
    private const val RETRY_AFTER_MS = 2 * 60 * 1000L
    private var lastAttemptFailed = false
    private val _state = MutableStateFlow<TimedWeather?>(null)
    val state: StateFlow<TimedWeather?> = _state.asStateFlow()
    private val mutex = Mutex()
    private var lastAttemptMs = 0L

    fun onDockWeather(weather: Weather) {
        _state.value = TimedWeather(weather, System.currentTimeMillis())
    }

    /**
     * Fetches when the last weather is older than 20 min. Tries the phone's location first
     * (upstream [WeatherSource]); without a fix, the centre of [sceneId] (the place shown on the
     * wallpaper). A failed attempt is retried after 2 min, not 20.
     */
    suspend fun refreshIfOld(context: Context, sceneId: String? = null) = mutex.withLock {
        val now = System.currentTimeMillis()
        val received = _state.value?.receivedAtMs
        val old = received == null || now - received > OWN_FETCH_AFTER_MS
        val wait = if (lastAttemptFailed) RETRY_AFTER_MS else OWN_FETCH_AFTER_MS
        if (!old || now - lastAttemptMs < wait) return@withLock
        lastAttemptMs = now
        val source = WeatherSource(context.applicationContext)
        val fresh = (if (source.hasPermission()) source.current() else null)
            ?: RegionResolver.centreOf(sceneId)?.let { (lat, lon) -> fetchAt(lat, lon, SceneNames.of(sceneId!!)) }
        lastAttemptFailed = fresh == null
        fresh?.let {
            val withCity = it.copy(city = it.city ?: _state.value?.weather?.city)
            _state.value = TimedWeather(withCity, System.currentTimeMillis())
            CurrentWeather.value = withCity
        }
    }

    /** Open-Meteo current weather for fixed coordinates (same request as the dock's). */
    private suspend fun fetchAt(latitude: Double, longitude: Double, place: String): Weather? = withContext(Dispatchers.IO) {
        runCatching {
            val url = String.format(
                Locale.US,
                "https://api.open-meteo.com/v1/forecast?latitude=%.3f&longitude=%.3f" +
                    "&current=temperature_2m,weather_code,is_day&daily=sunrise,sunset&forecast_days=1" +
                    "&timezone=auto&timeformat=unixtime",
                latitude, longitude,
            )
            val connection = (URL(url).openConnection() as HttpURLConnection).apply {
                connectTimeout = 10_000
                readTimeout = 10_000
            }
            val body = try { connection.inputStream.bufferedReader().use { it.readText() } } finally { connection.disconnect() }
            val json = JSONObject(body)
            val current = json.getJSONObject("current")
            val daily = json.optJSONObject("daily")
            Weather(
                celsius = current.getDouble("temperature_2m"),
                condition = WeatherCodes.condition(current.getInt("weather_code")),
                isDay = current.optInt("is_day", 1) == 1,
                city = place,
                sunriseSeconds = daily?.optJSONArray("sunrise")?.optLong(0)?.takeIf { it > 0 },
                sunsetSeconds = daily?.optJSONArray("sunset")?.optLong(0)?.takeIf { it > 0 },
                latitude = latitude,
                longitude = longitude,
            )
        }.getOrNull()
    }
}
