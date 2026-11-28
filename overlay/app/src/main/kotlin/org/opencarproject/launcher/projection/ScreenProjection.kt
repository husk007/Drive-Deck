package org.opencarproject.launcher.projection

import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.PixelFormat
import android.graphics.Point
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionConfig
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.provider.Settings
import android.util.Log
import android.view.Display
import android.view.Surface
import android.view.View
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.opencarproject.launcher.R

/**
 * Fallback for showing phone apps in the car **without Shizuku**: the phone screen is recorded
 * with MediaProjection (the user confirms on the phone) straight into the Android Auto surface.
 * The whole phone screen is mirrored, not one app; the phone must stay unlocked. A 1-pixel
 * overlay keeps the screen on, and taps reach the phone through [DriveDeckTouchService].
 *
 * Android 14+: the projection lives in a foreground service of type mediaProjection, and one
 * projection may create only one virtual display, so the display is kept and only its target
 * surface is switched ([attach]/[detach]) until the car session ends ([stop]).
 */
object ScreenProjection {
    private const val TAG = "DriveDeck/Projection"
    private val _projection = MutableStateFlow<MediaProjection?>(null)
    val projection: StateFlow<MediaProjection?> = _projection.asStateFlow()
    private var display: VirtualDisplay? = null
    private val main = Handler(Looper.getMainLooper())

    /** Overlay permission: keeps the screen on and lets DriveDeck open the consent and the app. */
    fun canDrawOverlays(context: Context) = Settings.canDrawOverlays(context)

    fun touchEnabled(context: Context): Boolean {
        val expected = ComponentName(context, DriveDeckTouchService::class.java).flattenToString()
        val enabled = Settings.Secure.getString(context.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES).orEmpty()
        return enabled.split(':').any { it.equals(expected, ignoreCase = true) }
    }

    /** Opens the system "record the screen?" question on the phone. */
    fun requestConsent(context: Context) {
        val intent = Intent(context, ProjectionConsentActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        runCatching { context.startActivity(intent) }.onFailure { Log.w(TAG, "cannot open consent", it) }
    }

    internal fun onGranted(projection: MediaProjection) {
        projection.registerCallback(object : MediaProjection.Callback() {
            override fun onStop() {
                Log.i(TAG, "projection stopped")
                display?.release()
                display = null
                _projection.value = null
            }
        }, main)
        _projection.value = projection
    }

    /** Mirrors the phone into [surface]; reuses the virtual display of the current projection. */
    fun attach(surface: Surface, width: Int, height: Int, dpi: Int): Boolean {
        val projection = _projection.value ?: return false
        return runCatching {
            val current = display
            if (current == null) {
                display = projection.createVirtualDisplay(
                    "DriveDeck-mirror", width, height, dpi,
                    DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, surface, null, main,
                )
            } else {
                current.resize(width, height, dpi)
                current.surface = surface
            }
            display != null
        }.onFailure { Log.w(TAG, "attach failed", it) }.getOrDefault(false)
    }

    /** Stops drawing into the car surface (the projection stays for the next app). */
    fun detach() {
        runCatching { display?.surface = null }
    }

    /** Ends the projection and its foreground service (car session over). */
    fun stop(context: Context) {
        display?.release()
        display = null
        _projection.value?.let { runCatching { it.stop() } }
        _projection.value = null
        context.stopService(Intent(context, ProjectionService::class.java))
    }

    /** Real size of the phone screen in its current rotation. */
    @Suppress("DEPRECATION")
    fun phoneSize(context: Context): Point {
        val display = context.getSystemService(DisplayManager::class.java).getDisplay(Display.DEFAULT_DISPLAY)
        return Point().also { display.getRealSize(it) }
    }
}

/** Transparent activity that only asks the system for screen-recording consent. */
class ProjectionConsentActivity : ComponentActivity() {
    private val consent = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val data = result.data
        if (result.resultCode == Activity.RESULT_OK && data != null) {
            val start = Intent(this, ProjectionService::class.java)
                .putExtra(ProjectionService.EXTRA_CODE, result.resultCode)
                .putExtra(ProjectionService.EXTRA_DATA, data)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(start) else startService(start)
        }
        finish()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val manager = getSystemService(MediaProjectionManager::class.java)
        // Whole default display: the car shows exactly what the phone shows.
        val intent = if (Build.VERSION.SDK_INT >= 34) {
            manager.createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay())
        } else {
            manager.createScreenCaptureIntent()
        }
        if (savedInstanceState == null) consent.launch(intent)
    }
}

