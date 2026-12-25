package org.opencarproject.launcher.car

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import androidx.core.graphics.drawable.toBitmap

/** A phone app the user picked for the car screen. */
data class CarApp(val component: ComponentName, val label: String)

object CarApps {
    /** All launchable apps on the phone, sorted by label (DriveDeck itself excluded). */
    fun launchable(context: Context): List<CarApp> {
        val pm = context.packageManager
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        return pm.queryIntentActivities(intent, 0)
            .filter { it.activityInfo.packageName != context.packageName }
            .map { CarApp(ComponentName(it.activityInfo.packageName, it.activityInfo.name), it.loadLabel(pm).toString()) }
            .distinctBy { it.component }
            .sortedBy { it.label.lowercase() }
    }

    /** The launcher activity of [packageName] (e.g. the navigation app), if it has one. */
    fun forPackage(context: Context, packageName: String): CarApp? {
        val pm = context.packageManager
        val component = pm.getLaunchIntentForPackage(packageName)?.component ?: return null
        val label = runCatching { pm.getActivityInfo(component, 0).loadLabel(pm).toString() }.getOrDefault(packageName)
        return CarApp(component, label)
    }

    /** Map apps tried for the "Maps" button when nothing is guiding, in this order. */
    private val MAP_APPS = listOf("com.google.android.apps.maps", "com.waze", "com.here.app.maps", "cz.seznam.mapy", "net.osmand", "net.osmand.plus")

    /** The app that is guiding ([activePackage]) or else the first installed map app. */
    fun navigationApp(context: Context, activePackage: String?): CarApp? =
        (listOfNotNull(activePackage) + MAP_APPS).firstNotNullOfOrNull { forPackage(context, it) }

    /** Picked components that are still installed, in the saved order. */
    fun resolve(context: Context, saved: List<String>): List<CarApp> {
        val pm = context.packageManager
        return saved.mapNotNull { flat ->
            val component = ComponentName.unflattenFromString(flat) ?: return@mapNotNull null
            val info = runCatching { pm.getActivityInfo(component, 0) }.getOrNull() ?: return@mapNotNull null
            CarApp(component, info.loadLabel(pm).toString())
        }
    }

    fun icon(context: Context, component: ComponentName, sizePx: Int = 128): Bitmap {
        val drawable = runCatching { context.packageManager.getActivityIcon(component) }.getOrNull()
            ?: context.packageManager.defaultActivityIcon
        return runCatching { drawable.toBitmap(sizePx, sizePx, Bitmap.Config.ARGB_8888) }.getOrElse {
            Bitmap.createBitmap(sizePx, sizePx, Bitmap.Config.ARGB_8888).also { bmp ->
                drawable.setBounds(0, 0, sizePx, sizePx)
                drawable.draw(Canvas(bmp))
            }
        }
    }
}
