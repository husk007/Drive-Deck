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
import java.util.zip.ZipFile
import kotlin.coroutines.resume

/**
 * Android Auto lists apps from outside the Play Store only when the Play Store is recorded as
 * their installer (or with its "Unknown sources" developer option). Installing a new DriveDeck
 * APK from a file resets the installer, so DriveDeck disappears from the car menu after every
 * update. Once the user has used "Show in Android Auto without Unknown sources", this repeats it
 * right after each update (through Shizuku), at most once per build.
 *
 * Never from the UI: the reinstall restarts DriveDeck, which looks like a crash. The build is
 * identified by its code (not the update time, which the reinstall itself changes), so a system
 * that does not keep the Play Store installer cannot loop into endless reinstalls.
 */
object PlayInstaller {
    private const val TAG = "DriveDeck/Install"
    private const val PLAY = "com.android.vending"
    private const val PREFS = "drivedeck_install"
    private const val WANTED = "play_installer_wanted"
    private const val LAST_ATTEMPT = "last_attempt_build"

    /** The user asked for the Play Store installer once: keep it after updates. */
    fun remember(context: Context) {
        prefs(context).edit().putBoolean(WANTED, true).apply()
    }

    fun isWanted(context: Context): Boolean = prefs(context).getBoolean(WANTED, false)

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

    /** Reinstalls with the Play Store as installer if wanted, needed, Shizuku is ready and not yet tried. */
    suspend fun repairIfNeeded(context: Context): Boolean {
        if (!isWanted(context) || isFromPlay(context)) return false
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
        if (!PlayInstaller.isWanted(app) || PlayInstaller.isFromPlay(app)) return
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
