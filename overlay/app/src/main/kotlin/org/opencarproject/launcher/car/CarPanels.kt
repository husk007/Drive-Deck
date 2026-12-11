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
    /** DriveDeck's own buttons on the left (see [CarRailPainter]). */
    val rail: List<Pair<RailAction, RectF>> = emptyList(),
    /** The news card (tap = next article). */
    val news: RectF? = null,
    /** Next notifications under the clock (news on, wide screen). */
    val noticesLeft: RectF? = null,
    /** The navigation card (tap = open the navigating app). */
    val navigation: RectF? = null,
)

/** What [CarPanelPainter.drawColumn] drew: the notification list (tap target) and its bottom. */
data class ColumnResult(val list: RectF?, val bottom: Float, val nav: RectF? = null)

/**
 * Draws the notification bar and the column with the navigation card and the next notifications.
 * Layout decisions (wide vs. split-screen card, the corner kept free for Android Auto's buttons)
 * are made by [CarDashboardPainter]; this class only paints into the rectangles it gets.
 * Android Auto already shows its own media controls, so DriveDeck does not duplicate them.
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

    private fun sizes(unit: Float) {
        title.textSize = unit * 0.052f
        body.textSize = unit * 0.046f
        dim.textSize = unit * 0.042f
    }

    /** Notification bar: bell with the count and the latest notification, from [left] to [right]. */
    fun drawBar(canvas: Canvas, left: Float, top: Float, right: Float, unit: Float, panels: CarPanels): RectF {
        sizes(unit)
        val radius = unit * 0.03f
        val pad = unit * 0.03f
        val barH = unit * 0.12f
        val bar = RectF(left, top, right, top + barH)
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
        return bar
    }

    /** Navigation card (if guiding) and up to [maxRows] next notifications, inside [box]. */
    fun drawColumn(canvas: Canvas, box: RectF, unit: Float, panels: CarPanels, maxRows: Int = 4): ColumnResult {
        sizes(unit)
        val radius = unit * 0.03f
        val pad = unit * 0.03f
        val gap = unit * 0.025f
        val rowHeight = unit * 0.08f
        var top = box.top
        var navCard: RectF? = null
        panels.navigation?.let { nav ->
            if (box.bottom - top < rowHeight * 2.3f) return ColumnResult(null, box.top)
            val navBox = RectF(box.left, top, box.right, top + rowHeight * 2.3f)
            canvas.drawRoundRect(navBox, radius, radius, card)
            navCard = navBox
            line(canvas, nav.title.ifBlank { nav.app }, title, navBox.left + pad, navBox.top + rowHeight * 0.95f, navBox.right - pad)
            line(canvas, nav.text, body, navBox.left + pad, navBox.top + rowHeight * 1.9f, navBox.right - pad)
            top = navBox.bottom + gap
        }
        val more = panels.notices.drop(1)
        val available = box.bottom - top
        if (!panels.noticeAccess || more.isEmpty() || available < rowHeight * 1.5f || maxRows <= 0) return ColumnResult(null, top - (if (top > box.top) gap else 0f), navCard)
        val rows = ((available - rowHeight * 0.5f) / rowHeight).toInt().coerceIn(1, maxRows)
        val shown = more.take(rows)
        val listBox = RectF(box.left, top, box.right, top + rowHeight * (shown.size + 0.5f))
        canvas.drawRoundRect(listBox, radius, radius, card)
        var y = listBox.top + rowHeight * 0.85f
        shown.forEach { n ->
            val label = n.app + ": " + listOf(n.title, n.text).filter { it.isNotBlank() }.joinToString(" – ")
            line(canvas, label, body, listBox.left + pad, y, listBox.right - pad)
            y += rowHeight
        }
        return ColumnResult(listBox, listBox.bottom, navCard)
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
