package org.opencarproject.launcher.presentation.background

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.Log
import android.util.LruCache
import org.opencarproject.launcher.core.pure.ArtFile
import org.opencarproject.launcher.core.pure.ArtIndex
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.SceneArt
import org.opencarproject.launcher.core.pure.Season
import java.security.MessageDigest

/** Sky and foreground bitmaps for one wallpaper state (either may be missing). */
class SceneBitmaps(
    val sky: Bitmap?,
    val foreground: Bitmap?,
    val sceneId: String?,
    val moon: Bitmap? = null,
    val moonHalo: Bitmap? = null,
) {
    fun prepare(): PreparedArt? =
        PreparedArt(sky, foreground, moon, moonHalo).takeIf { sky != null || foreground != null || moon != null }
}

/**
 * Painted scenes packaged in assets/drivedeck (see scripts/build_runtime_wallpapers.py).
 * Every file is checked against the SHA-256 in index.json before decoding; a missing, unsafe
 * or modified file is skipped and the vector scene is drawn instead. Only the current images
 * are kept (small LRU by bytes), never the whole catalog.
 */
object SceneArtRepository {
    private const val ROOT = "drivedeck/"
    private const val TAG = "DriveDeck/Art"

    @Volatile private var index: ArtIndex? = null
    @Volatile private var indexLoaded = false
    private val cache = object : LruCache<String, Bitmap>(28 * 1024 * 1024) {
        override fun sizeOf(key: String, value: Bitmap) = value.byteCount
    }

    fun index(context: Context): ArtIndex? {
        if (!indexLoaded) {
            synchronized(this) {
                if (!indexLoaded) {
                    index = runCatching {
                        context.assets.open(ROOT + "index.json").use { it.readBytes().decodeToString() }
                    }.getOrNull()?.let(SceneArt::parse)
                    if (index == null) Log.w(TAG, "No usable index.json: vector scenes only")
                    indexLoaded = true
                }
            }
        }
        return index
    }

    fun hasArtwork(context: Context, sceneId: String): Boolean = index(context)?.scenes?.containsKey(sceneId) == true

    /** Blocking (call off the main thread). */
    fun load(context: Context, sceneId: String, season: Season, phase: DayPhase): SceneBitmaps {
        val index = index(context) ?: return SceneBitmaps(null, null, null)
        val foreground = SceneArt.foreground(index, sceneId, season)?.let { bitmap(context, it) }
        val sky = SceneArt.sky(index, phase)?.let { bitmap(context, it) }
        val moon = SceneArt.body(index, "moon")?.let { bitmap(context, it) }
        val halo = SceneArt.body(index, "moon_halo")?.let { bitmap(context, it) }
        return SceneBitmaps(sky, foreground, if (foreground != null) sceneId else null, moon, halo)
    }

    private fun bitmap(context: Context, art: ArtFile): Bitmap? {
        cache.get(art.file)?.let { return it }
        if (!SceneArt.isSafePath(art.file)) {
            Log.w(TAG, "Rejected path " + art.file)
            return null
        }
        val bytes = runCatching { context.assets.open(ROOT + art.file).use { it.readBytes() } }.getOrNull()
        if (bytes == null) {
            Log.w(TAG, "Missing " + art.file)
            return null
        }
        val digest = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        if (digest != art.sha256) {
            Log.w(TAG, "SHA-256 mismatch for " + art.file)
            return null
        }
        val options = BitmapFactory.Options().apply { inPreferredConfig = Bitmap.Config.ARGB_8888 }
        val decoded = runCatching { BitmapFactory.decodeByteArray(bytes, 0, bytes.size, options) }.getOrNull()
        if (decoded == null) {
            Log.w(TAG, "Cannot decode " + art.file)
            return null
        }
        cache.put(art.file, decoded)
        return decoded
    }
}
