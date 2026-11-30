package org.opencarproject.launcher.car

import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.hardware.HardwareBuffer
import android.media.ImageReader
import android.os.Build
import android.os.Handler
import android.os.HandlerThread
import android.util.Log
import android.view.Surface

/**
 * Frames of a virtual display (Shizuku app display or MediaProjection mirror) are rendered into
 * this pipe's own [inputSurface] and copied onto the Android Auto surface by DriveDeck itself.
 * The car surface therefore always has exactly one producer (DriveDeck): a BufferQueue accepts
 * only one connected producer, and DriveDeck has already drawn its dashboard there.
 */
class MirrorPipe(
    private val dest: android.graphics.Rect,
    private val target: Surface,
    /** Drawn over each frame, e.g. DriveDeck's button rail on the left. */
    private val decorate: ((android.graphics.Canvas) -> Unit)? = null,
) {
    private val width = dest.width()
    private val height = dest.height()
    private val thread = HandlerThread("DriveDeck-mirror").apply { start() }
    private val handler = Handler(thread.looper)
    private val reader: ImageReader = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
        ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 3, HardwareBuffer.USAGE_GPU_SAMPLED_IMAGE)
    } else {
        ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 3)
    }
    @Volatile private var closed = false
    private var softwareBitmap: Bitmap? = null

    /** Surface to hand to the virtual display. */
    val inputSurface: Surface get() = reader.surface

    init {
        reader.setOnImageAvailableListener({ copyLatest() }, handler)
    }

    private fun copyLatest() {
        if (closed) return
        val image = runCatching { reader.acquireLatestImage() }.getOrNull() ?: return
        try {
            if (!target.isValid) return
            val bitmap = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                image.hardwareBuffer?.let { buffer ->
                    try { Bitmap.wrapHardwareBuffer(buffer, null) } finally { buffer.close() }
                }
            } else {
                softwareCopy(image)
            } ?: return
            val canvas = runCatching { target.lockHardwareCanvas() }.getOrNull() ?: return
            try {
                // The app goes into [dest]; the rest (under the host's buttons) stays black.
                canvas.drawColor(android.graphics.Color.BLACK)
                canvas.drawBitmap(bitmap, android.graphics.Rect(0, 0, width, height), dest, null)
                decorate?.invoke(canvas)
            } finally {
                runCatching { target.unlockCanvasAndPost(canvas) }
            }
        } catch (t: Throwable) {
            Log.w("DriveDeck/Mirror", "frame copy failed", t)
        } finally {
            image.close()
        }
    }

    /** Android 8–9: copy RGBA rows into a reusable software bitmap. */
    private fun softwareCopy(image: android.media.Image): Bitmap? {
        val plane = image.planes.firstOrNull() ?: return null
        val rowPixels = plane.rowStride / plane.pixelStride
        val bitmap = softwareBitmap?.takeIf { it.width == rowPixels && it.height == height }
            ?: Bitmap.createBitmap(rowPixels, height, Bitmap.Config.ARGB_8888).also { softwareBitmap = it }
        bitmap.copyPixelsFromBuffer(plane.buffer.rewind())
        return bitmap
    }

    /** Stops copying; returns once the last frame is done, so the dashboard can draw again. */
    fun close() {
        closed = true
        val done = java.util.concurrent.CountDownLatch(1)
        handler.post {
            runCatching { reader.close() }
            thread.quitSafely()
            done.countDown()
        }
        runCatching { done.await(500, java.util.concurrent.TimeUnit.MILLISECONDS) }
    }
}
