package org.opencarproject.launcher.projection

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.view.accessibility.AccessibilityEvent

/**
 * Accessibility service used only to deliver taps and swipes from the car screen to the phone
 * while the phone screen is mirrored without Shizuku. It reads no window content and reacts to
 * no events; the user enables it in the system accessibility settings and can turn it off there.
 */
class DriveDeckTouchService : AccessibilityService() {
    override fun onServiceConnected() {
        instance = this
    }

    override fun onUnbind(intent: android.content.Intent?): Boolean {
        instance = null
        return super.onUnbind(intent)
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) = Unit
    override fun onInterrupt() = Unit

    private fun stroke(path: Path, durationMs: Long) {
        val gesture = GestureDescription.Builder()
            .addStroke(GestureDescription.StrokeDescription(path, 0, durationMs.coerceAtLeast(1)))
            .build()
        dispatchGesture(gesture, null, null)
    }

    companion object {
        @Volatile private var instance: DriveDeckTouchService? = null
        val isActive: Boolean get() = instance != null

        fun tap(x: Float, y: Float): Boolean {
            val service = instance ?: return false
            service.stroke(Path().apply { moveTo(x, y) }, 50)
            return true
        }

        fun swipe(fromX: Float, fromY: Float, toX: Float, toY: Float, durationMs: Long): Boolean {
            val service = instance ?: return false
            service.stroke(Path().apply { moveTo(fromX, fromY); lineTo(toX, toY) }, durationMs)
            return true
        }

        fun back(): Boolean = instance?.performGlobalAction(GLOBAL_ACTION_BACK) ?: false
    }
}
