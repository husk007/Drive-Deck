package org.opencarproject.launcher.presentation.background

import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import org.opencarproject.launcher.core.model.Weather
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
    private val _state = MutableStateFlow<TimedWeather?>(null)
    val state: StateFlow<TimedWeather?> = _state.asStateFlow()
    private val mutex = Mutex()
    private var lastAttemptMs = 0L

    fun onDockWeather(weather: Weather) {
        _state.value = TimedWeather(weather, System.currentTimeMillis())
    }

    suspend fun refreshIfOld(context: Context) = mutex.withLock {
        val now = System.currentTimeMillis()
        val received = _state.value?.receivedAtMs
        val old = received == null || now - received > OWN_FETCH_AFTER_MS
        if (!old || now - lastAttemptMs < OWN_FETCH_AFTER_MS) return@withLock
        lastAttemptMs = now
        val source = WeatherSource(context.applicationContext)
        if (!source.hasPermission()) return@withLock
        source.current()?.let { fresh ->
            val withCity = fresh.copy(city = fresh.city ?: _state.value?.weather?.city)
            _state.value = TimedWeather(withCity, System.currentTimeMillis())
            CurrentWeather.value = withCity
        }
    }
}
