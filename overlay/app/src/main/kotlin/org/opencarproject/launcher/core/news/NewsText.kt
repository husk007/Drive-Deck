package org.opencarproject.launcher.core.news

import org.jsoup.Jsoup
import org.jsoup.nodes.Element
import org.jsoup.parser.Parser
import java.time.OffsetDateTime
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale

/** One entry of a feed, before the full text is known. */
/** [fullText]: the text came from the feed's full-content field (`content:encoded`, Atom `content`). */
data class FeedItem(val title: String, val link: String, val publishedMs: Long?, val paragraphs: List<String>, val fullText: Boolean = false)

/** A complete article ready to show: title, source, time and the whole text in paragraphs. */
data class NewsArticle(
    val title: String,
    val source: String,
    val link: String,
    val publishedMs: Long?,
    val paragraphs: List<String>,
) {
    val length: Int get() = title.length + paragraphs.sumOf { it.length }
}

/**
 * Feed and article parsing with jsoup. Real-world feeds are often not valid XML (HTML entities,
 * stray ampersands, undeclared prefixes), so the lenient XML parser is used and every field is
 * read defensively. Only complete texts are accepted: a teaser is replaced by the text extracted
 * from the article page, or dropped.
 */
object NewsText {
    /** Below this the text counts as a teaser, not an article. */
    const val MIN_ARTICLE_CHARS = 500

    /** A short notice is still complete when the feed marks it as the full content. */
    const val MIN_FULL_TEXT_CHARS = 200

    private val TEASER_ENDINGS = listOf("[…]", "[...]", "…", "...", "czytaj więcej", "czytaj dalej", "więcej »", "continue reading", "read more")

    fun parseFeed(xml: String): List<FeedItem> {
        val doc = Jsoup.parse(xml, "", Parser.xmlParser())
        return doc.select("item, entry").mapNotNull { item ->
            val title = clean(child(item, "title")?.let { Jsoup.parse(it.text()).text() }.orEmpty())
            val link = link(item) ?: return@mapNotNull null
            val (tag, html) = listOf("content:encoded", "content", "description", "summary")
                .firstNotNullOfOrNull { tag -> child(item, tag)?.let { raw(it) }?.takeIf { it.isNotBlank() }?.let { tag to it } }
                ?: ("" to "")
            val date = listOf("pubDate", "published", "updated", "dc:date")
                .firstNotNullOfOrNull { tag -> child(item, tag)?.text()?.let(::parseDate) }
            if (title.isBlank()) null else FeedItem(title, link, date, paragraphs(html), fullText = tag == "content:encoded" || tag == "content")
        }
    }

    private fun child(item: Element, tag: String): Element? = item.children().firstOrNull { it.tagName().equals(tag, ignoreCase = true) }

    /** Element content as HTML: CDATA and escaped HTML are text nodes; inline XHTML is markup. */
    private fun raw(e: Element): String = if (e.children().isEmpty()) e.wholeText() else e.html()

    private fun link(item: Element): String? {
        val links = item.children().filter { it.tagName().equals("link", ignoreCase = true) }
        val atom = links.firstOrNull { it.attr("rel").let { r -> r.isBlank() || r == "alternate" } && it.hasAttr("href") }
        val url = atom?.attr("href") ?: links.firstOrNull()?.text()
            ?: child(item, "guid")?.text()?.takeIf { it.startsWith("http") }
        return url?.trim()?.takeIf { it.startsWith("http://") || it.startsWith("https://") }
    }

