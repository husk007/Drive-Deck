package org.opencarproject.launcher.core.news

/** A news feed: display name and RSS/Atom URL. */
data class NewsFeed(val name: String, val url: String)

/**
 * Feeds for the place shown on the car screen: the town's own news first (official town sites,
 * which publish whole texts), then the public regional radio of its voivodeship, then national
 * news. Sources were checked on 2026-12-11; texts that are only teasers are completed from the
 * article page by [NewsText.extractArticle] or skipped.
 */
object NewsSources {
    private val ZYRARDOW = NewsFeed("Żyrardów", "https://www.zyrardow.pl/feed/")
    private val WISKITKI = NewsFeed("Gmina Wiskitki", "https://www.wiskitki.pl/feed/")
    private val GRODZISK = NewsFeed("Grodzisk Mazowiecki", "https://www.grodzisk.pl/feed/")
    private val RADOM = NewsFeed("Radom", "https://www.radom.pl/rss")
    private val BYDGOSZCZ = NewsFeed("Bydgoszcz", "https://www.bydgoszcz.pl/rss")
    private val WROCLAW = NewsFeed("Wrocław", "https://www.wroclaw.pl/rss")
    private val GLIWICE = NewsFeed("Gliwice", "https://www.gliwice.eu/rss.xml")
    private val EPOZNAN = NewsFeed("epoznan.pl", "https://epoznan.pl/rss")

    // Public regional radio stations (one per voivodeship where a feed works).
    private val MAZOWSZE = NewsFeed("Radio dla Ciebie", "https://www.rdc.pl/feed/")
    private val LODZKIE = NewsFeed("Radio Łódź", "https://www.radiolodz.pl/rss")
    private val POMORSKIE = NewsFeed("Radio Gdańsk", "https://radiogdansk.pl/feed/")
    private val MALOPOLSKIE = NewsFeed("Radio Kraków", "https://www.radiokrakow.pl/rss")
    private val LUBELSKIE = NewsFeed("Radio Lublin", "https://radio.lublin.pl/feed/")
    private val SWIETOKRZYSKIE = NewsFeed("Radio Kielce", "https://www.radiokielce.pl/rss")
    private val PODKARPACKIE = NewsFeed("Radio Rzeszów", "https://www.radio.rzeszow.pl/rss")
    private val PODLASKIE = NewsFeed("Radio Białystok", "https://www.radio.bialystok.pl/rss")
    private val LUBUSKIE = NewsFeed("Radio Zachód", "https://zachod.pl/feed/")
    private val SLASKIE = NewsFeed("TVS", "https://tvs.pl/feed/")
    private val ZACHODNIOPOMORSKIE = NewsFeed("Radio Szczecin", "https://radioszczecin.pl/rss.php")
    private val KUJAWSKO_POMORSKIE = NewsFeed("Polskie Radio PiK", "https://www.radiopik.pl/rss.php")
    private val WARMINSKO_MAZURSKIE = NewsFeed("Radio Olsztyn", "https://radioolsztyn.pl/rss")
    private val OPOLSKIE = NewsFeed("Radio Opole", "https://radio.opole.pl/rss")

    private val NATIONAL = listOf(
        NewsFeed("Polsat News", "https://www.polsatnews.pl/rss/wszystkie.xml"),
        NewsFeed("Interia", "https://wydarzenia.interia.pl/feed"),
    )

    private val byScene: Map<String, List<NewsFeed>> = mapOf(
        // Żyrardów and the towns around it (Wiskitki and Mszczonów are in Żyrardów county).
        "ZYRARDOW" to listOf(ZYRARDOW, MAZOWSZE),
        "ZYRARDOW_KOSCIOL" to listOf(ZYRARDOW, MAZOWSZE),
        "WISKITKI" to listOf(WISKITKI, ZYRARDOW, MAZOWSZE),
        "MSZCZONOW" to listOf(ZYRARDOW, MAZOWSZE),
        "GRODZISK_MAZOWIECKI" to listOf(GRODZISK, MAZOWSZE),
        "SKIERNIEWICE" to listOf(LODZKIE),
        "WARSAW" to listOf(MAZOWSZE),
        "RADOM" to listOf(RADOM, MAZOWSZE),
        "MAZOVIA" to listOf(MAZOWSZE),
        "LODZ" to listOf(LODZKIE),
        "GDANSK" to listOf(POMORSKIE),
        "GDYNIA" to listOf(POMORSKIE),
        "SOPOT" to listOf(POMORSKIE),
        "KASZUBY" to listOf(POMORSKIE),
        "BALTIC" to listOf(POMORSKIE, ZACHODNIOPOMORSKIE),
        "KRAKOW" to listOf(MALOPOLSKIE),
        "TATRY" to listOf(MALOPOLSKIE),
        "SOUTHERN_MOUNTAINS" to listOf(MALOPOLSKIE),
        "LUBLIN" to listOf(LUBELSKIE),
        "ROZTOCZE" to listOf(LUBELSKIE),
        "KIELCE" to listOf(SWIETOKRZYSKIE),
        "RZESZOW" to listOf(PODKARPACKIE),
        "BIESZCZADY" to listOf(PODKARPACKIE),
        "BIALYSTOK" to listOf(PODLASKIE),
        "GORZOW" to listOf(LUBUSKIE),
        "ZIELONA_GORA" to listOf(LUBUSKIE),
        "KATOWICE" to listOf(SLASKIE),
        "GLIWICE" to listOf(GLIWICE, SLASKIE),
        "ZABRZE" to listOf(SLASKIE),
        "CZESTOCHOWA" to listOf(SLASKIE),
        "BIELSKO_BIALA" to listOf(SLASKIE),
        "JURA" to listOf(SLASKIE, MALOPOLSKIE),
        "SZCZECIN" to listOf(ZACHODNIOPOMORSKIE),
        "BYDGOSZCZ" to listOf(BYDGOSZCZ, KUJAWSKO_POMORSKIE),
        "TORUN" to listOf(KUJAWSKO_POMORSKIE),
        "OLSZTYN" to listOf(WARMINSKO_MAZURSKIE),
        "ELBLAG" to listOf(WARMINSKO_MAZURSKIE),
        "MASURIA" to listOf(WARMINSKO_MAZURSKIE),
        "OPOLE" to listOf(OPOLSKIE),
        "POZNAN" to listOf(EPOZNAN),
        "KALISZ" to listOf(EPOZNAN),
        "WROCLAW" to listOf(WROCLAW),
        "SUDETES" to listOf(WROCLAW),
    )

    /** Local feeds first, national news last (also the only ones for "Polska"). */
    fun forScene(sceneId: String?): List<NewsFeed> = (byScene[sceneId].orEmpty() + NATIONAL).distinct()

    /** Every scene with its own (non-national) news. */
    val localScenes: Set<String> get() = byScene.keys
}
