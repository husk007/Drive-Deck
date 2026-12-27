package org.opencarproject.launcher.core.pure

import org.opencarproject.launcher.core.model.WeatherCondition

enum class DayPhase { DAWN, DAY, DUSK, NIGHT }

/** How trustworthy the weather shown on the wallpaper is. DEMO is a manual test override. */
enum class WeatherFreshness { LIVE, STALE, UNAVAILABLE, DEMO }

/** Where the active scene came from. */
/** LAST_LOCATION: no current fix, the last known place (stored on the phone) is shown. */
enum class SceneSource { MANUAL, LOCATION, LAST_LOCATION, FALLBACK }

/**
 * DriveDeck wallpaper preferences, stored separately from the upstream launcher settings.
 * `null` overrides mean "automatic". Any non-null demo override marks the wallpaper as demo.
 */
data class DriveDeckSettings(
    val manualSceneId: String? = null,
    val demoDayPhase: DayPhase? = null,
    val demoSeason: Season? = null,
    val demoSky: SkyCondition? = null,
    val showDiagnostics: Boolean = false,
    /** Painted scenes from assets/drivedeck when available; off = vector scenes only. */
    val useArtwork: Boolean = true,
    /** Launchable components ("package/class") shown on the car screen, in this order. */
    val carApps: List<String> = emptyList(),
    /** Local news on the car screen (full articles, scrolling by length). */
    val showNews: Boolean = true,
    /** Festive wallpapers on their days ([HolidayRules]), whatever the place. */
    val showFestive: Boolean = true,
    /** Demo: show this occasion's wallpaper today. */
    val demoHoliday: Holiday? = null,
) {
    val isDemo: Boolean get() = demoDayPhase != null || demoSeason != null || demoSky != null || demoHoliday != null

    fun withoutDemo(): DriveDeckSettings = copy(demoDayPhase = null, demoSeason = null, demoSky = null, demoHoliday = null)
}

/** Final, explicit input of one wallpaper frame; same input = same static picture. */
data class WallpaperState(
    val scene: RegionalScene,
    val sceneSource: SceneSource,
    val dayPhase: DayPhase,
    val season: Season,
    val sky: SkyCondition,
    val weatherFreshness: WeatherFreshness,
    val isDemo: Boolean,
    /** Occasion whose scene replaces the place's landscape (place, weather, news unchanged). */
    val holiday: Holiday? = null,
) {
    val festive: Boolean get() = holiday != null
}

object DriveDeckRules {
    /** Weather younger than this is "live". */
    const val LIVE_MS = 45 * 60 * 1000L

    /** Weather older than this is not used for the sky at all. */
    const val MAX_AGE_MS = 6 * 60 * 60 * 1000L

    private const val DAY_SECONDS = 24 * 60 * 60L
    private const val DAWN_AFTER_SUNRISE = 60 * 60L
    private const val DAWN_BEFORE_SUNRISE = 45 * 60L
    private const val DUSK_BEFORE_SUNSET = 60 * 60L
    private const val DUSK_AFTER_SUNSET = 45 * 60L

    fun dayPhaseFromClock(hour: Int): DayPhase = when (hour) {
        in 5..8 -> DayPhase.DAWN
        in 9..16 -> DayPhase.DAY
        in 17..20 -> DayPhase.DUSK
        else -> DayPhase.NIGHT
    }

    /**
     * Phase from the local sunrise/sunset (Unix seconds of the day they were fetched). Works
     * on later days too: only the time of day relative to sunrise matters (a few minutes off).
     * Without sun times, falls back to the clock.
     */
    fun dayPhase(nowSeconds: Long, sunriseSeconds: Long?, sunsetSeconds: Long?, hour: Int): DayPhase {
        if (sunriseSeconds == null || sunsetSeconds == null) return dayPhaseFromClock(hour)
        val dayLength = sunsetSeconds - sunriseSeconds
        if (dayLength <= 2 * DUSK_BEFORE_SUNSET || dayLength >= DAY_SECONDS - DAWN_BEFORE_SUNRISE - DUSK_AFTER_SUNSET) {
            return dayPhaseFromClock(hour) // polar day/night or garbage: the clock is safer
        }
        val sinceSunrise = Math.floorMod(nowSeconds - sunriseSeconds, DAY_SECONDS)
        return when {
            sinceSunrise < DAWN_AFTER_SUNRISE -> DayPhase.DAWN
            sinceSunrise < dayLength - DUSK_BEFORE_SUNSET -> DayPhase.DAY
            sinceSunrise < dayLength + DUSK_AFTER_SUNSET -> DayPhase.DUSK
            sinceSunrise >= DAY_SECONDS - DAWN_BEFORE_SUNRISE -> DayPhase.DAWN
            else -> DayPhase.NIGHT
        }
    }

