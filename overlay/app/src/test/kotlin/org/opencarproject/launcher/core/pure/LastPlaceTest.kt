package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class LastPlaceTest {
    private val wiskitki = RegionResolver.resolve(52.0880, 20.3897)

    @Test fun storesOnlyTheSceneAndARoundedObserver() {
        val place = LastPlace.of(wiskitki, 52.08812, 20.38974, 1_000L)
        assertEquals("WISKITKI", place.sceneId)
        assertEquals(52.1, place.latitude, 0.0)
        assertEquals(20.4, place.longitude, 0.0)
        assertEquals(place, LastPlace.decode(place.encode()))
        assertEquals(wiskitki, LastPlace.decode(place.encode())?.scene)
    }

    @Test fun malformedOrUnknownIsNothing() {
        listOf(null, "", "WISKITKI", "WISKITKI;x;20.4;1", "WISKITKI;95;20.4;1", "WISKITKI;52.1;20.4;-5",
            "NO_SUCH_SCENE;52.1;20.4;1", ";52.1;20.4;1", "WISKITKI;52.1;20.4;1;extra")
            .forEach { assertNull(it, LastPlace.decode(it)) }
    }

    @Test fun withoutAFixTheLastPlaceIsShownBeforeTheFallback() {
        val krakow = RegionResolver.resolve(50.0647, 19.9450)
        assertEquals(wiskitki to SceneSource.LAST_LOCATION, DriveDeckRules.scene(null, null, wiskitki))
        assertEquals(krakow to SceneSource.LOCATION, DriveDeckRules.scene(null, krakow, wiskitki))
        assertEquals(SceneSource.MANUAL, DriveDeckRules.scene("ZYRARDOW", null, wiskitki).second)
        assertEquals(RegionResolver.DEFAULT to SceneSource.FALLBACK, DriveDeckRules.scene(null, null, RegionResolver.DEFAULT))
        val state = DriveDeckRules.resolve(DriveDeckSettings(), null, DayPhase.DAY, Season.SUMMER, SkyCondition.CLEAR,
            WeatherFreshness.LIVE, remembered = wiskitki)
        assertEquals("WISKITKI", state.scene.id)
        assertEquals(SceneSource.LAST_LOCATION, state.sceneSource)
    }
}