    fun parseDate(text: String): Long? {
        // Some feeds give a wrong weekday ("Thu, 11 Dec 2026" is a Friday): the date itself counts.
        val t = text.trim().replace(Regex("^[A-Za-z]{3},\\s*"), "")
        return runCatching { ZonedDateTime.parse(t, DateTimeFormatter.ofPattern("d MMM yyyy HH:mm:ss Z", Locale.ENGLISH)).toInstant().toEpochMilli() }.getOrNull()
            ?: runCatching { ZonedDateTime.parse(t, DateTimeFormatter.ofPattern("d MMM yyyy HH:mm:ss zzz", Locale.ENGLISH)).toInstant().toEpochMilli() }.getOrNull()
            ?: runCatching { ZonedDateTime.parse(t, DateTimeFormatter.ofPattern("d MMM yyyy HH:mm Z", Locale.ENGLISH)).toInstant().toEpochMilli() }.getOrNull()
            ?: runCatching { ZonedDateTime.parse(t, DateTimeFormatter.RFC_1123_DATE_TIME).toInstant().toEpochMilli() }.getOrNull()
            ?: runCatching { ZonedDateTime.parse(t, DateTimeFormatter.ofPattern("EEE, d MMM yyyy HH:mm:ss Z", Locale.ENGLISH)).toInstant().toEpochMilli() }.getOrNull()
            ?: runCatching { OffsetDateTime.parse(t).toInstant().toEpochMilli() }.getOrNull()
            ?: runCatching { ZonedDateTime.parse(t).toInstant().toEpochMilli() }.getOrNull()
    }

    /** Readable paragraphs of an HTML fragment (blocks and line breaks kept, markup dropped). */
    fun paragraphs(html: String): List<String> {
        if (html.isBlank()) return emptyList()
        var body = Jsoup.parseBodyFragment(html).body()
        // Some feeds escape their HTML twice (RDC): tags and &nbsp; arrive as text. Decode again
        // and keep every line, since real and once-escaped paragraphs can be mixed.
        var decoded = false
        repeat(2) {
            if (MARKUP.findAll(body.wholeText()).take(2).count() < 2) return@repeat
            body.select(BLOCK_SELECTOR + ", br").forEach { it.after("\n") }
            body = Jsoup.parseBodyFragment(body.wholeText()).body()
            decoded = true
        }
        if (decoded) return lines(body)
        body.select("script, style, iframe, figure, figcaption, img, video, audio, form, button, .sharedaddy, .wp-block-embed").remove()
        val blocks = body.select("p, h1, h2, h3, h4, h5, h6, li, blockquote").filter { b -> b.parents().none { it.tagName() in BLOCKS } }
        val texts = if (blocks.isNotEmpty()) blocks.map { it.text() } else {
            body.select("br").forEach { it.after("\n") }
            body.wholeText().split('\n')
        }
        return tidy(texts)
    }

