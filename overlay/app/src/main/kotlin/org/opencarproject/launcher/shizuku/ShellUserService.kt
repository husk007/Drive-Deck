package org.opencarproject.launcher.shizuku

import android.content.AttributionSource
import android.content.Context
import android.content.ContextWrapper
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.os.Build
import android.os.Process
import android.view.Surface
import org.lsposed.hiddenapibypass.HiddenApiBypass
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit
import kotlin.system.exitProcess

/**
 * Shizuku UserService: lives in a separate process with the shell user's rights (uid 2000), the
 * same rights `adb shell` has. It only does what DriveDeck asks over [IDriveDeckShell]: run shell
 * commands (am start, input, pm grant), and create a virtual display drawing into the Android
 * Auto surface so a chosen phone app can run on the car screen. Nothing runs at boot.
 */
class ShellUserService() : IDriveDeckShell.Stub() {
    private var context: Context? = null
    private val displays = ConcurrentHashMap<Int, VirtualDisplay>()
    @Volatile private var error: String = ""

    /** Shizuku 13+ passes a Context created for this package. */
    constructor(context: Context) : this() {
        this.context = context
    }

    init {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) runCatching { HiddenApiBypass.addHiddenApiExemptions("") }
    }

    override fun destroy() {
        displays.values.forEach { runCatching { it.release() } }
        exitProcess(0)
    }

    override fun exec(command: String): String = try {
        val process = ProcessBuilder("sh", "-c", command).redirectErrorStream(true).start()
        val output = process.inputStream.bufferedReader().use { it.readText() }
        val finished = process.waitFor(60, TimeUnit.SECONDS)
        if (!finished) process.destroy()
        "exit=" + (if (finished) process.exitValue() else -1) + "\n" + output.take(8000)
    } catch (t: Throwable) {
        "exit=-1\n" + t
    }

    override fun createDisplay(surface: Surface, width: Int, height: Int, dpi: Int): Int = try {
        val base = context ?: throw IllegalStateException("Shizuku 13 or newer is required (no Context)")
        val manager = shellDisplayManager(base)
        val display = manager.createVirtualDisplay("DriveDeck-AndroidAuto", width, height, dpi, surface, flags())
            ?: throw IllegalStateException("createVirtualDisplay returned null")
        val id = display.display.displayId
        displays[id] = display
        error = ""
        id
    } catch (t: Throwable) {
        error = t.toString()
        -1
    }

    override fun releaseDisplay(displayId: Int) {
        displays.remove(displayId)?.let { runCatching { it.release() } }
    }

    override fun lastError(): String = error

    /** DisplayManager acting as com.android.shell, so the package matches this process's uid. */
    private fun shellDisplayManager(base: Context): DisplayManager {
        val shell = ShellContext(base)
        val constructor = DisplayManager::class.java.getDeclaredConstructor(Context::class.java)
        constructor.isAccessible = true
        return constructor.newInstance(shell)
    }

    private fun flags(): Int {
        // Public, own content only, touch, rotates with content, destroyed with its content.
        var flags = PUBLIC or OWN_CONTENT_ONLY or SUPPORTS_TOUCH or ROTATES_WITH_CONTENT or DESTROY_CONTENT_ON_REMOVAL
        // Android 13+: trusted (other apps' activities may be launched there), own focus and group.
        if (Build.VERSION.SDK_INT >= 33) flags = flags or TRUSTED or OWN_DISPLAY_GROUP or ALWAYS_UNLOCKED or TOUCH_FEEDBACK_DISABLED
        return flags
    }

    private class ShellContext(base: Context) : ContextWrapper(base) {
        override fun getPackageName(): String = SHELL_PACKAGE
        override fun getOpPackageName(): String = SHELL_PACKAGE
        override fun getApplicationContext(): Context = this
        override fun getAttributionSource(): AttributionSource =
            AttributionSource.Builder(Process.myUid()).setPackageName(SHELL_PACKAGE).build()
    }

    private companion object {
        const val SHELL_PACKAGE = "com.android.shell"
        // DisplayManager.VIRTUAL_DISPLAY_FLAG_* (several are @hide).
        const val PUBLIC = 1
        const val OWN_CONTENT_ONLY = 1 shl 3
        const val SUPPORTS_TOUCH = 1 shl 6
        const val ROTATES_WITH_CONTENT = 1 shl 7
        const val DESTROY_CONTENT_ON_REMOVAL = 1 shl 8
        const val TRUSTED = 1 shl 10
        const val OWN_DISPLAY_GROUP = 1 shl 11
        const val ALWAYS_UNLOCKED = 1 shl 12
        const val TOUCH_FEEDBACK_DISABLED = 1 shl 13
    }
}
