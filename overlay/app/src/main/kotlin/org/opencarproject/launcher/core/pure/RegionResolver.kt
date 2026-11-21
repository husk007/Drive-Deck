package org.opencarproject.launcher.core.pure

import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

enum class LandscapeKind { FIELDS, SEA, LAKES, MOUNTAINS, CITY }

data class RegionalScene(val id: String, val kind: LandscapeKind)

/** Offline, approximate thematic regions; no location is transmitted to a server. */
object RegionResolver {
    val DEFAULT = RegionalScene("POLAND", LandscapeKind.FIELDS)

    private data class City(val id: String, val latitude: Double, val longitude: Double, val radiusKm: Double)
    private val cities = listOf(
        City("WARSAW", 52.2297, 21.0122, 28.0),
        City("KRAKOW", 50.0647, 19.9450, 24.0),
        City("GDANSK", 54.3520, 18.6466, 22.0),
        City("GDYNIA", 54.5189, 18.5305, 16.0),
        City("WROCLAW", 51.1079, 17.0385, 23.0),
        City("POZNAN", 52.4064, 16.9252, 20.0),
        City("LODZ", 51.7592, 19.4550, 22.0),
        City("SZCZECIN", 53.4285, 14.5528, 19.0),
        City("KATOWICE", 50.2649, 19.0238, 19.0),
        City("LUBLIN", 51.2465, 22.5684, 18.0),
        City("TORUN", 53.0138, 18.5984, 15.0),
        City("OLSZTYN", 53.7784, 20.4801, 15.0)
    )

    fun resolve(latitude: Double?, longitude: Double?): RegionalScene {
        if (latitude == null || longitude == null ||
            !latitude.isFinite() || !longitude.isFinite() ||
            latitude !in 48.9..55.1 || longitude !in 14.0..24.3) return DEFAULT

        cities.firstOrNull {
            distanceKm(latitude, longitude, it.latitude, it.longitude) <= it.radiusKm
        }?.let { return RegionalScene(it.id, LandscapeKind.CITY) }

        return when {
            latitude in 49.0..49.65 && longitude in 19.1..23.1 ->
                RegionalScene("SOUTHERN_MOUNTAINS", LandscapeKind.MOUNTAINS)
            latitude in 50.0..50.95 && longitude in 15.0..16.8 ->
                RegionalScene("SUDETES", LandscapeKind.MOUNTAINS)
            latitude >= 54.22 && longitude in 14.0..19.8 ->
                RegionalScene("BALTIC", LandscapeKind.SEA)
            latitude in 53.5..54.35 && longitude in 20.1..22.35 ->
                RegionalScene("MASURIA", LandscapeKind.LAKES)
            latitude in 51.5..53.25 && longitude in 19.5..22.1 ->
                RegionalScene("MAZOVIA", LandscapeKind.FIELDS)
            else -> DEFAULT
        }
    }

    private fun distanceKm(latA: Double, lonA: Double, latB: Double, lonB: Double): Double {
        val dLat = Math.toRadians(latB - latA)
        val dLon = Math.toRadians(lonB - lonA)
        val a = sin(dLat / 2).pow(2) +
            cos(Math.toRadians(latA)) * cos(Math.toRadians(latB)) * sin(dLon / 2).pow(2)
        return 2 * 6371.0 * atan2(sqrt(a), sqrt(1.0 - a))
    }
}
