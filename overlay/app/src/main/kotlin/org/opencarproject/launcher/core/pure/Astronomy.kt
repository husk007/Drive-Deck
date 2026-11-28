package org.opencarproject.launcher.core.pure

import java.time.Instant
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.acos
import kotlin.math.asin
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * Positions of the Sun and the Moon for the wallpaper, computed offline.
 *
 * Low-precision ephemerides (P. Schlyter, "How to compute planetary positions", with the main
 * lunar perturbations): the Sun to about 0.01°, the Moon to a few arcminutes, plenty for placing
 * a disc on a wallpaper. Unit tests check them against eclipses, full/new moons and the solstice
 * noon altitude. Angles in degrees; azimuth from north towards east.
 */
data class SkyBodies(
    val sunAltitude: Double,
    val sunAzimuth: Double,
    val moonAltitude: Double,
    val moonAzimuth: Double,
    /** Illuminated fraction of the lunar disc, 0..1. */
    val moonIllumination: Double,
    /** Sun-Moon elongation in ecliptic longitude, 0..360 (0 new, 90 first quarter, 180 full). */
    val moonAge: Double,
    /** Screen direction of the bright limb for a south-facing view: degrees, 0 = right, 90 = down. */
    val moonBrightLimbScreenAngle: Double,
) {
    val waxing: Boolean get() = moonAge < 180.0
}

/** Where a sky body lands on the wallpaper (fractions of width/height), if it is in view. */
data class SkyPoint(val x: Float, val y: Float)

object Astronomy {
    /** Approximate centre of Poland: used when no location is known (sky differs by minutes). */
    const val DEFAULT_LATITUDE = 52.0
    const val DEFAULT_LONGITUDE = 19.4

    private const val RAD = PI / 180.0

    private fun rev(x: Double): Double = ((x % 360.0) + 360.0) % 360.0

    /** Days since 2000 Jan 0.0 UT (Schlyter's day number). */
    private fun dayNumber(instant: Instant): Double = instant.toEpochMilli() / 86_400_000.0 + 2440587.5 - 2451543.5

    private data class Ecliptic(val lon: Double, val lat: Double, val distance: Double)
    private data class Equatorial(val ra: Double, val dec: Double)

    private fun sunEcliptic(d: Double): Ecliptic {
        val w = 282.9404 + 4.70935e-5 * d
        val e = 0.016709 - 1.151e-9 * d
        val m = rev(356.0470 + 0.9856002585 * d)
        val ea = m + e / RAD * sin(m * RAD) * (1.0 + e * cos(m * RAD))
        val xv = cos(ea * RAD) - e
        val yv = sqrt(1.0 - e * e) * sin(ea * RAD)
        val v = atan2(yv, xv) / RAD
        return Ecliptic(rev(v + w), 0.0, sqrt(xv * xv + yv * yv))
    }

    private fun moonEcliptic(d: Double): Ecliptic {
        val n = rev(125.1228 - 0.0529538083 * d)
        val i = 5.1454
        val w = rev(318.0634 + 0.1643573223 * d)
        val a = 60.2666
        val e = 0.054900
        val m = rev(115.3654 + 13.0649929509 * d)
        var ea = m + e / RAD * sin(m * RAD) * (1.0 + e * cos(m * RAD))
        repeat(5) { ea -= (ea - e / RAD * sin(ea * RAD) - m) / (1.0 - e * cos(ea * RAD)) }
        val xv = a * (cos(ea * RAD) - e)
        val yv = a * sqrt(1.0 - e * e) * sin(ea * RAD)
        val v = atan2(yv, xv) / RAD
        val r = sqrt(xv * xv + yv * yv)
        val xh = r * (cos(n * RAD) * cos((v + w) * RAD) - sin(n * RAD) * sin((v + w) * RAD) * cos(i * RAD))
        val yh = r * (sin(n * RAD) * cos((v + w) * RAD) + cos(n * RAD) * sin((v + w) * RAD) * cos(i * RAD))
        val zh = r * sin((v + w) * RAD) * sin(i * RAD)
        var lon = atan2(yh, xh) / RAD
        var lat = atan2(zh, sqrt(xh * xh + yh * yh)) / RAD

        // Main perturbations (degrees).
        val ms = rev(356.0470 + 0.9856002585 * d)
        val ls = rev(ms + 282.9404 + 4.70935e-5 * d)
        val lm = rev(m + w + n)
        val dd = rev(lm - ls)
        val f = rev(lm - n)
        fun s(x: Double) = sin(x * RAD)
        lon += -1.274 * s(m - 2 * dd) + 0.658 * s(2 * dd) - 0.186 * s(ms) - 0.059 * s(2 * m - 2 * dd) -
            0.057 * s(m - 2 * dd + ms) + 0.053 * s(m + 2 * dd) + 0.046 * s(2 * dd - ms) + 0.041 * s(m - ms) -
            0.035 * s(dd) - 0.031 * s(m + ms) - 0.015 * s(2 * f - 2 * dd) + 0.011 * s(m - 4 * dd)
        lat += -0.173 * s(f - 2 * dd) - 0.055 * s(m - f - 2 * dd) - 0.046 * s(m + f - 2 * dd) +
            0.033 * s(f + 2 * dd) + 0.017 * s(2 * m + f)
        return Ecliptic(rev(lon), lat, r)
    }

