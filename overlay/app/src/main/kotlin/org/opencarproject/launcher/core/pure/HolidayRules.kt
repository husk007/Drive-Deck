package org.opencarproject.launcher.core.pure

import java.time.LocalDate
import java.time.Month

/**
 * Festive wallpaper period. Christmas: from 20 December (the days before Christmas Eve) to
 * 6 January (Epiphany, the end of the Christmas season in Poland), in the phone's local date.
 * Independent of the location: the place name, weather and news still follow the real place.
 */
object HolidayRules {
    fun isChristmas(date: LocalDate): Boolean =
        (date.month == Month.DECEMBER && date.dayOfMonth >= 20) ||
            (date.month == Month.JANUARY && date.dayOfMonth <= 6)
}
