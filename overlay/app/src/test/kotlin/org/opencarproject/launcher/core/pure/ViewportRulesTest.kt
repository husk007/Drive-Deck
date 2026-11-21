package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ViewportRulesTest {
    @Test fun handlesTypicalLandscapeProjectionResolutions() {
        val small = ViewportRules.fromPixels(800, 480, 160)
        val hd = ViewportRules.fromPixels(1280, 720, 160)
        assertEquals(3, small.suggestedColumns)
        assertEquals(4, hd.suggestedColumns)
        assertTrue(small.minimumTouchDp >= 48)
        assertEquals(800f, small.widthDp)
    }

    @Test fun usesDensityAndAvailableSpaceInsteadOfHardcodedScreen() {
        val denser = ViewportRules.fromPixels(1280, 720, 320)
        assertEquals(640f, denser.widthDp)
        assertEquals(3, denser.suggestedColumns)
        assertTrue(ViewportRules.fromPixels(640, 300, 160).compact)
    }
}