    private val BLOCKS = setOf("p", "li", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6")
    private const val BLOCK_SELECTOR = "p, li, blockquote, h1, h2, h3, h4, h5, h6, div, ul, ol"

    /** Markup or entities left in what should be plain text. */
    private val MARKUP = Regex(
        "</?(p|h[1-6]|br|div|span|strong|em|b|i|a|li|ul|ol|blockquote|figure|img)\\b[^>]*>|&(nbsp|amp|quot|lt|gt|#\\d+|#x[0-9a-fA-F]+);",
        RegexOption.IGNORE_CASE,
    )

    /** Every block and line break of [body] as its own paragraph. */
    private fun lines(body: Element): List<String> {
        body.select("script, style, iframe, figure, figcaption, img, video, audio, form, button").remove()
        body.select(BLOCK_SELECTOR + ", br").forEach { it.after("\n") }
        return tidy(body.wholeText().split('\n'))
    }

    private fun tidy(texts: List<String>): List<String> {
        val seen = HashSet<String>()
        return texts.map(::clean).filter { it.length >= 2 && seen.add(it) && !isBoilerplate(it) }
    }

    private fun clean(text: String): String = text.replace(' ', ' ').replace(Regex("\\s+"), " ").trim()

    private fun isBoilerplate(p: String): Boolean {
        val l = p.lowercase()
        return l.startsWith("the post ") || l.startsWith("wpis ") && l.contains(" pojawił się ") ||
            l.contains("cookie") || l.startsWith("udostępnij") || l.startsWith("czytaj także") || l.startsWith("zobacz też") ||
            l.startsWith("czytaj też") || l == "reklama"
    }

    /** Whether the feed already carries the whole article (not a teaser). */
    fun isComplete(paragraphs: List<String>, fullText: Boolean = false): Boolean {
        val total = paragraphs.sumOf { it.length }
        if (total < (if (fullText) MIN_FULL_TEXT_CHARS else MIN_ARTICLE_CHARS)) return false
        val last = paragraphs.last().lowercase().trimEnd()
        return TEASER_ENDINGS.none { last.endsWith(it) }
    }

    /**
     * The article text of a web page: schema.org articleBody when present, otherwise the
     * container holding most paragraph text (a small readability). `null` if nothing complete.
     */
    fun extractArticle(html: String): List<String>? {
        val doc = Jsoup.parse(html)
        jsonLdBody(doc)?.let { body ->
            val parts = if (Regex("<(p|br|div)\\b", RegexOption.IGNORE_CASE).containsMatchIn(body)) paragraphs(body)
            else tidy(Parser.unescapeEntities(body, false).split('\n'))
            if (parts.sumOf { it.length } >= MIN_ARTICLE_CHARS) return parts
        }
        // Whole class tokens only: a container named e.g. "content-with-sidebar" must survive.
        val noise = "(?i)(^|\\s)(comments?|comment-list|share|sharing|social|related|related-posts|newsletter|cookie-notice|sidebar)(\\s|$)"
        doc.select("script, style, noscript, nav, header, footer, aside, form, figure, iframe, button, [class~=$noise], [id~=$noise]").remove()
        val scores = HashMap<Element, Int>()
        for (p in doc.select("p")) {
            val len = p.text().length
            if (len < 40) continue
            p.parent()?.let { scores[it] = (scores[it] ?: 0) + len }
            p.parent()?.parent()?.let { scores[it] = (scores[it] ?: 0) + len / 2 }
        }
        val best = scores.maxByOrNull { it.value }?.key
        val parts = best?.let { el ->
            tidy(el.select("p, h2, h3, h4, li, blockquote").filter { b -> b.parents().none { it.tagName() in BLOCKS } }.map { it.text() })
                .filter { it.length >= 25 || it.endsWith(":") }
        }
        if (parts != null && parts.sumOf { it.length } >= MIN_ARTICLE_CHARS) return parts
        return brText(doc)
    }

    /**
     * Pages that write the article as plain text with `<br>` (no paragraphs): the element with
     * the most text of its own, without nested boxes (related links, galleries).
     */
    private fun brText(doc: org.jsoup.nodes.Document): List<String>? {
        val best = doc.body().select("div, article, section, td").maxByOrNull { it.ownText().length } ?: return null
        if (best.ownText().length < MIN_ARTICLE_CHARS / 2) return null
        val copy = best.clone()
        copy.children().filter { it.tagName() !in INLINE }.forEach { it.remove() }
        copy.select("br").forEach { it.after("\n") }
        val parts = tidy(copy.wholeText().split('\n')).filter { it.length >= 25 || it.endsWith(":") }
        return parts.takeIf { it.sumOf { p -> p.length } >= MIN_ARTICLE_CHARS }
    }

    private val INLINE = setOf("a", "b", "strong", "i", "em", "u", "span", "br", "sup", "sub", "small", "mark", "q", "abbr", "time")

    /** First schema.org articleBody string in the page's JSON-LD (read without a JSON library). */
    private fun jsonLdBody(doc: org.jsoup.nodes.Document): String? {
        for (script in doc.select("script[type=application/ld+json]")) {
            val json = script.data()
            for (m in Regex("\"articleBody\"\\s*:\\s*\"").findAll(json)) {
                val body = jsonString(json, m.range.last + 1) ?: continue
                if (body.length >= MIN_ARTICLE_CHARS) return body
            }
        }
        return null
    }

    /** Decodes a JSON string literal whose content starts at [start] (just after the quote). */
    internal fun jsonString(json: String, start: Int): String? {
        val out = StringBuilder()
        var i = start
        while (i < json.length) {
            val c = json[i]
            when {
                c == '"' -> return out.toString()
                c == '\\' && i + 1 < json.length -> {
                    when (val e = json[i + 1]) {
                        'n' -> out.append('\n')
                        'r' -> Unit
                        't' -> out.append(' ')
                        'u' -> {
                            if (i + 5 >= json.length) return null
                            out.append(json.substring(i + 2, i + 6).toIntOrNull(16)?.toChar() ?: return null)
                            i += 4
                        }
                        else -> out.append(e)
                    }
                    i += 2
                    continue
                }
                else -> out.append(c)
            }
            i++
        }
        return null
    }
}
