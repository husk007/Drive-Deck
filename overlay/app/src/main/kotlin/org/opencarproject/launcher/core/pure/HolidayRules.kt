package org.opencarproject.launcher.core.pure

import java.time.LocalDate
import java.time.Month

/** Popular occasions in Poland with their own (commercial-style, not religious) wallpaper. */
enum class Holiday {
    CHRISTMAS,
    NEW_YEAR,
    VALENTINES,
    FAT_THURSDAY,
    WOMENS_DAY,
    EASTER,
    FLAGS,
    MOTHERS_DAY,
    CHILDRENS_DAY,
    HALLOWEEN,
}

/**
 * Which festive wallpaper a day gets, by the phone's local date, independent of the location
 * (the place name, weather and news still follow the real place):
 * - Christmas: 6 December (Mikołajki) and 20 December–6 January, except New Year's Eve and Day;
 * - New Year: 31 December and 1 January;
 * - Fat Thursday: the Thursday 52 days before Easter;
 * - Easter: Saturday to Monday;
 * - Valentine's Day 14 February, Women's Day 8 March, Mother's Day 26 May, Children's Day 1 June,
 *   Halloween 31 October;
 * - white-red flags: 1–3 May and 11 November.
 */
object HolidayRules {
    fun holiday(date: LocalDate): Holiday? {
        val m = date.month
        val d = date.dayOfMonth
        val easter = easter(date.year)
        return when {
            (m == Month.DECEMBER && d == 31) || (m == Month.JANUARY && d == 1) -> Holiday.NEW_YEAR
            (m == Month.DECEMBER && (d >= 20 || d == 6)) || (m == Month.JANUARY && d <= 6) -> Holiday.CHRISTMAS
            date == easter.minusDays(52) -> Holiday.FAT_THURSDAY
            !date.isBefore(easter.minusDays(1)) && !date.isAfter(easter.plusDays(1)) -> Holiday.EASTER
            m == Month.FEBRUARY && d == 14 -> Holiday.VALENTINES
            m == Month.MARCH && d == 8 -> Holiday.WOMENS_DAY
            (m == Month.MAY && d <= 3) || (m == Month.NOVEMBER && d == 11) -> Holiday.FLAGS
            m == Month.MAY && d == 26 -> Holiday.MOTHERS_DAY
            m == Month.JUNE && d == 1 -> Holiday.CHILDRENS_DAY
            m == Month.OCTOBER && d == 31 -> Holiday.HALLOWEEN
            else -> null
        }
    }

    fun isChristmas(date: LocalDate): Boolean = holiday(date) == Holiday.CHRISTMAS

    /** Easter Sunday (Gregorian calendar, anonymous algorithm). */
    fun easter(year: Int): LocalDate {
        val a = year % 19
        val b = year / 100
        val c = year % 100
        val d = b / 4
        val e = b % 4
        val f = (b + 8) / 25
        val g = (b - f + 1) / 3
        val h = (19 * a + b - d - g + 15) % 30
        val i = c / 4
        val k = c % 4
        val l = (32 + 2 * e + 2 * i - h - k) % 7
        val m = (a + 11 * h + 22 * l) / 451
        val month = (h + l - 7 * m + 114) / 31
        val day = (h + l - 7 * m + 114) % 31 + 1
        return LocalDate.of(year, month, day)
    }
}
