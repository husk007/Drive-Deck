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

    /** Landscape regions used outside city geofences (same IDs as [resolve] returns). */
    val REGIONS: List<RegionalScene> = listOf(
        RegionalScene("TATRY", LandscapeKind.MOUNTAINS),
        RegionalScene("BIESZCZADY", LandscapeKind.MOUNTAINS),
        RegionalScene("JURA", LandscapeKind.FIELDS),
        RegionalScene("KASZUBY", LandscapeKind.LAKES),
        RegionalScene("ROZTOCZE", LandscapeKind.LAKES),
        RegionalScene("SOUTHERN_MOUNTAINS", LandscapeKind.MOUNTAINS),
        RegionalScene("SUDETES", LandscapeKind.MOUNTAINS),
        RegionalScene("BALTIC", LandscapeKind.SEA),
        RegionalScene("MASURIA", LandscapeKind.LAKES),
        RegionalScene("MAZOVIA", LandscapeKind.FIELDS),
    )
    private val cities = listOf(
        // Żyrardów and its neighbours: radii close to the real town size, so the scene visibly
        // changes Żyrardów -> Mazowsze -> next town when driving between them.
        City("ZYRARDOW", 52.0488, 20.4459, 4.5),
        City("WISKITKI", 52.0880, 20.3897, 2.0),
        City("MSZCZONOW", 51.9737, 20.5221, 3.0),
        City("GRODZISK_MAZOWIECKI", 52.1099, 20.6292, 4.5),
        City("SKIERNIEWICE", 51.9547, 20.1585, 5.5),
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
        City("OLSZTYN", 53.7784, 20.4801, 15.0),
        City("BYDGOSZCZ", 53.1235, 18.0084, 18.0),
        City("BIALYSTOK", 53.1325, 23.1688, 17.0),
        City("RZESZOW", 50.0412, 21.9991, 17.0),
        City("KIELCE", 50.8661, 20.6286, 15.0),
        City("OPOLE", 50.6751, 17.9213, 14.0),
        City("RADOM", 51.4027, 21.1471, 16.0),
        City("CZESTOCHOWA", 50.8118, 19.1203, 15.0),
        City("BIELSKO_BIALA", 49.8224, 19.0440, 15.0),
        City("GLIWICE", 50.2945, 18.6714, 12.0),
        City("ZABRZE", 50.3249, 18.7857, 10.0),
        City("SOPOT", 54.4416, 18.5601, 8.0),
        City("ELBLAG", 54.1522, 19.4088, 12.0),
        City("KALISZ", 51.7611, 18.0910, 12.0),
        City("GORZOW", 52.7368, 15.2288, 12.0),
        City("ZIELONA_GORA", 51.9356, 15.5062, 12.0)
    )

    /** Scenes offered only for manual choice (a second frame of a city already in [cities]). */
    val MANUAL_ONLY: List<RegionalScene> = listOf(RegionalScene("ZYRARDOW_KOSCIOL", LandscapeKind.CITY))

    /** Every scene that can be shown, for manual selection: cities, extra frames, regions, fallback. */
    val ALL_SCENES: List<RegionalScene> by lazy {
        cities.map { RegionalScene(it.id, LandscapeKind.CITY) } + MANUAL_ONLY + REGIONS + DEFAULT
    }

    /** Scene for a manually chosen ID; `null` for an empty or unknown ID (then automatic wins). */
    fun byId(id: String?): RegionalScene? =
        id?.takeIf { it.isNotBlank() }?.let { wanted -> ALL_SCENES.firstOrNull { it.id == wanted } }

    fun resolve(latitude: Double?, longitude: Double?): RegionalScene {
        if (latitude == null || longitude == null ||
            !latitude.isFinite() || !longitude.isFinite() ||
            latitude !in 48.9..55.1 || longitude !in 14.0..24.3) return DEFAULT

        // Nearest city whose zone contains the point (zones of neighbouring towns may overlap).
        cities.map { it to distanceKm(latitude, longitude, it.latitude, it.longitude) }
            .filter { (city, distance) -> distance <= city.radiusKm }
            .minByOrNull { (_, distance) -> distance }
            ?.let { (city, _) -> return RegionalScene(city.id, LandscapeKind.CITY) }

        return when {
            // Specific landscapes first (they have their own artwork), then the broad ones.
            latitude in 49.15..49.40 && longitude in 19.55..20.35 -> region("TATRY")
            latitude in 49.0..49.50 && longitude in 22.0..22.95 -> region("BIESZCZADY")
            latitude in 50.30..50.90 && longitude in 19.20..19.85 -> region("JURA")
            latitude in 54.05..54.45 && longitude in 17.55..18.35 -> region("KASZUBY")
            latitude in 50.25..50.75 && longitude in 22.75..23.60 -> region("ROZTOCZE")
            latitude in 49.0..49.65 && longitude in 19.1..23.1 -> region("SOUTHERN_MOUNTAINS")
            latitude in 50.0..50.95 && longitude in 15.0..16.8 -> region("SUDETES")
            latitude >= 54.22 && longitude in 14.0..19.8 -> region("BALTIC")
            latitude in 53.5..54.35 && longitude in 20.1..22.35 -> region("MASURIA")
            latitude in 51.5..53.25 && longitude in 19.5..22.1 -> region("MAZOVIA")
            else -> DEFAULT
        }
    }

    private fun region(id: String): RegionalScene = REGIONS.first { it.id == id }

    private val regionCentres = mapOf(
        "TATRY" to (49.23 to 20.0), "BIESZCZADY" to (49.2 to 22.5), "JURA" to (50.55 to 19.5),
        "KASZUBY" to (54.25 to 17.95), "ROZTOCZE" to (50.5 to 23.1), "SOUTHERN_MOUNTAINS" to (49.45 to 20.4),
        "SUDETES" to (50.7 to 15.9), "BALTIC" to (54.6 to 17.4), "MASURIA" to (53.85 to 21.5),
        "MAZOVIA" to (52.3 to 20.8), "POLAND" to (52.0 to 19.4), "ZYRARDOW_KOSCIOL" to (52.0488 to 20.4459),
    )

    /** Approximate centre of a scene (city centre or region), e.g. for weather without a location fix. */
    fun centreOf(id: String?): Pair<Double, Double>? {
        if (id == null) return null
        cities.firstOrNull { it.id == id }?.let { return it.latitude to it.longitude }
        return regionCentres[id]
    }

    private fun distanceKm(latA: Double, lonA: Double, latB: Double, lonB: Double): Double {
        val dLat = Math.toRadians(latB - latA)
        val dLon = Math.toRadians(lonB - lonA)
        val a = sin(dLat / 2).pow(2) +
            cos(Math.toRadians(latA)) * cos(Math.toRadians(latB)) * sin(dLon / 2).pow(2)
        return 2 * 6371.0 * atan2(sqrt(a), sqrt(1.0 - a))
    }
}
