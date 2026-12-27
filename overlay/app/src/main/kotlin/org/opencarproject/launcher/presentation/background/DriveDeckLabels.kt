package org.opencarproject.launcher.presentation.background

import androidx.annotation.StringRes
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.Holiday
import org.opencarproject.launcher.core.pure.SceneSource
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.SkyCondition
import org.opencarproject.launcher.core.pure.WeatherFreshness

/** String resources for the DriveDeck enums (UI text never comes from enum names). */
object DriveDeckLabels {
    @StringRes fun of(phase: DayPhase): Int = when (phase) {
        DayPhase.DAWN -> R.string.drivedeck_phase_dawn
        DayPhase.DAY -> R.string.drivedeck_phase_day
        DayPhase.DUSK -> R.string.drivedeck_phase_dusk
        DayPhase.NIGHT -> R.string.drivedeck_phase_night
    }

    @StringRes fun of(season: Season): Int = when (season) {
        Season.SPRING -> R.string.drivedeck_season_spring
        Season.SUMMER -> R.string.drivedeck_season_summer
        Season.AUTUMN -> R.string.drivedeck_season_autumn
        Season.WINTER -> R.string.drivedeck_season_winter
    }

    @StringRes fun of(sky: SkyCondition): Int = when (sky) {
        SkyCondition.CLEAR -> R.string.drivedeck_sky_clear
        SkyCondition.PARTLY_CLOUDY -> R.string.drivedeck_sky_partly_cloudy
        SkyCondition.CLOUDY -> R.string.drivedeck_sky_cloudy
        SkyCondition.FOG -> R.string.drivedeck_sky_fog
        SkyCondition.DRIZZLE -> R.string.drivedeck_sky_drizzle
        SkyCondition.RAIN -> R.string.drivedeck_sky_rain
        SkyCondition.SNOW -> R.string.drivedeck_sky_snow
        SkyCondition.STORM -> R.string.drivedeck_sky_storm
        SkyCondition.UNKNOWN -> R.string.drivedeck_sky_unknown
    }

    @StringRes fun of(source: SceneSource): Int = when (source) {
        SceneSource.MANUAL -> R.string.drivedeck_source_manual
        SceneSource.LOCATION -> R.string.drivedeck_source_location
        SceneSource.LAST_LOCATION -> R.string.drivedeck_source_last_location
        SceneSource.FALLBACK -> R.string.drivedeck_source_fallback
    }

    @StringRes fun of(freshness: WeatherFreshness): Int = when (freshness) {
        WeatherFreshness.LIVE -> R.string.drivedeck_fresh_live
        WeatherFreshness.STALE -> R.string.drivedeck_fresh_stale
        WeatherFreshness.UNAVAILABLE -> R.string.drivedeck_fresh_unavailable
        WeatherFreshness.DEMO -> R.string.drivedeck_fresh_demo
    }

    @StringRes fun of(holiday: Holiday): Int = when (holiday) {
        Holiday.CHRISTMAS -> R.string.drivedeck_holiday_christmas
        Holiday.NEW_YEAR -> R.string.drivedeck_holiday_new_year
        Holiday.VALENTINES -> R.string.drivedeck_holiday_valentines
        Holiday.FAT_THURSDAY -> R.string.drivedeck_holiday_fat_thursday
        Holiday.WOMENS_DAY -> R.string.drivedeck_holiday_womens_day
        Holiday.EASTER -> R.string.drivedeck_holiday_easter
        Holiday.FLAGS -> R.string.drivedeck_holiday_flags
        Holiday.MOTHERS_DAY -> R.string.drivedeck_holiday_mothers_day
        Holiday.CHILDRENS_DAY -> R.string.drivedeck_holiday_childrens_day
        Holiday.HALLOWEEN -> R.string.drivedeck_holiday_halloween
    }
}
