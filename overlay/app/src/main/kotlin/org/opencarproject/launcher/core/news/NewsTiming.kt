package org.opencarproject.launcher.core.news

/** How long an article stays still at the top, scrolls, and stays at the end (milliseconds). */
data class ScrollPlan(val holdTopMs: Long, val scrollMs: Long, val holdEndMs: Long) {
    val totalMs: Long get() = holdTopMs + scrollMs + holdEndMs
}

/**
 * Scrolling paced by the length of the article: the text moves at a calm reading speed, so a
 * long article scrolls longer, a short one that fits the card just stays for its reading time.
 */
object NewsTiming {
    /** Calm reading pace (characters per second). */
    const val CHARS_PER_SECOND = 15.0
    const val HOLD_TOP_MS = 5_000L
    const val MIN_HOLD_END_MS = 4_000L
    const val MIN_SHOW_MS = 10_000L

    fun readingMs(chars: Int): Long = (chars.coerceAtLeast(0) / CHARS_PER_SECOND * 1000.0).toLong()

    fun plan(chars: Int, contentHeight: Float, viewportHeight: Float): ScrollPlan {
        val read = readingMs(chars)
        if (contentHeight <= viewportHeight || contentHeight <= 0f || viewportHeight <= 0f) {
            return ScrollPlan(maxOf(MIN_SHOW_MS, read), 0L, 0L)
        }
        val distance = contentHeight - viewportHeight
        // The text below the first screen passes at reading speed; the first screen is read
        // during the opening hold (at least [HOLD_TOP_MS]), the last one during the final hold.
        val scroll = (read * (distance / contentHeight)).toLong().coerceAtLeast(2_000L)
        val screen = (read * (viewportHeight / contentHeight)).toLong()
        return ScrollPlan(maxOf(HOLD_TOP_MS, screen / 2), scroll, maxOf(MIN_HOLD_END_MS, screen / 2))
    }

    /** Scroll offset in pixels after [elapsedMs] (0 at the top, [distance] at the end). */
    fun offset(plan: ScrollPlan, distance: Float, elapsedMs: Long): Float {
        if (distance <= 0f || plan.scrollMs <= 0L) return 0f
        val t = elapsedMs - plan.holdTopMs
        return when {
            t <= 0L -> 0f
            t >= plan.scrollMs -> distance
            else -> distance * t / plan.scrollMs
        }
    }

    /** Whether the text is moving at [elapsedMs] (frames are needed only then). */
    fun isScrolling(plan: ScrollPlan, elapsedMs: Long): Boolean =
        plan.scrollMs > 0L && elapsedMs > plan.holdTopMs && elapsedMs < plan.holdTopMs + plan.scrollMs

    /**
     * Interleaves the feeds (local first) newest first, drops duplicates and articles older than
     * [maxAgeMs] (undated ones are kept), at most [max].
     */
    fun mix(perFeed: List<List<NewsArticle>>, nowMs: Long, max: Int = 12, maxAgeMs: Long = 3 * 24 * 3_600_000L): List<NewsArticle> {
        val queues = perFeed.map { feed ->
            feed.filter { a -> a.publishedMs == null || nowMs - a.publishedMs <= maxAgeMs }
                .sortedByDescending { it.publishedMs ?: 0L }
                .toMutableList()
        }
        val out = mutableListOf<NewsArticle>()
        val seen = HashSet<String>()
        while (out.size < max && queues.any { it.isNotEmpty() }) {
            for (q in queues) {
                val next = q.removeFirstOrNull() ?: continue
                val key = next.title.lowercase().replace(Regex("\\W+"), "")
                if (seen.add(next.link) && seen.add(key)) out += next
                if (out.size >= max) break
            }
        }
        return out
    }
}
