package org.opencarproject.launcher.car

import android.app.Notification
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.service.notification.StatusBarNotification
import android.text.TextPaint
import android.text.TextUtils
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.util.hasNotificationAccess
import org.opencarproject.launcher.data.source.LauncherNotificationListener
import org.opencarproject.launcher.data.source.MediaSessionSource

/** One notification line for the car screen (no private content is kept after it disappears). */
data class CarNotice(val app: String, val title: String, val text: String)

data class CarMedia(val title: String, val artist: String, val art: Bitmap?, val playing: Boolean)

/** Everything the car dashboard shows besides the wallpaper and the clock. */
data class CarPanels(
    val media: CarMedia?,
    val notices: List<CarNotice>,
    val navigation: CarNotice?,
    val noticeAccess: Boolean,
) {
    companion object {
        val EMPTY = CarPanels(null, emptyList(), null, noticeAccess = true)

        /** Live snapshot of the launcher's own sources (media session, notification listener). */
        fun snapshot(context: Context): CarPanels {
            val now = MediaSessionSource.nowPlaying.value
            val media = now?.takeIf { it.title.isNotBlank() }?.let { CarMedia(it.title, it.artist, it.art, it.isPlaying) }
            return CarPanels(
                media = media,
                notices = LauncherNotificationListener.notifications.value.take(20).mapNotNull { it.toNotice(context) },
                navigation = LauncherNotificationListener.navigation.value?.toNotice(context),
                noticeAccess = context.hasNotificationAccess(),
            )
        }

        private fun StatusBarNotification.toNotice(context: Context): CarNotice? {
            val extras = notification.extras ?: return null
            val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString().orEmpty()
            val text = (extras.getCharSequence(Notification.EXTRA_BIG_TEXT) ?: extras.getCharSequence(Notification.EXTRA_TEXT))
                ?.toString().orEmpty().replace('\n', ' ')
            if (title.isBlank() && text.isBlank()) return null
            val app = runCatching {
                val pm = context.packageManager
                pm.getApplicationLabel(pm.getApplicationInfo(packageName, 0)).toString()
            }.getOrDefault(packageName)
            return CarNotice(app, title, text)
        }
    }
}

/** Tap areas of the drawn panels, in surface pixels (used by SurfaceCallback.onClick). */
data class CarHitTargets(
    val previous: RectF? = null,
    val playPause: RectF? = null,
    val next: RectF? = null,
    val notices: RectF? = null,
)

/**
 * Draws the notification bar across the top and, in the right column, the navigation card
 * (Maps/Waze guidance) and the next notifications, inside the host's stable area. The left
 * column stays for the clock and weather. Android Auto already shows its own media controls in
 * its bottom rail, so DriveDeck does not duplicate them here.
 */