    private fun toEquatorial(ecl: Ecliptic, d: Double): Equatorial {
        val obliquity = (23.4393 - 3.563e-7 * d) * RAD
        val x = cos(ecl.lon * RAD) * cos(ecl.lat * RAD)
        val y = sin(ecl.lon * RAD) * cos(ecl.lat * RAD)
        val z = sin(ecl.lat * RAD)
        val ye = y * cos(obliquity) - z * sin(obliquity)
        val ze = y * sin(obliquity) + z * cos(obliquity)
        return Equatorial(rev(atan2(ye, x) / RAD), atan2(ze, sqrt(x * x + ye * ye)) / RAD)
    }

    /** Altitude/azimuth (degrees) of an equatorial position for an observer. */
    private fun horizontal(eq: Equatorial, instant: Instant, latitude: Double, longitude: Double): Pair<Double, Double> {
        val jd = instant.toEpochMilli() / 86_400_000.0 + 2440587.5
        val gmst = rev(280.46061837 + 360.98564736629 * (jd - 2451545.0))
        val hourAngle = rev(gmst + longitude - eq.ra) * RAD
        val lat = latitude * RAD
        val dec = eq.dec * RAD
        val alt = asin(sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(hourAngle))
        val az = atan2(sin(hourAngle), cos(hourAngle) * sin(lat) - kotlin.math.tan(dec) * cos(lat)) / RAD + 180.0
        return alt / RAD to rev(az)
    }

    fun compute(instant: Instant, latitude: Double = DEFAULT_LATITUDE, longitude: Double = DEFAULT_LONGITUDE): SkyBodies {
        val d = dayNumber(instant)
        val sunEcl = sunEcliptic(d)
        val moonEcl = moonEcliptic(d)
        val (sunAlt, sunAz) = horizontal(toEquatorial(sunEcl, d), instant, latitude, longitude)
        val (moonAltGeo, moonAz) = horizontal(toEquatorial(moonEcl, d), instant, latitude, longitude)
        // Topocentric parallax lowers the Moon by up to ~1°.
        val moonAlt = moonAltGeo - asin(1.0 / moonEcl.distance) / RAD * cos(moonAltGeo * RAD)

        val elongation = acos((cos(moonEcl.lat * RAD) * cos((moonEcl.lon - sunEcl.lon) * RAD)).coerceIn(-1.0, 1.0)) / RAD
        val illumination = (1.0 - cos(elongation * RAD)) / 2.0
        val age = rev(moonEcl.lon - sunEcl.lon)
        val limb = brightLimbAngle(moonAlt, moonAz, sunAlt, sunAz)
        return SkyBodies(sunAlt, sunAz, moonAlt, moonAz, illumination, age, limb)
    }

    /** Lunar phase name from the elongation (same 8 bins as the previous age-based estimate). */
    fun phase(bodies: SkyBodies): LunarPhase {
        val fraction = bodies.moonAge / 360.0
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

    /** Automatic time of day from the Sun: civil twilight band = dawn/dusk. */
    fun dayPhase(bodies: SkyBodies): DayPhase = when {
        bodies.sunAltitude >= 6.0 -> DayPhase.DAY
        bodies.sunAltitude <= -6.0 -> DayPhase.NIGHT
        bodies.sunAzimuth < 180.0 -> DayPhase.DAWN
        else -> DayPhase.DUSK
    }

    /**
     * Wallpaper sky mapping for a south-facing view: east on the left, west on the right, 200°
     * of horizon across the width, horizon at [horizonFraction], 75° altitude at the top.
     * `null` when the body is below the horizon or behind the viewer.
     */
    fun toScreen(altitude: Double, azimuth: Double, horizonFraction: Float, heading: Double = 180.0): SkyPoint? {
        if (altitude < -0.5) return null
        val relative = ((azimuth - heading + 540.0) % 360.0) - 180.0
        if (abs(relative) > 100.0) return null
        val x = 0.5 + relative / 200.0
        val y = horizonFraction * (1.0 - altitude.coerceAtMost(75.0) / 75.0 * 0.94)
        return SkyPoint(x.toFloat(), y.toFloat().coerceAtLeast(horizonFraction * 0.06f))
    }

    /** Direction from the Moon towards the Sun on the sky, as a screen angle (south-facing view). */
    private fun brightLimbAngle(moonAlt: Double, moonAz: Double, sunAlt: Double, sunAz: Double): Double {
        fun vec(alt: Double, az: Double) = doubleArrayOf(
            cos(alt * RAD) * cos(az * RAD), // north
            cos(alt * RAD) * sin(az * RAD), // east
            sin(alt * RAD), // up
        )
        val m = vec(moonAlt, moonAz)
        val s = vec(sunAlt, sunAz)
        val dot = m[0] * s[0] + m[1] * s[1] + m[2] * s[2]
        val t = DoubleArray(3) { s[it] - dot * m[it] } // tangent at the Moon towards the Sun
        // Direction of increasing azimuth at the Moon = screen-right on the panorama mapping of
        // [toScreen] (for a south-facing view that is west). Components (north, east, up).
        val rRaw = doubleArrayOf(-m[1], m[0], 0.0)
        val rLen = sqrt(rRaw[0] * rRaw[0] + rRaw[1] * rRaw[1]).takeIf { it > 1e-9 } ?: return 0.0
        val r = DoubleArray(3) { rRaw[it] / rLen }
        val u = doubleArrayOf(m[1] * r[2] - m[2] * r[1], m[2] * r[0] - m[0] * r[2], m[0] * r[1] - m[1] * r[0]) // local up
        val right = t[0] * r[0] + t[1] * r[1] + t[2] * r[2]
        val up = t[0] * u[0] + t[1] * u[1] + t[2] * u[2]
        // Screen y grows downwards.
        return atan2(-up, right) / RAD
    }
}
