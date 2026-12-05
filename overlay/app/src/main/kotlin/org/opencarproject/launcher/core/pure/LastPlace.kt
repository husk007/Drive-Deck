package org.opencarproject.launcher.core.pure

import kotlin.math.roundToLong

/**
 * The last place DriveDeck knew, kept on the phone only so the wallpaper still shows it when
 * there is no GPS fix (tunnel, garage, location off, cold start). Holds the scene ID and the
 * observer rounded to 0.1° (about 10 km) for the Sun and Moon; no exact coordinates.
 */
data class LastPlace(val sceneId: String, val latitude: Double, val longitude: Double, val savedAtMs: Long) {
    /** Known scene for the stored ID; `null` if a later version removed or renamed it. */
    val scene: RegionalScene? get() = RegionResolver.byId(sceneId)

    fun encode(): String = listOf(sceneId, latitude, longitude, savedAtMs).joinToString(";")

    companion object {
        fun round(value: Double): Double = (value * 10.0).roundToLong() / 10.0

        fun of(scene: RegionalScene, latitude: Double, longitude: Double, nowMs: Long) =
            LastPlace(scene.id, round(latitude), round(longitude), nowMs)

        /** Tolerant: anything malformed or out of range is treated as "nothing stored". */
        fun decode(text: String?): LastPlace? {
            val parts = text?.split(';') ?: return null
            if (parts.size != 4 || parts[0].isBlank()) return null
            val lat = parts[1].toDoubleOrNull() ?: return null
            val lon = parts[2].toDoubleOrNull() ?: return null
            val at = parts[3].toLongOrNull() ?: return null
            if (lat !in -90.0..90.0 || lon !in -180.0..180.0 || at < 0) return null
            return LastPlace(parts[0], round(lat), round(lon), at).takeIf { it.scene != null }
        }
    }
}
