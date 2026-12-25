package org.opencarproject.launcher.core.news

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NewsTest {
    private val long = "Mieszkańcy Żyrardowa mogą od poniedziałku korzystać z nowego parkingu przy dworcu. ".repeat(10).trim()

    @Test fun rssWithFullContentIsComplete() {
        val xml = """<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
            <channel><title>Żyrardów</title><item><title>Nowy parking &amp; dworzec</title>
            <link>https://www.zyrardow.pl/parking/</link><pubDate>Thu, 11 Dec 2026 08:30:00 +0000</pubDate>
            <description><![CDATA[<p>Krótko o parkingu [&#8230;]</p>]]></description>
            <content:encoded><![CDATA[<p>$long</p><p>Drugi akapit&nbsp;tekstu.</p><figure><img src="x.jpg"/><figcaption>Fot. UM</figcaption></figure>
            <p>The post <a href="#">Nowy parking</a> appeared first on Żyrardów.</p>]]></content:encoded></item></channel></rss>"""
        val item = NewsText.parseFeed(xml).single()
        assertEquals("Nowy parking & dworzec", item.title)
        assertEquals("https://www.zyrardow.pl/parking/", item.link)
        assertEquals(1_796_977_800_000L, item.publishedMs)
        assertEquals(listOf(long, "Drugi akapit tekstu."), item.paragraphs)
        assertTrue(NewsText.isComplete(item.paragraphs))
        assertTrue(item.fullText)
        // A short notice counts only when the feed says it is the full content.
        val notice = listOf("Obchody rozpoczną się o godz. 15.00 mszą św. w kościele. ".repeat(5))
        assertTrue(NewsText.isComplete(notice, fullText = true))
        assertFalse(NewsText.isComplete(notice))
    }

    @Test fun malformedFeedsStillParseAndTeasersAreNotComplete() {
        // Undefined entity, stray ampersand, escaped HTML, Atom link: all seen in real feeds.
        val xml = """<rss><channel><item><title>Remont &bdquo;ulicy&rdquo; & chodnika</title><link>https://radio.example.pl/a</link>
            <description>&lt;p&gt;Zajawka artykułu… czytaj więcej&lt;/p&gt;</description></item>
            <entry><title>Atom</title><link rel="alternate" href="https://example.pl/b"/><updated>2026-12-10T10:00:00+01:00</updated>
            <content type="html">&lt;p&gt;Treść&lt;/p&gt;</content></entry></channel></rss>"""
        val items = NewsText.parseFeed(xml)
        assertEquals(2, items.size)
        assertTrue(items[0].title.startsWith("Remont"))
        assertFalse(NewsText.isComplete(items[0].paragraphs))
        assertEquals("https://example.pl/b", items[1].link)
        assertNotNull(items[1].publishedMs)
    }

    @Test fun articlePageUsesJsonLdBody() {
        val body = long.replace("\"", "") + "\\nDrugi akapit z \\\"cudzysłowem\\\" i \\u0105."
        val html = """<html><head><script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"NewsArticle","headline":"x","articleBody":"$body"}]}</script></head>
            <body><p>Menu</p></body></html>"""
        val parts = NewsText.extractArticle(html)!!
        assertEquals(2, parts.size)
        assertEquals("Drugi akapit z \"cudzysłowem\" i ą.", parts[1])
    }

    @Test fun articlePagePicksTheMainTextNotTheComments() {
        val para = "<p>$long</p>"
        val html = """<html><body><nav><p>${"Nawigacja strony głównej i linki do działów. ".repeat(5)}</p></nav>
            <div class="layout content-with-sidebar"><article><h1>Tytuł</h1>$para<p>Zakończenie artykułu z ważną informacją dla kierowców.</p></article>
            <div class="comments"><p>${"Komentarz czytelnika, który nie jest częścią artykułu. ".repeat(3)}</p></div></div></body></html>"""
        val parts = NewsText.extractArticle(html)!!
        assertEquals(listOf(long, "Zakończenie artykułu z ważną informacją dla kierowców."), parts)
        assertNull(NewsText.extractArticle("<html><body><p>Za krótko.</p></body></html>"))
    }

    @Test fun htmlEscapedTwiceIsDecoded() {
        // RDC: real paragraphs mixed with HTML that was escaped once more.
        val html = "<p>Pierwszy akapit z prawdziwego HTML.</p>" +
            "<p>Dotyczy to głównie Warszawy -&amp;nbsp;nie ma go w innych miastach regionu.&amp;nbsp;&lt;/p&gt;</p>" +
            "&lt;h2&gt;&quot;Sytuacja jest do rozwiązania&quot;&lt;/h2&gt;&lt;p&gt;Ostatni akapit.&lt;/p&gt;"
        val parts = NewsText.paragraphs(html)
        assertEquals(
            listOf(
                "Pierwszy akapit z prawdziwego HTML.",
                "Dotyczy to głównie Warszawy - nie ma go w innych miastach regionu.",
                "\"Sytuacja jest do rozwiązania\"",
                "Ostatni akapit.",
            ),
            parts,
        )
    }

    @Test fun articlePageWithLineBreaksOnly() {
        val sentence = "Zespół nagrał płytę w domowym studiu i zagrał kilka koncertów w regionie. "
        val html = """<html><body><div class='menu'><a href='/'>Start</a></div>
            <div class='txt'><div class='inforel'><h4><a href='/x'>Powiązany artykuł o czymś innym</a></h4></div>
            ${sentence.repeat(5)}<br /> <br /> – Kosztowało to <b>mnóstwo</b> pracy – mówią muzycy.<br /> <br /> ${sentence.repeat(4)}</div>
            <div class='foot'>Radio, ul. Przykładowa 1</div></body></html>"""
        val parts = NewsText.extractArticle(html)!!
        assertEquals(3, parts.size)
        assertEquals("– Kosztowało to mnóstwo pracy – mówią muzycy.", parts[1])
        assertFalse(parts.any { "Powiązany" in it })
    }

    @Test fun scrollingFollowsTheLength() {
        val short = NewsTiming.plan(chars = 100, contentHeight = 200f, viewportHeight = 400f)
        assertEquals(0L, short.scrollMs)
        assertEquals(NewsTiming.MIN_SHOW_MS, short.totalMs)
        val medium = NewsTiming.plan(chars = 3_000, contentHeight = 1_200f, viewportHeight = 400f)
        val longer = NewsTiming.plan(chars = 6_000, contentHeight = 2_400f, viewportHeight = 400f)
        assertTrue(longer.scrollMs > medium.scrollMs * 2)
        // The whole article takes about its reading time.
        assertEquals(NewsTiming.readingMs(6_000).toDouble(), longer.totalMs.toDouble(), 6_000.0)
        assertEquals(0f, NewsTiming.offset(medium, 800f, medium.holdTopMs), 0f)
        assertEquals(400f, NewsTiming.offset(medium, 800f, medium.holdTopMs + medium.scrollMs / 2), 1f)
        assertEquals(800f, NewsTiming.offset(medium, 800f, medium.totalMs), 0f)
        assertTrue(NewsTiming.isScrolling(medium, medium.holdTopMs + 1))
        assertFalse(NewsTiming.isScrolling(medium, medium.totalMs))
    }

    @Test fun mixPutsLocalFirstInterleavesAndDropsOldAndDuplicates() {
        val now = 10 * 24 * 3_600_000L
        fun a(t: String, src: String, age: Long?) = NewsArticle(t, src, "https://$src/$t", age?.let { now - it }, listOf("x"))
        val local = listOf(a("L1", "town", 1000), a("L2", "town", 500), a("Old", "town", 5 * 24 * 3_600_000L))
        val radio = listOf(a("R1", "radio", 100), a("L1", "radio2", 2000))
        val mixed = NewsTiming.mix(listOf(local, radio), now)
        assertEquals(listOf("L2", "R1", "L1"), mixed.map { it.title })
    }

    @Test fun everySceneHasNewsAndLocalOnesComeFirst() {
        assertEquals("https://www.zyrardow.pl/feed/", NewsSources.forScene("ZYRARDOW").first().url)
        assertEquals("https://www.wiskitki.pl/feed/", NewsSources.forScene("WISKITKI").first().url)
        assertTrue(NewsSources.forScene("POLAND").isNotEmpty())
        org.opencarproject.launcher.core.pure.RegionResolver.ALL_SCENES.forEach { scene ->
            assertTrue(scene.id, NewsSources.forScene(scene.id).isNotEmpty())
        }
    }
}
