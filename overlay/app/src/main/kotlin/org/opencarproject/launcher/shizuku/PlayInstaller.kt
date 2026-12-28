package org.opencarproject.launcher.shizuku

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import android.util.Log
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import rikka.shizuku.Shizuku
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.zip.ZipFile
import kotlin.coroutines.resume

/**
 * Android Auto lists apps from outside the Play Store only when the Play Store is recorded as
 * their installer (or with its "Unknown sources" developer option). Installing a new Drive Deck
 * APK from a file resets the installer, so Drive Deck disappears from the car menu.
 *
 * - [installUpdate]: the in-app update installs the new release through Shizuku with the Play
 *   Store as installer, in one step.
 * - [repairIfNeeded]: after an update from a file, the package-replaced receiver reinstalls the
 *   same APK that way (Shizuku running), at most once per build.
 *
 * Never from the settings screen by itself: the reinstall restarts Drive Deck, which looks like a
 * crash. The build is identified by its code (not the update time, which the reinstall itself
 * changes), so a system that does not keep the Play Store installer cannot loop.
 */
object PlayInstaller {
    private const val TAG = "DriveDeck/Install"
    private const val PLAY = "com.android.vending"
    private const val PREFS = "drivedeck_install"
    private const val LAST_ATTEMPT = "last_attempt_build"

    fun installer(context: Context): String? = runCatching {
        val pm = context.packageManager
        if (Build.VERSION.SDK_INT >= 30) {
            pm.getInstallSourceInfo(context.packageName).installingPackageName
        } else {
            @Suppress("DEPRECATION")
            pm.getInstallerPackageName(context.packageName)
        }
    }.getOrNull()

    fun isFromPlay(context: Context): Boolean = installer(context) == PLAY

    /** Reinstalls with the Play Store as installer if needed, Shizuku is ready and not yet tried for this build. */
    suspend fun repairIfNeeded(context: Context): Boolean {
        if (isFromPlay(context)) return false
        val build = withContext(Dispatchers.IO) { buildId(context) } ?: return false
        val prefs = prefs(context)
        if (prefs.getString(LAST_ATTEMPT, null) == build) return false
        if (ShizukuBridge.status() != ShizukuStatus.READY) {
            Log.i(TAG, "installer is " + installer(context) + ", Shizuku not ready: Android Auto may hide DriveDeck")
            return false
        }
        prefs.edit().putString(LAST_ATTEMPT, build).commit()
        val result = ShizukuBridge.run(context, ShizukuBridge.markInstalledFromPlayCommand(context.applicationInfo.sourceDir))
        Log.i(TAG, "reinstall with Play Store as installer: " + (if (result.ok) "scheduled" else "failed " + result.output.take(160)))
        return result.ok
    }

    /** Same for a reinstall of the same APK, different for a new build: version and code checksums. */
    private fun buildId(context: Context): String? = runCatching {
        val version = context.packageManager.getPackageInfo(context.packageName, 0).let {
            if (Build.VERSION.SDK_INT >= 28) it.longVersionCode else @Suppress("DEPRECATION") it.versionCode.toLong()
        }
        ZipFile(context.applicationInfo.sourceDir).use { zip ->
            val dex = zip.entries().asSequence().filter { it.name.startsWith("classes") && it.name.endsWith(".dex") }
                .sortedBy { it.name }.joinToString(",") { it.crc.toString(16) }
            "$version:$dex"
        }
    }.onFailure { Log.w(TAG, "buildId", it) }.getOrNull()

    /**
     * Update from a release APK in one step: downloaded by Drive Deck, installed by Shizuku with
     * the Play Store recorded as installer, so Android Auto keeps listing it (no "Unknown
     * sources", no extra app). Drive Deck restarts when the package is replaced.
     * Returns null when Shizuku is not ready or this path failed: the caller then uses Android's
     * own installer (Android Auto may hide Drive Deck afterwards).
     */
    suspend fun installUpdate(context: Context, apkUrl: String): Boolean? {
        if (ShizukuBridge.status() != ShizukuStatus.READY) return null
        val app = context.applicationContext
        val apk = withContext(Dispatchers.IO) {
            runCatching {
                // App-specific external storage: the Shizuku shell can read it, unlike the private cache.
                val dir = app.getExternalFilesDir("update") ?: error("no external files dir")
                dir.listFiles()?.forEach { it.delete() }
                val target = File(dir, "drive-deck-update.apk")
                val connection = (URL(apkUrl).openConnection() as HttpURLConnection).apply {
                    connectTimeout = 10_000
                    readTimeout = 60_000
                }
                connection.inputStream.use { input -> target.outputStream().use { input.copyTo(it) } }
                target
            }.onFailure { Log.w(TAG, "update download", it) }.getOrNull()
        } ?: return null
        val result = ShizukuBridge.run(app, ShizukuBridge.markInstalledFromPlayCommand(apk.absolutePath))
        Log.i(TAG, "update with Play Store as installer: " + (if (result.ok) "scheduled" else "failed " + result.output.take(160)))
        return if (result.ok) true else null
    }

    private fun prefs(context: Context) = context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    /** Waits (up to [timeoutMs]) for Shizuku to hand over its binder after the process started. */
    suspend fun awaitShizuku(timeoutMs: Long): Boolean {
        if (runCatching { Shizuku.pingBinder() }.getOrDefault(false)) return true
        return withTimeoutOrNull(timeoutMs) {
            suspendCancellableCoroutine { cont ->
                val listener = object : Shizuku.OnBinderReceivedListener {
                    override fun onBinderReceived() {
                        Shizuku.removeBinderReceivedListener(this)
                        if (cont.isActive) cont.resume(true)
                    }
                }
                Shizuku.addBinderReceivedListenerSticky(listener)
                cont.invokeOnCancellation { Shizuku.removeBinderReceivedListener(listener) }
            }
        } ?: false
    }
}

/** After every DriveDeck update: restore the Play Store installer so Android Auto keeps listing it. */
class PackageReplacedReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_MY_PACKAGE_REPLACED) return
        val app = context.applicationContext
        if (PlayInstaller.isFromPlay(app)) return
        val pending = goAsync()
        CoroutineScope(SupervisorJob() + Dispatchers.Main).launch {
            try {
                withTimeoutOrNull(45_000L) {
                    PlayInstaller.awaitShizuku(10_000L)
                    PlayInstaller.repairIfNeeded(app)
                }
            } finally {
                pending.finish()
            }
        }
    }
}
