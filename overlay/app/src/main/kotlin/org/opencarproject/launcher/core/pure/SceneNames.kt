package org.opencarproject.launcher.core.pure

/**
 * Display names of the DriveDeck scenes. These are Polish place names (proper nouns), so they
 * are identical in every UI language and intentionally not in strings.xml.
 */
object SceneNames {
    private val names = mapOf(
        "ZYRARDOW" to "Żyrardów – Hiellego",
        "ZYRARDOW_KOSCIOL" to "Żyrardów – kościół",
        "WISKITKI" to "Wiskitki",
        "MSZCZONOW" to "Mszczonów",
        "GRODZISK_MAZOWIECKI" to "Grodzisk Mazowiecki",
        "SKIERNIEWICE" to "Skierniewice",
        "WARSAW" to "Warszawa",
        "KRAKOW" to "Kraków",
        "GDANSK" to "Gdańsk",
        "GDYNIA" to "Gdynia",
        "WROCLAW" to "Wrocław",
        "POZNAN" to "Poznań",
        "LODZ" to "Łódź",
        "SZCZECIN" to "Szczecin",
        "KATOWICE" to "Katowice",
        "LUBLIN" to "Lublin",
        "TORUN" to "Toruń",
        "OLSZTYN" to "Olsztyn",
        "BYDGOSZCZ" to "Bydgoszcz",
        "BIALYSTOK" to "Białystok",
        "RZESZOW" to "Rzeszów",
        "KIELCE" to "Kielce",
        "OPOLE" to "Opole",
        "RADOM" to "Radom",
        "CZESTOCHOWA" to "Częstochowa",
        "BIELSKO_BIALA" to "Bielsko-Biała",
        "GLIWICE" to "Gliwice",
        "ZABRZE" to "Zabrze",
        "SOPOT" to "Sopot",
        "ELBLAG" to "Elbląg",
        "KALISZ" to "Kalisz",
        "GORZOW" to "Gorzów Wielkopolski",
        "ZIELONA_GORA" to "Zielona Góra",
        "TATRY" to "Tatry",
        "BIESZCZADY" to "Bieszczady",
        "JURA" to "Jura Krakowsko-Częstochowska",
        "KASZUBY" to "Kaszuby",
        "ROZTOCZE" to "Roztocze",
        "SOUTHERN_MOUNTAINS" to "Karpaty",
        "SUDETES" to "Sudety",
        "BALTIC" to "Bałtyk",
        "MASURIA" to "Mazury",
        "MAZOVIA" to "Mazowsze",
        "POLAND" to "Polska",
    )

    fun of(id: String): String = names[id] ?: id
}
