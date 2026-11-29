package org.opencarproject.launcher.shizuku

import android.content.ComponentName
import android.content.Context
import android.content.ServiceConnection
import android.content.pm.PackageManager
import android.os.IBinder
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import rikka.shizuku.Shizuku
import kotlin.coroutines.resume

/** Shizuku state as the UI needs it. */
enum class ShizukuStatus { NOT_RUNNING, TOO_OLD, NO_PERMISSION, READY }

/** Result of one shell command: exit code and output. */
data class ShellResult(val exitCode: Int, val output: String) {
    val ok: Boolean get() = exitCode == 0

    companion object {
        fun parse(raw: String?): ShellResult {
            if (raw == null) return ShellResult(-1, "")
            val firstLine = raw.substringBefore('\n')
            val code = firstLine.removePrefix("exit=").toIntOrNull() ?: -1
            return ShellResult(code, raw.substringAfter('\n', ""))
        }
    }
}

/**
 * Connection to Shizuku (https://shizuku.rikka.app): lets DriveDeck do what `adb shell` can
 * without a computer or root. Used for: running chosen apps on the Android Auto screen, granting
 * DriveDeck's own permissions, optional install-source change. Everything is user-initiated.
 */
object ShizukuBridge {
    private const val TAG = "DriveDeck/Shizuku"
    private const val REQUEST_CODE = 4711
    // Bump whenever ShellUserService changes, so Shizuku restarts it with the new code.
    private const val SERVICE_VERSION = 2

    @Volatile private var shell: IDriveDeckShell? = null

    fun status(): ShizukuStatus = try {
        when {
            !Shizuku.pingBinder() -> ShizukuStatus.NOT_RUNNING
            Shizuku.isPreV11() || Shizuku.getVersion() < 13 -> ShizukuStatus.TOO_OLD
            Shizuku.checkSelfPermission() == PackageManager.PERMISSION_GRANTED -> ShizukuStatus.READY
            else -> ShizukuStatus.NO_PERMISSION
        }
    } catch (t: Throwable) {
        ShizukuStatus.NOT_RUNNING
    }

    fun requestPermission() {
        runCatching { Shizuku.requestPermission(REQUEST_CODE) }.onFailure { Log.w(TAG, "requestPermission", it) }
    }

    fun isShizukuInstalled(context: Context): Boolean =
        listOf("moe.shizuku.privileged.api", "rikka.shizuku.manager").any {
            runCatching { context.packageManager.getPackageInfo(it, 0) }.isSuccess
        }

    /** The shell service, bound on demand; `null` if Shizuku is not ready or binding timed out. */
    suspend fun shell(context: Context): IDriveDeckShell? {
        if (status() != ShizukuStatus.READY) return null
        shell?.takeIf { it.asBinder().isBinderAlive }?.let { return it }
        val args = Shizuku.UserServiceArgs(ComponentName(context.packageName, ShellUserService::class.java.name))
            .daemon(false)
            .processNameSuffix("shell")
            .debuggable(false)
            .version(SERVICE_VERSION)
        return withContext(Dispatchers.Main) {
            withTimeoutOrNull(15_000) {
                suspendCancellableCoroutine { cont ->
                    val connection = object : ServiceConnection {
                        override fun onServiceConnected(name: ComponentName?, binder: IBinder?) {
                            val service = binder?.takeIf { it.pingBinder() }?.let { IDriveDeckShell.Stub.asInterface(it) }
                            shell = service
                            if (cont.isActive) cont.resume(service)
                        }

                        override fun onServiceDisconnected(name: ComponentName?) {
                            shell = null
                        }
                    }
                    runCatching { Shizuku.bindUserService(args, connection) }.onFailure {
                        Log.w(TAG, "bindUserService", it)
                        if (cont.isActive) cont.resume(null)
                    }
                }
            }
        }
    }

    suspend fun run(context: Context, command: String): ShellResult = withContext(Dispatchers.IO) {
        val service = shell(context) ?: return@withContext ShellResult(-1, "Shizuku not ready")
        ShellResult.parse(runCatching { service.exec(command) }.getOrElse { "exit=-1\n$it" })
    }

    /** Grants DriveDeck's own runtime permissions and special access. Each step may fail alone. */
    fun setupCommands(packageName: String): List<String> = listOf(
        "pm grant $packageName android.permission.ACCESS_COARSE_LOCATION",
        "pm grant $packageName android.permission.ACCESS_FINE_LOCATION",
        "pm grant $packageName android.permission.READ_PHONE_STATE",
        "pm grant $packageName android.permission.POST_NOTIFICATIONS",
        "cmd notification allow_listener $packageName/org.opencarproject.launcher.data.source.LauncherNotificationListener",
        "appops set $packageName SYSTEM_ALERT_WINDOW allow",
        "appops set $packageName REQUEST_INSTALL_PACKAGES allow",
        "dumpsys deviceidle whitelist +$packageName",
    )

    /**
     * Reinstalls this same APK with the Play Store recorded as installer, so Android Auto lists it
     * without its "Unknown sources" developer option. Runs detached: DriveDeck is restarted by
     * the system when its package is replaced. Data and settings are kept (`-r`).
     */
    fun markInstalledFromPlayCommand(apkPath: String): String {
        val tmp = "/data/local/tmp/drivedeck-reinstall.apk"
        val log = "/data/local/tmp/drivedeck-reinstall.log"
        return "cp '$apkPath' $tmp && chmod 644 $tmp && " +
            "(nohup sh -c 'sleep 1; pm install -r -i com.android.vending --user 0 $tmp > $log 2>&1; rm -f $tmp' > /dev/null 2>&1 &) && echo scheduled"
    }

    fun installSourceCheckCommand(packageName: String) = "pm list packages -i $packageName"
}
