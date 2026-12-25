package org.opencarproject.launcher.data.source

import android.content.Context
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import org.opencarproject.launcher.core.news.NewsArticle
import org.opencarproject.launcher.core.news.NewsFeed
import org.opencarproject.launcher.core.news.NewsSources
import org.opencarproject.launcher.core.news.NewsText
import org.opencarproject.launcher.core.news.NewsTiming
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.nio.charset.Charset

/**
 * Local news for the car screen: feeds for the shown place ([NewsSources]), complete texts only
 * ([NewsText]). Refreshed every 30 minutes and when the place changes; the last good list is
 * kept (also on disk) so a tunnel or a cold start without network still shows news.
 * Requests carry no location or identifiers: only the public feed and article URLs.
 */
object NewsRepository {
    enum class Status { IDLE, LOADING, READY, OFFLINE }

    private const val TAG = "DriveDeck/News"
    private const val REFRESH_MS = 30 * 60_000L
    private const val MIN_RETRY_MS = 3 * 60_000L
    private const val ITEMS_PER_FEED = 5
    private const val MAX_BYTES = 3_000_000

    private val _articles = MutableStateFlow<List<NewsArticle>>(emptyList())
    val articles: StateFlow<List<NewsArticle>> = _articles
    private val _status = MutableStateFlow(Status.IDLE)
    val status: StateFlow<Status> = _status

    private val lock = Mutex()
    private var feedsKey: String? = null
    private var lastAttemptMs = 0L
    private var lastAttemptKey: String? = null
    private var lastSuccessMs = 0L
    private var restored = false

    suspend fun refreshIfOld(context: Context, sceneId: String?) {
        val feeds = NewsSources.forScene(sceneId)
        val key = feeds.joinToString("|") { it.url }
        lock.withLock {
            if (!restored) {
                restored = true
                restore(context)?.let { (savedKey, list) -> if (_articles.value.isEmpty()) { _articles.value = list; feedsKey = savedKey; _status.value = Status.READY } }
            }
            val now = System.currentTimeMillis()
            val changed = key != feedsKey
            val due = now - lastSuccessMs >= REFRESH_MS
            // Retries of the same place are spaced out; a new place is fetched at once.
            if (!(changed || due) || (key == lastAttemptKey && now - lastAttemptMs < MIN_RETRY_MS)) return
            lastAttemptMs = now
            lastAttemptKey = key
            if (_articles.value.isEmpty()) _status.value = Status.LOADING
            val fresh = withContext(Dispatchers.IO) { load(feeds, now) }
            if (fresh.isNotEmpty()) {
                _articles.value = fresh
                feedsKey = key
                lastSuccessMs = now
                _status.value = Status.READY
                withContext(Dispatchers.IO) { save(context, key, fresh) }
            } else if (_articles.value.isEmpty()) {
                _status.value = Status.OFFLINE
            }
        }
    }

    /** All feeds at once (each one fetches its articles in turn), mixed local first. */
    private suspend fun load(feeds: List<NewsFeed>, now: Long): List<NewsArticle> = coroutineScope {
        val perFeed = feeds.map { feed ->
            async(Dispatchers.IO) {
                runCatching { articlesOf(feed) }
                    .onFailure { Log.w(TAG, "feed failed: " + feed.name + " (" + it.javaClass.simpleName + ")") }
                    .getOrDefault(emptyList())
            }
        }.awaitAll()
        NewsTiming.mix(perFeed, now)
    }

    private fun articlesOf(feed: NewsFeed): List<NewsArticle> {
        val items = NewsText.parseFeed(fetch(feed.url)).take(ITEMS_PER_FEED)
        return items.mapNotNull { item ->
            val text = if (NewsText.isComplete(item.paragraphs, item.fullText)) {
                item.paragraphs
            } else {
                // Teaser only: take the whole text from the article page, or skip the item.
                runCatching { NewsText.extractArticle(fetch(item.link)) }.getOrNull()
            }
            text?.let { NewsArticle(item.title, feed.name, item.link, item.publishedMs, dropRepeatedTitle(it, item.title)) }
        }
    }

    private fun dropRepeatedTitle(paragraphs: List<String>, title: String): List<String> =
        if (paragraphs.firstOrNull()?.equals(title, ignoreCase = true) == true) paragraphs.drop(1) else paragraphs

    private fun fetch(url: String, redirects: Int = 4): String {
        val connection = (URL(url).openConnection() as HttpURLConnection).apply {
            connectTimeout = 15_000
            readTimeout = 20_000
            instanceFollowRedirects = true
            setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android) DriveDeck news reader")
            setRequestProperty("Accept", "application/rss+xml, application/atom+xml, application/xml, text/xml, text/html;q=0.9, */*;q=0.5")
        }
        try {
            val code = connection.responseCode
            if (code in 300..399 && redirects > 0) {
                val next = connection.getHeaderField("Location") ?: error("redirect without location")
                return fetch(URL(URL(url), next).toString(), redirects - 1) // e.g. http -> https
            }
            if (code !in 200..299) error("HTTP $code")
            val bytes = connection.inputStream.use { input ->
                val out = java.io.ByteArrayOutputStream()
                val buffer = ByteArray(16_384)
                while (true) {
                    val n = input.read(buffer)
                    if (n < 0) break
                    out.write(buffer, 0, n)
                    if (out.size() > MAX_BYTES) error("too large")
                }
                out.toByteArray()
            }
            return String(bytes, charset(connection.contentType, bytes))
        } finally {
            connection.disconnect()
        }
    }

    /** Charset from the header, else from the XML/HTML declaration, else UTF-8. */
    private fun charset(contentType: String?, bytes: ByteArray): Charset {
        val head = String(bytes, 0, minOf(bytes.size, 1024), Charsets.ISO_8859_1)
        val name = Regex("charset=[\"']?([\\w-]+)", RegexOption.IGNORE_CASE).find(contentType.orEmpty())?.groupValues?.get(1)
            ?: Regex("encoding=[\"']([\\w-]+)", RegexOption.IGNORE_CASE).find(head)?.groupValues?.get(1)
            ?: Regex("<meta[^>]+charset=[\"']?([\\w-]+)", RegexOption.IGNORE_CASE).find(head)?.groupValues?.get(1)
        return runCatching { Charset.forName(name ?: "UTF-8") }.getOrDefault(Charsets.UTF_8)
    }

    private fun cache(context: Context) = File(context.applicationContext.cacheDir, "drivedeck_news_v2.json")

    private fun save(context: Context, key: String, list: List<NewsArticle>) = runCatching {
        val array = JSONArray()
        list.forEach { a ->
            array.put(JSONObject().put("title", a.title).put("source", a.source).put("link", a.link)
                .put("published", a.publishedMs ?: -1L).put("paragraphs", JSONArray(a.paragraphs)))
        }
        cache(context).writeText(JSONObject().put("feeds", key).put("articles", array).toString())
    }

    private fun restore(context: Context): Pair<String, List<NewsArticle>>? = runCatching {
        val root = JSONObject(cache(context).readText())
        val array = root.getJSONArray("articles")
        root.getString("feeds") to (0 until array.length()).map { i ->
            val o = array.getJSONObject(i)
            val p = o.getJSONArray("paragraphs")
            NewsArticle(o.getString("title"), o.getString("source"), o.getString("link"),
                o.getLong("published").takeIf { it >= 0 }, (0 until p.length()).map { p.getString(it) })
        }
    }.getOrNull()
}