/** Foreground service that owns the MediaProjection (required on Android 10+, enforced on 14+). */
class ProjectionService : Service() {
    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val manager = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            manager.createNotificationChannel(
                NotificationChannel(CHANNEL, getString(R.string.drivedeck_projection_channel), NotificationManager.IMPORTANCE_LOW),
            )
        }
        val notification: Notification = NotificationCompat.Builder(this, CHANNEL)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle(getString(R.string.drivedeck_projection_active))
            .setOngoing(true)
            .build()
        val type = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION else 0
        ServiceCompat.startForeground(this, NOTIFICATION_ID, notification, type)

        val code = intent?.getIntExtra(EXTRA_CODE, 0) ?: 0
        @Suppress("DEPRECATION")
        val data: Intent? = intent?.getParcelableExtra(EXTRA_DATA)
        val projection = data?.let {
            runCatching { getSystemService(MediaProjectionManager::class.java).getMediaProjection(code, it) }.getOrNull()
        }
        if (projection == null) {
            stopSelf()
        } else {
            ScreenProjection.onGranted(projection)
        }
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        KeepAwakeOverlay.hide(this)
        super.onDestroy()
    }

    companion object {
        const val EXTRA_CODE = "code"
        const val EXTRA_DATA = "data"
        private const val CHANNEL = "drivedeck_projection"
        private const val NOTIFICATION_ID = 4712
    }
}

/**
 * Invisible 1x1 overlay, present only while the phone screen is shown in the car: it keeps the
 * screen on (FLAG_KEEP_SCREEN_ON, no timeout or lock) and asks for landscape orientation (either
 * way up, also with auto-rotate off), so the mirror fills the wide car screen. Removing it gives
 * the phone back its normal sleep and rotation. Needs "display over other apps". The transparent
 * pixel sits in the camera cut-out (the screen shows nothing there) and follows it when the
 * phone rotates; without a cut-out it goes to the top-left corner.
 */
object KeepAwakeOverlay {
    private var view: View? = null
    private var params: WindowManager.LayoutParams? = null
    private var callbacks: android.content.ComponentCallbacks? = null

    fun show(context: Context) {
        if (view != null || !Settings.canDrawOverlays(context)) return
        val app = context.applicationContext
        val layout = WindowManager.LayoutParams(
            1, 1,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON or WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT,
        ).apply {
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            // Overlay windows may request an orientation; the system applies it while shown.
            screenOrientation = android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
            // Allowed to sit inside the cut-out area itself.
            if (Build.VERSION.SDK_INT >= 30) {
                layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
            } else if (Build.VERSION.SDK_INT >= 28) {
                layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
        }
        place(app, layout)
        val pixel = View(app).apply { alpha = 0f }
        runCatching { app.getSystemService(WindowManager::class.java).addView(pixel, layout) }
            .onSuccess {
                view = pixel
                params = layout
                val listener = object : android.content.ComponentCallbacks {
                    override fun onConfigurationChanged(newConfig: android.content.res.Configuration) = reposition(app)
                    @Deprecated("Deprecated in Java")
                    override fun onLowMemory() = Unit
                }
                app.registerComponentCallbacks(listener)
                callbacks = listener
            }
    }

    fun hide(context: Context) {
        val current = view ?: return
        val app = context.applicationContext
        runCatching { app.getSystemService(WindowManager::class.java).removeView(current) }
        callbacks?.let { app.unregisterComponentCallbacks(it) }
        callbacks = null
        view = null
        params = null
    }

    /** Rotation changed: the cut-out is now elsewhere. */
    private fun reposition(app: Context) {
        val current = view ?: return
        val layout = params ?: return
        place(app, layout)
        runCatching { app.getSystemService(WindowManager::class.java).updateViewLayout(current, layout) }
    }

    private fun place(app: Context, layout: WindowManager.LayoutParams) {
        val (x, y) = org.opencarproject.launcher.core.pure.MirrorMapping.hiddenPixelSpot(cutoutRects(app))
        layout.x = x
        layout.y = y
    }

    private fun cutoutRects(app: Context): List<IntArray> {
        val cutout = when {
            Build.VERSION.SDK_INT >= 30 ->
                app.getSystemService(WindowManager::class.java).maximumWindowMetrics.windowInsets.displayCutout
            Build.VERSION.SDK_INT >= 29 ->
                app.getSystemService(DisplayManager::class.java).getDisplay(Display.DEFAULT_DISPLAY)?.cutout
            else -> null
        } ?: return emptyList()
        return cutout.boundingRects.map { intArrayOf(it.left, it.top, it.right, it.bottom) }
    }
}
