package org.opencarproject.launcher.data.source

import android.content.Context
import androidx.datastore.core.handlers.ReplaceFileCorruptionHandler
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.DriveDeckRules
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.core.pure.Holiday
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.SkyCondition

/** DriveDeck's own file: upstream settings stay untouched and can be upgraded independently. */
private val Context.driveDeckDataStore by preferencesDataStore(
    name = "drivedeck_settings",
    corruptionHandler = ReplaceFileCorruptionHandler { emptyPreferences() },
)

/** Wallpaper scene choice and demo overrides, persisted across restarts. */
class DriveDeckPreferences(context: Context) {
    private val store = context.applicationContext.driveDeckDataStore

    val flow: Flow<DriveDeckSettings> = store.data.map { it.toSettings() }

    suspend fun update(transform: (DriveDeckSettings) -> DriveDeckSettings) {
        store.edit { prefs ->
            val next = transform(prefs.toSettings())
            prefs[sceneKey] = next.manualSceneId.orEmpty()
            prefs[phaseKey] = next.demoDayPhase?.name.orEmpty()
            prefs[seasonKey] = next.demoSeason?.name.orEmpty()
            prefs[skyKey] = next.demoSky?.name.orEmpty()
            prefs[diagnosticsKey] = next.showDiagnostics
            prefs[artworkKey] = next.useArtwork
            prefs[newsKey] = next.showNews
            prefs[festiveKey] = next.showFestive
            prefs[holidayKey] = next.demoHoliday?.name.orEmpty()
            // Newline-separated keeps the user's order (a string set would not).
            prefs[carAppsKey] = next.carApps.joinToString("\n")
        }
    }

    private fun Preferences.toSettings() = DriveDeckSettings(
        manualSceneId = this[sceneKey]?.takeIf { it.isNotBlank() },
        demoDayPhase = DriveDeckRules.parse<DayPhase>(this[phaseKey]),
        demoSeason = DriveDeckRules.parse<Season>(this[seasonKey]),
        demoSky = DriveDeckRules.parse<SkyCondition>(this[skyKey]),
        showDiagnostics = this[diagnosticsKey] ?: false,
        useArtwork = this[artworkKey] ?: true,
        showNews = this[newsKey] ?: true,
        showFestive = this[festiveKey] ?: true,
        demoHoliday = DriveDeckRules.parse<Holiday>(this[holidayKey]),
        carApps = this[carAppsKey].orEmpty().split('\n').map { it.trim() }.filter { it.contains('/') }.distinct(),
    )

    private companion object {
        val sceneKey = stringPreferencesKey("manual_scene")
        val phaseKey = stringPreferencesKey("demo_day_phase")
        val seasonKey = stringPreferencesKey("demo_season")
        val skyKey = stringPreferencesKey("demo_sky")
        val diagnosticsKey = booleanPreferencesKey("show_diagnostics")
        val artworkKey = booleanPreferencesKey("use_artwork")
        val newsKey = booleanPreferencesKey("show_news")
        val festiveKey = booleanPreferencesKey("show_festive")
        val holidayKey = stringPreferencesKey("demo_holiday")
        val carAppsKey = stringPreferencesKey("car_apps")
    }
}
