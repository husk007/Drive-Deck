package org.opencarproject.launcher.core.pure

import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.ZonedDateTime
import java.time.temporal.ChronoUnit
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.floor

enum class Season { SPRING, SUMMER, AUTUMN, WINTER }
/**
 * Sky state used by the wallpaper. [UNKNOWN] means "no usable observation" (no permission,
 * no network, stale data, unsupported code) and must never be drawn as a sunny sky.
 */
enum class SkyCondition { CLEAR, PARTLY_CLOUDY, CLOUDY, FOG, DRIZZLE, RAIN, SNOW, STORM, UNKNOWN }
enum class LunarPhase { NEW, WAXING_CRESCENT, FIRST_QUARTER, WAXING_GIBBOUS, FULL, WANING_GIBBOUS, LAST_QUARTER, WANING_CRESCENT }

data class WallpaperEnvironment(
    val season: Season,
    val sky: SkyCondition,
    val phase: LunarPhase,
    val illuminatedFraction: Double,
    val hour: Int,
    /** Sun and Moon positions for the observer (ephemeris, see [Astronomy]). */
    val bodies: SkyBodies? = null,
)

object WallpaperEnvironmentResolver {
    private const val SYNODIC_DAYS = 29.530588853
    private val epoch = Instant.parse("2000-01-06T18:14:00Z")

    fun season(date: LocalDate): Season = when (date.monthValue) {
        3, 4, 5 -> Season.SPRING
        6, 7, 8 -> Season.SUMMER
        9, 10, 11 -> Season.AUTUMN
        else -> Season.WINTER
    }

    // Approximation sufficient for an illustrative background; not an astronomical ephemeris.
    fun lunarAge(instant: Instant): Double {
        val days = (instant.epochSecond - epoch.epochSecond) / 86400.0
        return ((days % SYNODIC_DAYS) + SYNODIC_DAYS) % SYNODIC_DAYS
    }

    fun lunarPhase(instant: Instant): LunarPhase {
        val fraction = lunarAge(instant) / SYNODIC_DAYS
        return when {
            fraction < 0.0625 || fraction >= 0.9375 -> LunarPhase.NEW
            fraction < 0.1875 -> LunarPhase.WAXING_CRESCENT
            fraction < 0.3125 -> LunarPhase.FIRST_QUARTER
            fraction < 0.4375 -> LunarPhase.WAXING_GIBBOUS
            fraction < 0.5625 -> LunarPhase.FULL
            fraction < 0.6875 -> LunarPhase.WANING_GIBBOUS
            fraction < 0.8125 -> LunarPhase.LAST_QUARTER
            else -> LunarPhase.WANING_CRESCENT
        }
    }

    fun illumination(instant: Instant): Double =
        (1.0 - cos(2.0 * PI * lunarAge(instant) / SYNODIC_DAYS)) / 2.0

    fun fromWmoCode(code: Int?): SkyCondition = when (code) {
        0, 1 -> SkyCondition.CLEAR
        2 -> SkyCondition.PARTLY_CLOUDY
        3 -> SkyCondition.CLOUDY
        45, 48 -> SkyCondition.FOG
        51, 53, 55, 56, 57 -> SkyCondition.DRIZZLE
        61, 63, 65, 66, 67, 80, 81, 82 -> SkyCondition.RAIN
        71, 73, 75, 77, 85, 86 -> SkyCondition.SNOW
        95, 96, 99 -> SkyCondition.STORM
        else -> SkyCondition.UNKNOWN // missing or unsupported code is not a claim of clear sky
    }

    fun resolve(
        now: Instant,
        zone: ZoneId,
        wmoCode: Int?,
        latitude: Double = Astronomy.DEFAULT_LATITUDE,
        longitude: Double = Astronomy.DEFAULT_LONGITUDE,
    ): WallpaperEnvironment {
        val local = ZonedDateTime.ofInstant(now, zone)
        val bodies = Astronomy.compute(now, latitude, longitude)
        return WallpaperEnvironment(
            season(local.toLocalDate()), fromWmoCode(wmoCode),
            Astronomy.phase(bodies), bodies.moonIllumination, local.hour, bodies,
        )
    }
}
