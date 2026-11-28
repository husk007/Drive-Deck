package org.opencarproject.launcher.core.pure

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** One packaged image (path inside assets/drivedeck/, SHA-256 of its bytes). */
@Serializable
data class ArtFile(
    val file: String,
    val sha256: String,
    /** Highest visible row of a foreground as a fraction of its height (0 = top). */
    val top: Double = 0.0,
    @SerialName("source_status") val sourceStatus: String = "",
)

/** assets/drivedeck/index.json, written by scripts/build_runtime_wallpapers.py. */
@Serializable
data class ArtIndex(
    val schema: Int,
    val canvas: List<Int> = listOf(1672, 941),
    val skies: Map<String, ArtFile> = emptyMap(),
    /** Celestial textures: "moon" (full neutral disc), "moon_halo". */
    val bodies: Map<String, ArtFile> = emptyMap(),
    /** Scene ID -> variant ("default", "spring", "summer", "autumn", "winter") -> file. */
    val scenes: Map<String, Map<String, ArtFile>> = emptyMap(),
)

/** Placement of a bitmap on the viewport (pixels). */
data class Placement(val left: Float, val top: Float, val width: Float, val height: Float)

/** Multiplicative RGB factors and saturation applied to the foreground for light and weather. */
data class Tint(val r: Float, val g: Float, val b: Float, val saturation: Float)

object SceneArt {
    const val SUPPORTED_SCHEMA = 1
    private val json = Json { ignoreUnknownKeys = true }

    /** `null` for malformed or incompatible data: the app then uses the vector scenes. */
    fun parse(text: String): ArtIndex? =
        runCatching { json.decodeFromString(ArtIndex.serializer(), text) }.getOrNull()
            ?.takeIf { it.schema == SUPPORTED_SCHEMA }

    fun foreground(index: ArtIndex, sceneId: String, season: Season): ArtFile? {
        val variants = index.scenes[sceneId] ?: return null
        return variants[season.name.lowercase()] ?: variants["default"]
    }

    fun sky(index: ArtIndex, phase: DayPhase): ArtFile? = index.skies[phase.name.lowercase()]

    fun body(index: ArtIndex, key: String): ArtFile? = index.bodies[key]

    /** Path stays inside assets/drivedeck/: no absolute paths, no "..", only expected types. */
    fun isSafePath(file: String): Boolean =
        file.isNotBlank() && !file.startsWith("/") && !file.contains("..") && !file.contains('\\') &&
            (file.endsWith(".webp") || file.endsWith(".png"))

    /**
     * Cover the viewport keeping the aspect ratio. Anchored at the bottom: the foreground's ground
     * stays on screen and any crop removes sky first. Centered horizontally.
     */
    fun coverBottom(srcW: Int, srcH: Int, dstW: Float, dstH: Float): Placement {
        if (srcW <= 0 || srcH <= 0 || dstW <= 0f || dstH <= 0f) return Placement(0f, 0f, dstW, dstH)
        val scale = maxOf(dstW / srcW, dstH / srcH)
        val w = srcW * scale
        val h = srcH * scale
        return Placement((dstW - w) / 2f, dstH - h, w, h)
    }

    /** Cover the viewport, centered (used for skies). */
    fun coverCenter(srcW: Int, srcH: Int, dstW: Float, dstH: Float): Placement {
        val p = coverBottom(srcW, srcH, dstW, dstH)
        return p.copy(top = (dstH - p.height) / 2f)
    }

    /** Daylight and weather grade for a daylight-painted foreground (no lamp masks yet). */
    fun tint(phase: DayPhase, sky: SkyCondition): Tint {
        val light = when (phase) {
            DayPhase.DAY -> Tint(1f, 1f, 1f, 1f)
            DayPhase.DAWN -> Tint(0.92f, 0.82f, 0.84f, 0.9f)
            DayPhase.DUSK -> Tint(0.88f, 0.74f, 0.72f, 0.85f)
            DayPhase.NIGHT -> Tint(0.42f, 0.46f, 0.62f, 0.6f)
        }
        val (dim, sat) = when (sky) {
            SkyCondition.CLEAR, SkyCondition.UNKNOWN -> 1f to 1f
            SkyCondition.PARTLY_CLOUDY -> 0.96f to 0.95f
            SkyCondition.CLOUDY, SkyCondition.SNOW -> 0.86f to 0.8f
            SkyCondition.FOG -> 0.9f to 0.7f
            SkyCondition.DRIZZLE, SkyCondition.RAIN -> 0.8f to 0.8f
            SkyCondition.STORM -> 0.66f to 0.75f
        }
        return Tint(light.r * dim, light.g * dim, light.b * dim, light.saturation * sat)
    }

    /** 4x5 row-major color matrix (Android/Compose layout) for [tint]. */
    fun colorMatrix(tint: Tint): FloatArray {
        // Saturation matrix with Rec. 709 luma weights, then per-channel scale.
        val s = tint.saturation
        val lr = 0.2126f * (1 - s)
        val lg = 0.7152f * (1 - s)
        val lb = 0.0722f * (1 - s)
        val rows = arrayOf(
            floatArrayOf(lr + s, lg, lb),
            floatArrayOf(lr, lg + s, lb),
            floatArrayOf(lr, lg, lb + s),
        )
        val scale = floatArrayOf(tint.r, tint.g, tint.b)
        val m = FloatArray(20)
        for (row in 0..2) {
            for (col in 0..2) m[row * 5 + col] = rows[row][col] * scale[row]
        }
        m[18] = 1f
        return m
    }
}

/** Two consecutive equal observations are needed to switch scenes (no flicker at borders). */
class SceneStabilizer(private val needed: Int = 2) {
    var current: RegionalScene? = null
        private set
    private var pending: RegionalScene? = null
    private var count = 0

    fun offer(next: RegionalScene): RegionalScene {
        val now = current
        if (now == null || next == now) {
            current = next
            pending = null
            count = 0
        } else {
            count = if (next == pending) count + 1 else 1
            pending = next
            if (count >= needed) {
                current = next
                pending = null
                count = 0
            }
        }
        return current!!
    }
}
