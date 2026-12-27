package org.opencarproject.launcher.car

import android.content.Context
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.PorterDuff
import android.graphics.PorterDuffXfermode
import android.graphics.Shader
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.text.Layout
import android.text.SpannableStringBuilder
import android.text.Spanned
import android.text.StaticLayout
import android.text.TextPaint
import android.text.TextUtils
import android.text.style.AbsoluteSizeSpan
import android.text.style.StyleSpan
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.news.NewsArticle
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/**
 * The news card on the car dashboard. The card itself is part of the (cached) dashboard; the
 * header and the scrolling article are drawn on top of it every frame, clipped to the card.
 */
internal class CarNewsPainter(private val context: Context) {
    private val card = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xA6000000.toInt() }
    private val label = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val meta = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFB8C4D0.toInt() }
    private val body = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFF0F0F0.toInt() }
    private val time = DateTimeFormatter.ofPattern("d.MM HH:mm")

    private var cacheKey: String? = null
    private var cached: StaticLayout? = null

    private val progressPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val trackPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0x33FFFFFF }

    /** Corner Android Auto may cover with its button: no header text there, the article starts below. */
    var notch: RectF? = null

    private fun sizes(unit: Float) {
        label.color = CarAccent.color
        progressPaint.color = CarAccent.color
        label.textSize = unit * 0.05f
        meta.textSize = unit * 0.046f
        body.textSize = unit * 0.06f
    }

    fun drawCard(canvas: Canvas, box: RectF, unit: Float) {
        val radius = unit * 0.035f
        canvas.drawRoundRect(box, radius, radius, card)
    }

    private fun pad(unit: Float) = unit * 0.035f
    private fun headerHeight(unit: Float) = unit * 0.09f

    private fun underNotch(box: RectF): RectF? = notch?.takeIf { it.left < box.right && box.top < it.bottom }

    /** Where the article scrolls inside [box]. */
    fun textArea(box: RectF, unit: Float): RectF {
        val p = pad(unit)
        var top = box.top + headerHeight(unit) + p * 0.5f
        underNotch(box)?.let { top = maxOf(top, it.bottom + p * 0.3f) }
        return RectF(box.left + p, top, box.right - p, box.bottom - p * 0.9f)
    }

    /** Title (bold, larger) and every paragraph, wrapped to [width]. Cached per article and width. */
    fun layout(article: NewsArticle, width: Int, unit: Float): StaticLayout {
        sizes(unit)
        val key = article.link + "|" + width + "|" + body.textSize
        cached?.takeIf { key == cacheKey }?.let { return it }
        val text = SpannableStringBuilder()
        text.append(article.title)
        text.setSpan(StyleSpan(Typeface.BOLD), 0, text.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        text.setSpan(AbsoluteSizeSpan((body.textSize * 1.18f).toInt()), 0, text.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        article.paragraphs.forEach { paragraph ->
            text.append("\n\n")
            text.append(paragraph)
        }
        val built = StaticLayout.Builder.obtain(text, 0, text.length, body, width.coerceAtLeast(1))
            .setAlignment(Layout.Alignment.ALIGN_NORMAL)
            .setLineSpacing(0f, 1.18f)
            .setIncludePad(false)
            .build()
        cacheKey = key
        cached = built
        return built
    }

    /** Header (label, source, time, position) and the article scrolled by [offset] pixels. */
    fun drawContent(
        canvas: Canvas,
        box: RectF,
        unit: Float,
        article: NewsArticle?,
        position: String,
        offset: Float,
        placeholder: String?,
        progress: Float = -1f,
    ) {
        sizes(unit)
        val p = pad(unit)
        val baseline = box.top + p * 0.4f + headerHeight(unit) * 0.7f
        val headerRight = underNotch(box)?.let { minOf(box.right, it.left) - p } ?: (box.right - p)
        val labelText = context.getString(R.string.drivedeck_news_header).uppercase()
        canvas.drawText(labelText, box.left + p, baseline, label)
        var x = box.left + p + label.measureText(labelText) + p * 0.6f
        val right = headerRight - (if (position.isNotEmpty()) meta.measureText(position) + p * 0.6f else 0f)
        if (article != null) {
            val source = listOfNotNull(article.source, article.publishedMs?.let { time.format(Instant.ofEpochMilli(it).atZone(ZoneId.systemDefault())) })
                .joinToString(" · ")
            if (right > x) {
                val fitted = TextUtils.ellipsize(source, meta, right - x, TextUtils.TruncateAt.END)
                canvas.drawText(fitted, 0, fitted.length, x, baseline, meta)
            }
            if (position.isNotEmpty()) canvas.drawText(position, headerRight - meta.measureText(position), baseline, meta)
            // How far this article is (time until the next one), along the bottom edge.
            if (progress >= 0f) {
                val inset = unit * 0.035f
                val h = maxOf(2f, unit * 0.007f)
                val y = box.bottom - p * 0.45f
                val track = RectF(box.left + inset, y - h, box.right - inset, y)
                canvas.drawRoundRect(track, h, h, trackPaint)
                canvas.drawRoundRect(RectF(track.left, track.top, track.left + track.width() * progress.coerceIn(0f, 1f), track.bottom), h, h, progressPaint)
            }
        }
        val area = textArea(box, unit)
        if (article == null) {
            placeholder?.let {
                val fitted = TextUtils.ellipsize(it, meta, area.width(), TextUtils.TruncateAt.END)
                canvas.drawText(fitted, 0, fitted.length, area.left, area.top + meta.textSize, meta)
            }
            return
        }
        val text = layout(article, area.width().toInt(), unit)
        val more = text.height - offset > area.height() + 1f
        if (offset <= 0f && !more) {
            canvas.save()
            canvas.clipRect(area)
            canvas.translate(area.left, area.top)
            text.draw(canvas)
            canvas.restore()
            return
        }
        // Lines leaving or entering the card fade out instead of being cut in half.
        val layer = canvas.saveLayer(area, null)
        canvas.clipRect(area)
        canvas.save()
        canvas.translate(area.left, area.top - offset)
        text.draw(canvas)
        canvas.restore()
        val edge = minOf(unit * 0.08f, area.height() / 4f)
        if (offset > 0f) {
            fade.shader = LinearGradient(0f, area.top, 0f, area.top + edge, 0x00000000, 0xFF000000.toInt(), Shader.TileMode.CLAMP)
            canvas.drawRect(area.left, area.top, area.right, area.top + edge, fade)
        }
        if (more) {
            fade.shader = LinearGradient(0f, area.bottom - edge, 0f, area.bottom, 0xFF000000.toInt(), 0x00000000, Shader.TileMode.CLAMP)
            canvas.drawRect(area.left, area.bottom - edge, area.right, area.bottom, fade)
        }
        canvas.restoreToCount(layer)
    }

    private val fade = Paint().apply { xfermode = PorterDuffXfermode(PorterDuff.Mode.DST_IN) }
}
