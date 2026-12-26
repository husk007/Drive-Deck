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
/** [postedMs]: when it was posted (0 = unknown), shown as "5 min". */
data class CarNotice(val app: String, val title: String, val text: String, val postedMs: Long = 0L)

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
            return CarNotice(app, title, text, postTime)
        }
    }
}

/** Tap areas of the drawn panels, in surface pixels (used by SurfaceCallback.onClick). */
data class CarHitTargets(
    /** The "now playing" card (tap = play/pause). */
    val playPause: RectF? = null,
    /** The notification card (tap = the list of notifications). */
    val notices: RectF? = null,
    /** DriveDeck's own buttons on the left (see [CarRailPainter]). */
    val rail: List<Pair<RailAction, RectF>> = emptyList(),
    /** The news card (tap = next article). */
    val news: RectF? = null,
    /** The navigation card (tap = open the navigating app). */
    val navigation: RectF? = null,
)

/**
 * The cards of the car dashboard: notifications, "now playing" and navigation. Layout decisions
 * (columns, the corner kept free for Android Auto's button) are made by [CarDashboardPainter];
 * this class only paints into the rectangles it gets. Sizes follow [unit] (the content area's
 * shorter side), so they scale with the car screen.
 */
internal class CarPanelPainter(private val context: Context) {
    private val card = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xA6000000.toInt() }
    private val accent = Paint(Paint.ANTI_ALIAS_FLAG)
    private val glyph = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFFFFFFF.toInt() }
    private val divider = Paint().apply { color = 0x33FFFFFF }
    private val title = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xFFFFFFFF.toInt()
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val appName = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val body = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFE6E6E6.toInt() }
    private val dim = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFB8C4D0.toInt() }

    /** Accent from the launcher setting, read on every draw. */
    private fun applyAccent() {
        accent.color = CarAccent.color
        appName.color = CarAccent.color
    }

    private fun radius(unit: Float) = unit * 0.035f
    private fun pad(unit: Float) = unit * 0.035f

    /**
     * Notification card filling [box] (newest first): header with the count, then two lines per
     * notification (app and title, then the text) as many as fit. Returns the card drawn.
     */
    fun drawNotices(canvas: Canvas, box: RectF, unit: Float, panels: CarPanels, now: Long = System.currentTimeMillis()): RectF? {
        val pad = pad(unit)
        applyAccent()
        appName.textSize = unit * 0.05f
        title.textSize = unit * 0.058f
        body.textSize = unit * 0.054f
        dim.textSize = unit * 0.046f
        val header = unit * 0.095f
        val row = unit * 0.15f
        if (box.height() < header + pad) return null
        val notices = panels.notices
        val fit = ((box.height() - header - pad * 0.6f) / row).toInt().coerceAtLeast(0)
        val shown = if (!panels.noticeAccess) emptyList() else notices.take(fit)
        // Notifications that do not fit (a very short card) leave only the header with its count.
        val hidden = panels.noticeAccess && shown.isEmpty() && notices.isNotEmpty()
        val height = when {
            hidden -> header
            shown.isEmpty() -> header + row * 0.7f
            else -> header + row * shown.size + pad * 0.4f
        }
        val cardBox = RectF(box.left, box.top, box.right, box.top + minOf(height, box.height()))
        canvas.drawRoundRect(cardBox, radius(unit), radius(unit), card)

        // Header: bell, "Powiadomienia", count badge.
        val cy = cardBox.top + header * 0.55f
        val bell = header * 0.42f
        drawBell(canvas, cardBox.left + pad + bell * 0.5f, cy, bell)
        val label = context.getString(R.string.notifications)
        var x = cardBox.left + pad + bell * 1.4f
        canvas.drawText(label, x, cy + dim.textSize * 0.35f, dim)
        x += dim.measureText(label) + pad * 0.6f
        if (notices.isNotEmpty()) {
            val count = if (notices.size > 99) "99+" else notices.size.toString()
            val badge = TextPaint(title).apply { color = 0xFF1A1A1A.toInt(); textSize = dim.textSize * 0.9f; textAlign = Paint.Align.CENTER }
            val w = maxOf(badge.measureText(count) + pad * 0.8f, header * 0.5f)
            val r = RectF(x, cy - header * 0.25f, x + w, cy + header * 0.25f)
            canvas.drawRoundRect(r, r.height() / 2f, r.height() / 2f, accent)
            canvas.drawText(count, r.centerX(), cy + badge.textSize * 0.36f, badge)
        }

        var top = cardBox.top + header
        if (hidden) return cardBox
        if (shown.isEmpty()) {
            val message = context.getString(if (!panels.noticeAccess) R.string.notifications_access_prompt else R.string.notifications_empty)
            line(canvas, message, dim, cardBox.left + pad, top + row * 0.35f, cardBox.right - pad)
            return cardBox
        }
        shown.forEachIndexed { i, n ->
            if (i > 0) canvas.drawRect(cardBox.left + pad, top, cardBox.right - pad, top + 1f, divider)
            val first = top + row * 0.42f
            val age = ago(n.postedMs, now)
            val ageWidth = if (age.isEmpty()) 0f else dim.measureText(age) + pad * 0.5f
            val appText = n.app.uppercase()
            val appWidth = minOf(appName.measureText(appText), cardBox.width() * 0.4f)
            line(canvas, appText, appName, cardBox.left + pad, first, cardBox.left + pad + appWidth)
            val headline = n.title.ifBlank { n.text }
            line(canvas, headline, title, cardBox.left + pad + appWidth + pad * 0.5f, first, cardBox.right - pad - ageWidth)
            if (age.isNotEmpty()) canvas.drawText(age, cardBox.right - pad - dim.measureText(age), first, dim)
            if (n.title.isNotBlank() && n.text.isNotBlank()) line(canvas, n.text, body, cardBox.left + pad, top + row * 0.83f, cardBox.right - pad)
            top += row
        }
        return cardBox
    }

    /** "Now playing": cover, title, artist and a playing/paused mark. Returns the card drawn. */
    fun drawNowPlaying(canvas: Canvas, left: Float, top: Float, right: Float, unit: Float, media: CarMedia): RectF {
        val pad = pad(unit)
        applyAccent()
        val height = unit * 0.19f
        val box = RectF(left, top, right, top + height)
        canvas.drawRoundRect(box, radius(unit), radius(unit), card)
        val cover = height - pad * 1.2f
        val coverBox = RectF(box.left + pad * 0.6f, box.top + pad * 0.6f, box.left + pad * 0.6f + cover, box.top + pad * 0.6f + cover)
        val art = media.art?.takeIf { !it.isRecycled }
        if (art != null) {
            canvas.save()
            val clip = android.graphics.Path().apply { addRoundRect(coverBox, radius(unit) * 0.7f, radius(unit) * 0.7f, android.graphics.Path.Direction.CW) }
            canvas.clipPath(clip)
            canvas.drawBitmap(art, null, coverBox, Paint(Paint.FILTER_BITMAP_FLAG))
            canvas.restore()
        } else {
            canvas.drawRoundRect(coverBox, radius(unit) * 0.7f, radius(unit) * 0.7f, Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF3A4350.toInt() })
            drawNote(canvas, coverBox)
        }
        val textLeft = coverBox.right + pad * 0.7f
        val mark = unit * 0.05f
        val textRight = box.right - pad - mark - pad * 0.5f
        title.textSize = unit * 0.06f
        body.textSize = unit * 0.052f
        line(canvas, media.title, title, textLeft, box.top + height * 0.45f, textRight)
        if (media.artist.isNotBlank()) line(canvas, media.artist, body, textLeft, box.top + height * 0.8f, textRight)
        // Playing: three accent bars of different heights; paused: two white bars.
        val mx = box.right - pad - mark
        val base = box.centerY() + mark * 0.5f
        if (media.playing) {
            listOf(0.55f, 1f, 0.75f).forEachIndexed { i, h ->
                val bx = mx + i * mark * 0.36f
                canvas.drawRoundRect(RectF(bx, base - mark * h, bx + mark * 0.24f, base), mark * 0.08f, mark * 0.08f, accent)
            }
        } else {
            canvas.drawRect(mx, base - mark, mx + mark * 0.3f, base, glyph)
            canvas.drawRect(mx + mark * 0.55f, base - mark, mx + mark * 0.85f, base, glyph)
        }
        return box
    }

    /** Navigation card: accent stripe, the next manoeuvre (large) and distance/arrival. */
    fun drawNavigation(canvas: Canvas, left: Float, top: Float, right: Float, unit: Float, nav: CarNotice): RectF {
        val pad = pad(unit)
        applyAccent()
        val height = unit * 0.2f
        val box = RectF(left, top, right, top + height)
        canvas.drawRoundRect(box, radius(unit), radius(unit), card)
        canvas.drawRoundRect(RectF(box.left, box.top, box.left + pad * 0.35f, box.bottom), pad * 0.2f, pad * 0.2f, accent)
        // Arrow in a circle, as on the map apps' own cards.
        val r = height * 0.28f
        val cx = box.left + pad * 0.9f + r
        val cy = box.centerY()
        canvas.drawCircle(cx, cy, r, accent)
        val arrow = android.graphics.Path().apply {
            moveTo(cx, cy - r * 0.6f)
            lineTo(cx + r * 0.45f, cy + r * 0.05f)
            lineTo(cx + r * 0.15f, cy + r * 0.05f)
            lineTo(cx + r * 0.15f, cy + r * 0.55f)
            lineTo(cx - r * 0.15f, cy + r * 0.55f)
            lineTo(cx - r * 0.15f, cy + r * 0.05f)
            lineTo(cx - r * 0.45f, cy + r * 0.05f)
            close()
        }
        canvas.drawPath(arrow, Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF1A1A1A.toInt() })
        val textLeft = cx + r + pad * 0.7f
        title.textSize = unit * 0.064f
        body.textSize = unit * 0.054f
        line(canvas, nav.title.ifBlank { nav.app }, title, textLeft, box.top + height * 0.45f, box.right - pad)
        line(canvas, nav.text, body, textLeft, box.top + height * 0.8f, box.right - pad)
        return box
    }

    private fun ago(postedMs: Long, now: Long): String {
        if (postedMs <= 0L || postedMs > now) return ""
        val minutes = (now - postedMs) / 60_000L
        return when {
            minutes < 1 -> context.getString(R.string.drivedeck_ago_now)
            minutes < 60 -> context.getString(R.string.drivedeck_ago_minutes, minutes)
            minutes < 24 * 60 -> context.getString(R.string.drivedeck_ago_hours, minutes / 60)
            else -> ""
        }
    }

    private fun drawNote(canvas: Canvas, box: RectF) {
        val s = box.width()
        val stem = RectF(box.left + s * 0.55f, box.top + s * 0.22f, box.left + s * 0.6f, box.top + s * 0.68f)
        canvas.drawRect(stem, glyph)
        canvas.drawCircle(box.left + s * 0.47f, box.top + s * 0.7f, s * 0.12f, glyph)
        canvas.drawRect(box.left + s * 0.55f, box.top + s * 0.22f, box.left + s * 0.75f, box.top + s * 0.3f, glyph)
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