internal class CarPanelPainter(private val context: Context) {
    private val card = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0x99000000.toInt() }
    private val accent = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFFFC857.toInt() }
    private val glyph = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFFFFFFF.toInt() }
    private val title = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xFFFFFFFF.toInt()
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val body = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFE6E6E6.toInt() }
    private val dim = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFB8C4D0.toInt() }

    /** Height of the top bar for this area (the clock column starts below it). */
    fun barHeight(area: Rect): Float = minOf(area.width(), area.height()) * 0.12f

    fun draw(canvas: Canvas, area: Rect, panels: CarPanels): CarHitTargets {
        val unit = minOf(area.width(), area.height()).toFloat()
        val margin = unit * 0.035f
        val radius = unit * 0.03f
        title.textSize = unit * 0.052f
        body.textSize = unit * 0.046f
        dim.textSize = unit * 0.042f
        val pad = unit * 0.03f

        // ---- notification bar (top, full width)
        val barH = barHeight(area)
        val bar = RectF(area.left + margin, area.top + margin * 0.6f, area.right - margin, area.top + margin * 0.6f + barH)
        canvas.drawRoundRect(bar, radius, radius, card)
        val bellSize = barH * 0.42f
        val bellX = bar.left + pad + bellSize * 0.5f
        drawBell(canvas, bellX, bar.centerY(), bellSize)
        val count = panels.notices.size
        var textLeft = bellX + bellSize * 0.9f
        if (count > 0) {
            val badgeR = barH * 0.2f
            canvas.drawCircle(bellX + bellSize * 0.45f, bar.centerY() - bellSize * 0.4f, badgeR, accent)
            val badge = TextPaint(title).apply { color = 0xFF1A1A1A.toInt(); textSize = badgeR * 1.3f; textAlign = Paint.Align.CENTER }
            canvas.drawText(if (count > 99) "99+" else count.toString(), bellX + bellSize * 0.45f, bar.centerY() - bellSize * 0.4f + badgeR * 0.45f, badge)
            textLeft += badgeR
        }
        val latest = panels.notices.firstOrNull()
        val barText = when {
            !panels.noticeAccess -> context.getString(R.string.notifications_access_prompt)
            latest == null -> context.getString(R.string.notifications_empty)
            else -> latest.app + ": " + listOf(latest.title, latest.text).filter { it.isNotBlank() }.joinToString(" – ")
        }
        line(canvas, barText, if (latest != null) body else dim, textLeft, bar.centerY() + body.textSize * 0.35f, bar.right - pad)

        // ---- right column: navigation, then the next notifications
        val columnLeft = area.left + area.width() * 0.52f
        val columnRight = area.right - margin
        var top = bar.bottom + margin
        val bottomLimit = area.bottom - margin
        val rowHeight = unit * 0.08f
        panels.navigation?.let { nav ->
            val box = RectF(columnLeft, top, columnRight, top + rowHeight * 2.3f)
            canvas.drawRoundRect(box, radius, radius, card)
            line(canvas, nav.title.ifBlank { nav.app }, title, box.left + pad, box.top + rowHeight * 0.95f, box.right - pad)
            line(canvas, nav.text, body, box.left + pad, box.top + rowHeight * 1.9f, box.right - pad)
            top = box.bottom + margin * 0.6f
        }
        var listBox: RectF? = null
        val more = panels.notices.drop(1)
        val available = bottomLimit - top
        if (panels.noticeAccess && more.isNotEmpty() && available > rowHeight * 1.5f) {
            val rows = ((available - rowHeight * 0.5f) / rowHeight).toInt().coerceIn(1, 4)
            val shown = more.take(rows)
            val box = RectF(columnLeft, top, columnRight, top + rowHeight * (shown.size + 0.5f))
            canvas.drawRoundRect(box, radius, radius, card)
            var y = box.top + rowHeight * 0.85f
            shown.forEach { n ->
                val label = n.app + ": " + listOf(n.title, n.text).filter { it.isNotBlank() }.joinToString(" – ")
                line(canvas, label, body, box.left + pad, y, box.right - pad)
                y += rowHeight
            }
            listBox = box
        }
        return CarHitTargets(notices = listBox?.let { RectF(it).apply { union(bar) } } ?: bar)
    }

    private fun drawBell(canvas: Canvas, cx: Float, cy: Float, s: Float) {
        val path = android.graphics.Path().apply {
            moveTo(cx - s * 0.5f, cy + s * 0.3f)
            quadTo(cx - s * 0.45f, cy - s * 0.55f, cx, cy - s * 0.55f)
            quadTo(cx + s * 0.45f, cy - s * 0.55f, cx + s * 0.5f, cy + s * 0.3f)
            close()
        }
        canvas.drawPath(path, glyph)
        canvas.drawRect(cx - s * 0.6f, cy + s * 0.28f, cx + s * 0.6f, cy + s * 0.4f, glyph)
        canvas.drawCircle(cx, cy + s * 0.52f, s * 0.12f, glyph)
    }

    private fun line(canvas: Canvas, text: String, paint: TextPaint, x: Float, baseline: Float, right: Float) {
        if (right <= x) return
        val fitted = TextUtils.ellipsize(text, paint, right - x, TextUtils.TruncateAt.END)
        canvas.drawText(fitted, 0, fitted.length, x, baseline, paint)
    }





}
