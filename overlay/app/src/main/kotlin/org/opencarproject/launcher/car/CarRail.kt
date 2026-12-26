package org.opencarproject.launcher.car

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import androidx.core.content.ContextCompat
import org.opencarproject.launcher.R

/** Buttons of DriveDeck's own rail on the left, next to the driver (left-hand-drive cars). */
enum class RailAction(val icon: Int) {
    APPS(R.drawable.drivedeck_ic_apps),
    MAPS(R.drawable.drivedeck_ic_map),
    BACK(R.drawable.drivedeck_ic_back),
    CLOSE(R.drawable.drivedeck_ic_close),
}

/**
 * Android Auto always places its own action strip on the right and an app cannot move it, so
 * DriveDeck draws its main buttons itself in a column on the left edge of the surface (taps come
 * through SurfaceCallback.onClick). Big round targets (64 dp), vertically centred.
 */
class CarRailPainter(private val context: Context) {
    private val background = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0x99000000.toInt() }
    private val button = Paint(Paint.ANTI_ALIAS_FLAG)
    private val ring = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }

    /** Rail width in pixels for the car screen density. */
    fun width(dpi: Int): Float = 88f * density(dpi)

    private fun density(dpi: Int) = dpi.coerceAtLeast(120) / 160f

    /** Tap areas of [actions], top to bottom, centred vertically in a surface of [height]. */
    fun layout(height: Int, dpi: Int, actions: List<RailAction>, left: Float = 0f): List<Pair<RailAction, RectF>> {
        if (actions.isEmpty()) return emptyList()
        val d = density(dpi)
        val size = 64f * d
        val gap = 20f * d
        val total = actions.size * size + (actions.size - 1) * gap
        val x = left + (width(dpi) - size) / 2f
        var y = (height - total) / 2f
        return actions.map { action ->
            val rect = RectF(x, y, x + size, y + size)
            y += size + gap
            action to rect
        }
    }

    fun draw(canvas: Canvas, height: Int, dpi: Int, buttons: List<Pair<RailAction, RectF>>, left: Float = 0f) {
        if (buttons.isEmpty()) return
        canvas.drawRect(left, 0f, left + width(dpi), height.toFloat(), background)
        // Gently tinted with the launcher's accent color, with a thin accent ring.
        button.color = CarAccent.button
        ring.color = CarAccent.ring
        ring.strokeWidth = 1.5f * density(dpi)
        buttons.forEach { (action, rect) ->
            canvas.drawOval(rect, button)
            val inner = ring.strokeWidth / 2f
            canvas.drawOval(RectF(rect.left + inner, rect.top + inner, rect.right - inner, rect.bottom - inner), ring)
            val icon = ContextCompat.getDrawable(context, action.icon)?.mutate() ?: return@forEach
            val inset = rect.width() * 0.28f
            icon.setBounds((rect.left + inset).toInt(), (rect.top + inset).toInt(), (rect.right - inset).toInt(), (rect.bottom - inset).toInt())
            icon.draw(canvas)
        }
    }
}
