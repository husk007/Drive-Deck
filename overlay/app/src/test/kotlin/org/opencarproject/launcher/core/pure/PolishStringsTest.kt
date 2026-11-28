package org.opencarproject.launcher.core.pure

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.w3c.dom.Element
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

/** Polish must cover every translatable string of the app with the same format arguments. */
class PolishStringsTest {
    private val res = listOf("src/main/res", "app/src/main/res").map(::File).firstOrNull { it.isDirectory }

    private data class Entry(val name: String, val text: String)

    private fun entries(dir: String): List<Entry> {
        val folder = File(res, dir)
        val files = folder.listFiles { f -> f.name.startsWith("strings") && f.name.endsWith(".xml") }.orEmpty()
        return files.flatMap { file ->
            val doc = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(file)
            val root = doc.documentElement
            (0 until root.childNodes.length).mapNotNull { root.childNodes.item(it) as? Element }
                .filter { it.getAttribute("translatable") != "false" }
                .map { Entry(it.tagName + ":" + it.getAttribute("name"), it.textContent) }
        }
    }

    private fun args(text: String) = Regex("%(\\d+\\$)?[sdf]").findAll(text).map { it.value }.sorted().toList()

    @Test fun everyStringIsTranslatedWithTheSameArguments() {
        if (res == null) return
        val english = entries("values").associateBy { it.name }
        val polish = entries("values-pl").associateBy { it.name }
        val missing = english.keys - polish.keys
        assertTrue("Missing in values-pl: $missing", missing.isEmpty())
        english.forEach { (name, en) ->
            if (name.startsWith("string:")) assertEquals(name, args(en.text), args(polish.getValue(name).text))
        }
    }
}
