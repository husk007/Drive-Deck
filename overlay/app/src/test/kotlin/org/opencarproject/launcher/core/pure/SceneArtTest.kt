package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class SceneArtTest {
    private val sample = """
        {"schema": 1, "canvas": [1672, 941], "unknown": true,
         "skies": {"day": {"file": "sky/day.webp", "sha256": "aa"}},
         "scenes": {
           "KRAKOW": {"default": {"file": "scenes/krakow.webp", "sha256": "bb", "top": 0.23, "source_status": "REVIEW"}},
           "ZYRARDOW": {"default": {"file": "scenes/zyrardow_summer.webp", "sha256": "cc"},
                        "winter": {"file": "scenes/zyrardow_winter.webp", "sha256": "dd"}}
         }}
    """.trimIndent()

    @Test fun parsesIndexAndPicksSeasonalVariant() {
        val index = assertNotNullAnd(SceneArt.parse(sample))
        assertEquals("scenes/krakow.webp", SceneArt.foreground(index, "KRAKOW", Season.WINTER)?.file)
        assertEquals("scenes/zyrardow_winter.webp", SceneArt.foreground(index, "ZYRARDOW", Season.WINTER)?.file)
        assertEquals("scenes/zyrardow_summer.webp", SceneArt.foreground(index, "ZYRARDOW", Season.SPRING)?.file)
        assertNull(SceneArt.foreground(index, "POLAND", Season.SPRING))
        assertEquals("sky/day.webp", SceneArt.sky(index, DayPhase.DAY)?.file)
        assertNull(SceneArt.sky(index, DayPhase.NIGHT))
    }

    @Test fun rejectsBrokenOrIncompatibleIndex() {
        assertNull(SceneArt.parse("{"))
        assertNull(SceneArt.parse("""{"schema": 99}"""))
        assertNull(SceneArt.parse(""))
    }

    @Test fun pathsCannotLeaveTheAssetFolder() {
        assertTrue(SceneArt.isSafePath("scenes/krakow.webp"))
        assertFalse(SceneArt.isSafePath("../secrets.webp"))
        assertFalse(SceneArt.isSafePath("/data/x.webp"))
        assertFalse(SceneArt.isSafePath("scenes/run.sh"))
        assertFalse(SceneArt.isSafePath(""))
    }

    @Test fun coverKeepsAspectAndGroundOnScreen() {
        listOf(800f to 480f, 1024f to 600f, 1280f to 720f, 1920f to 720f, 1080f to 2400f).forEach { (w, h) ->
            val p = SceneArt.coverBottom(1672, 941, w, h)
            assertEquals(1672f / 941f, p.width / p.height, 0.001f)
            assertTrue(p.width >= w - 0.5f && p.height >= h - 0.5f)
            assertEquals(h, p.top + p.height, 0.5f) // bottom edge = viewport bottom
            assertEquals(w / 2f, p.left + p.width / 2f, 0.5f) // centered horizontally
        }
        val sky = SceneArt.coverCenter(1024, 576, 1920f, 720f)
        assertEquals(720f / 2f, sky.top + sky.height / 2f, 0.5f)
    }

    @Test fun tintDarkensNightAndKeepsDay() {
        assertEquals(Tint(1f, 1f, 1f, 1f), SceneArt.tint(DayPhase.DAY, SkyCondition.CLEAR))
        val night = SceneArt.tint(DayPhase.NIGHT, SkyCondition.CLEAR)
        assertTrue(night.r < 0.5f && night.b > night.r)
        assertTrue(SceneArt.tint(DayPhase.DAY, SkyCondition.STORM).g < SceneArt.tint(DayPhase.DAY, SkyCondition.CLOUDY).g)
        // Identity tint gives the identity color matrix.
        val m = SceneArt.colorMatrix(Tint(1f, 1f, 1f, 1f))
        assertEquals(1f, m[0], 1e-5f); assertEquals(1f, m[6], 1e-5f); assertEquals(1f, m[12], 1e-5f); assertEquals(1f, m[18], 1e-5f)
        assertEquals(0f, m[1], 1e-5f); assertEquals(0f, m[4], 1e-5f)
    }

    @Test fun stabilizerNeedsTwoEqualObservations() {
        val s = SceneStabilizer()
        val a = RegionalScene("A", LandscapeKind.CITY)
        val b = RegionalScene("B", LandscapeKind.CITY)
        assertEquals(a, s.offer(a))
        assertEquals(a, s.offer(b))
        assertEquals(a, s.offer(a)) // back and forth on a border: no switch
        assertEquals(a, s.offer(b))
        assertEquals(b, s.offer(b))
    }

    @Test fun regionsWithArtworkAreRecognised() {
        assertEquals("TATRY", RegionResolver.resolve(49.25, 20.0).id)
        assertEquals("BIESZCZADY", RegionResolver.resolve(49.15, 22.5).id)
        assertEquals("ROZTOCZE", RegionResolver.resolve(50.55, 23.1).id)
        assertEquals("KASZUBY", RegionResolver.resolve(54.33, 18.2).id)
        assertEquals("JURA", RegionResolver.resolve(50.5, 19.5).id)
        assertEquals("SOUTHERN_MOUNTAINS", RegionResolver.resolve(49.55, 19.2).id)
        assertEquals("ZYRARDOW_KOSCIOL", RegionResolver.byId("ZYRARDOW_KOSCIOL")?.id)
    }

    @Test fun everySceneHasCoordinatesForWeather() {
        RegionResolver.ALL_SCENES.forEach { scene ->
            val centre = RegionResolver.centreOf(scene.id)
            assertNotNull(scene.id, centre)
            assertTrue(scene.id, centre!!.first in 48.9..55.1 && centre.second in 14.0..24.3)
        }
        assertNull(RegionResolver.centreOf(null))
        assertNull(RegionResolver.centreOf("ATLANTIS"))
    }

    /** The packaged index (copied from the overlay) is valid and every scene ID exists in the app. */
    @Test fun packagedIndexMatchesTheSceneCatalog() {
        val file = listOf("src/main/assets/drivedeck/index.json", "app/src/main/assets/drivedeck/index.json")
            .map(::File).firstOrNull { it.isFile } ?: return
        val index = assertNotNullAnd(SceneArt.parse(file.readText()))
        val ids = RegionResolver.ALL_SCENES.map { it.id }.toSet()
        assertTrue(index.scenes.keys.toString(), ids.containsAll(index.scenes.keys))
        DayPhase.entries.forEach { assertNotNull(it.name, SceneArt.sky(index, it)) }
        index.scenes.values.flatMap { it.values }.forEach {
            assertTrue(it.file, SceneArt.isSafePath(it.file))
            assertTrue(it.file, File(file.parentFile, it.file).isFile)
        }
    }

    private fun <T> assertNotNullAnd(value: T?): T {
        assertNotNull(value)
        return value!!
    }
}
