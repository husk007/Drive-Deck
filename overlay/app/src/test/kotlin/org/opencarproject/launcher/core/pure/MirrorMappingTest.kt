package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class MirrorMappingTest {
    @Test fun landscapePhoneOnWideCarScreen() {
        // Phone 2400x1080 landscape on a 1280x560 car surface: height-limited, bars left/right.
        val f = MirrorMapping.fit(1280, 560, 2400, 1080)
        assertEquals(560f / 1080f, f.scale, 1e-4f)
        assertEquals(0f, f.offsetY, 0.01f)
        val centre = MirrorMapping.toPhone(640f, 280f, 1280, 560, 2400, 1080)
        assertNotNull(centre)
        assertEquals(1200f, centre!!.first, 0.5f)
        assertEquals(540f, centre.second, 0.5f)
        assertNull(MirrorMapping.toPhone(5f, 280f, 1280, 560, 2400, 1080)) // left bar
    }

    @Test fun portraitPhoneIsPillarboxed() {
        val f = MirrorMapping.fit(1280, 720, 1080, 2400)
        assertEquals(720f / 2400f, f.scale, 1e-4f)
        val corner = MirrorMapping.toPhone(f.offsetX + 1f, 1f, 1280, 720, 1080, 2400)!!
        assertEquals(1f / f.scale, corner.first, 0.5f)
        assertNull(MirrorMapping.toPhone(100f, 360f, 1280, 720, 1080, 2400))
        assertNull(MirrorMapping.toPhone(10f, 10f, 0, 720, 1080, 2400))
    }
}