    fun freshness(receivedAtMs: Long?, nowMs: Long): WeatherFreshness {
        if (receivedAtMs == null) return WeatherFreshness.UNAVAILABLE
        val age = nowMs - receivedAtMs
        return when {
            age < 0 -> WeatherFreshness.STALE // clock moved back: usable, but not proven fresh
            age <= LIVE_MS -> WeatherFreshness.LIVE
            age <= MAX_AGE_MS -> WeatherFreshness.STALE
            else -> WeatherFreshness.UNAVAILABLE
        }
    }

    fun sky(condition: WeatherCondition?): SkyCondition = when (condition) {
        WeatherCondition.CLEAR -> SkyCondition.CLEAR
        WeatherCondition.PARTLY_CLOUDY -> SkyCondition.PARTLY_CLOUDY
        WeatherCondition.CLOUDY -> SkyCondition.CLOUDY
        WeatherCondition.FOG -> SkyCondition.FOG
        WeatherCondition.DRIZZLE -> SkyCondition.DRIZZLE
        WeatherCondition.RAIN -> SkyCondition.RAIN
        WeatherCondition.SNOW -> SkyCondition.SNOW
        WeatherCondition.THUNDERSTORM -> SkyCondition.STORM
        WeatherCondition.UNKNOWN, null -> SkyCondition.UNKNOWN
    }

    /**
     * Manual scene first (if it exists), then the current location, then the last known place,
     * then the neutral fallback.
     */
    fun scene(manualId: String?, located: RegionalScene?, remembered: RegionalScene? = null): Pair<RegionalScene, SceneSource> {
        RegionResolver.byId(manualId)?.let { return it to SceneSource.MANUAL }
        if (located != null && located != RegionResolver.DEFAULT) return located to SceneSource.LOCATION
        if (remembered != null && remembered != RegionResolver.DEFAULT) return remembered to SceneSource.LAST_LOCATION
        return RegionResolver.DEFAULT to SceneSource.FALLBACK
    }

    /** Combines automatic inputs with the demo overrides into one explicit state. */
    fun resolve(
        settings: DriveDeckSettings,
        located: RegionalScene?,
        automaticPhase: DayPhase,
        automaticSeason: Season,
        observedSky: SkyCondition,
        freshness: WeatherFreshness,
        remembered: RegionalScene? = null,
        today: Holiday? = null,
    ): WallpaperState {
        val (scene, source) = scene(settings.manualSceneId, located, remembered)
        val usableSky = if (freshness == WeatherFreshness.UNAVAILABLE) SkyCondition.UNKNOWN else observedSky
        return WallpaperState(
            scene = scene,
            sceneSource = source,
            dayPhase = settings.demoDayPhase ?: automaticPhase,
            season = settings.demoSeason ?: automaticSeason,
            sky = settings.demoSky ?: usableSky,
            weatherFreshness = if (settings.demoSky != null) WeatherFreshness.DEMO else freshness,
            isDemo = settings.isDemo,
            holiday = settings.demoHoliday ?: today?.takeIf { settings.showFestive },
        )
    }

    /** Tolerant enum parsing for stored preferences: unknown/empty text = automatic (`null`). */
    inline fun <reified T : Enum<T>> parse(name: String?): T? =
        name?.takeIf { it.isNotBlank() }?.let { n -> enumValues<T>().firstOrNull { it.name == n } }
}
