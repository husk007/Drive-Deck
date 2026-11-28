package org.opencarproject.launcher.car

import androidx.car.app.CarContext
import androidx.car.app.CarToast
import androidx.car.app.Screen
import androidx.car.app.constraints.ConstraintManager
import androidx.car.app.model.Action
import androidx.car.app.model.ActionStrip
import androidx.car.app.model.CarIcon
import androidx.car.app.model.GridItem
import androidx.car.app.model.GridTemplate
import androidx.car.app.model.ItemList
import androidx.car.app.model.ListTemplate
import androidx.car.app.model.Row
import androidx.car.app.model.MessageTemplate
import androidx.car.app.model.Template
import androidx.car.app.navigation.model.NavigationTemplate
import androidx.core.graphics.drawable.IconCompat
import androidx.lifecycle.DefaultLifecycleObserver
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch
import org.opencarproject.launcher.R
import org.opencarproject.launcher.shizuku.ShizukuBridge
import org.opencarproject.launcher.shizuku.ShizukuStatus

@Suppress("DEPRECATION")
private fun CarContext.icon(res: Int): CarIcon = CarIcon.Builder(IconCompat.createWithResource(this, res)).build()

/**
 * Home on the car screen: wallpaper dashboard with the notification bar, clock, weather,
 * navigation and notifications on the surface; Apps (only when some are chosen) and Notifications
 * in the host's action strip
 * (they work even on hosts that do not forward taps on the surface; the host hides the strip
 * after a few seconds and shows it again on a tap). Media controls are Android Auto's own.
 */
class DashboardScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer) : Screen(carContext) {
    init {
        renderer.onOpenNotifications = { screenManager.push(NotificationsScreen(carContext, renderer)) }
        renderer.onAppsChanged = { invalidate() }
    }

    override fun onGetTemplate(): Template {
        val strip = ActionStrip.Builder()
        // "Apps" only when at least one chosen app is still installed on the phone.
        if (CarApps.resolve(carContext, renderer.currentSettings.carApps).isNotEmpty()) {
            strip.addAction(
                Action.Builder()
                    .setTitle(carContext.getString(R.string.drivedeck_car_apps))
                    .setIcon(carContext.icon(R.drawable.drivedeck_ic_apps))
                    .setOnClickListener { screenManager.push(AppsScreen(carContext, renderer)) }
                    .build(),
            )
        }
        strip.addAction(
            Action.Builder()
                .setTitle(carContext.getString(R.string.notifications))
                .setOnClickListener { screenManager.push(NotificationsScreen(carContext, renderer)) }
                .build(),
        )
        return NavigationTemplate.Builder().setActionStrip(strip.build()).build()
    }
}

/** Latest notifications as a list (read-only: replying and opening stay on the phone or AA). */
@Suppress("DEPRECATION")
class NotificationsScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer) : Screen(carContext) {
    override fun onGetTemplate(): Template {
        val panels = renderer.currentPanels
        val title = carContext.getString(R.string.notifications)
        if (!panels.noticeAccess || panels.notices.isEmpty()) {
            val message = carContext.getString(if (!panels.noticeAccess) R.string.notifications_access_prompt else R.string.notifications_empty)
            return MessageTemplate.Builder(message).setTitle(title).setHeaderAction(Action.BACK).build()
        }
        val limit = if (carContext.carAppApiLevel >= 2) {
            runCatching {
                carContext.getCarService(ConstraintManager::class.java).getContentLimit(ConstraintManager.CONTENT_LIMIT_TYPE_LIST)
            }.getOrDefault(6)
        } else {
            6
        }
        val list = ItemList.Builder()
        panels.notices.take(limit).forEach { n ->
            val row = Row.Builder().setTitle(n.app + ": " + n.title.ifBlank { n.text })
            if (n.title.isNotBlank() && n.text.isNotBlank()) row.addText(n.text)
            list.addItem(row.build())
        }
        return ListTemplate.Builder().setTitle(title).setHeaderAction(Action.BACK).setSingleList(list.build()).build()
    }
}

/**
 * Grid of the apps picked on the phone (Settings, Android Auto). The pre-Header builder calls are
 * deliberate: they work on every Android Auto host version (Header needs newer hosts).
 */
@Suppress("DEPRECATION")
class AppsScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer) : Screen(carContext) {
    override fun onGetTemplate(): Template {
        val apps = CarApps.resolve(carContext, renderer.currentSettings.carApps)
        if (apps.isEmpty()) {
            return MessageTemplate.Builder(carContext.getString(R.string.drivedeck_car_no_apps))
                .setTitle(carContext.getString(R.string.drivedeck_car_apps))
                .setHeaderAction(Action.BACK)
                .build()
        }
        val limit = if (carContext.carAppApiLevel >= 2) {
            runCatching {
                carContext.getCarService(ConstraintManager::class.java).getContentLimit(ConstraintManager.CONTENT_LIMIT_TYPE_GRID)
            }.getOrDefault(6)
        } else {
            6
        }
        val list = ItemList.Builder()
        apps.take(limit).forEach { app ->
            val image = CarIcon.Builder(IconCompat.createWithBitmap(CarApps.icon(carContext, app.component))).build()
            list.addItem(
                GridItem.Builder()
                    .setTitle(app.label)
                    .setImage(image, GridItem.IMAGE_TYPE_LARGE)
                    .setOnClickListener { open(app) }
                    .build(),
            )
        }
        return GridTemplate.Builder()
            .setTitle(carContext.getString(R.string.drivedeck_car_apps))
            .setHeaderAction(Action.BACK)
            .setSingleList(list.build())
            .build()
    }

    private fun open(app: CarApp) {
        if (ShizukuBridge.status() != ShizukuStatus.READY) {
            CarToast.makeText(carContext, carContext.getString(R.string.drivedeck_car_need_shizuku), CarToast.LENGTH_LONG).show()
            return
        }
        screenManager.push(MirrorScreen(carContext, renderer, app))
    }
}

/**
 * A phone app shown on the car screen through a Shizuku virtual display. Tap = tap; to scroll,
 * enable the host's pan mode (hand button) and drag. "Back" sends Back to the app, "Close" returns.
 */
class MirrorScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer, private val app: CarApp) : Screen(carContext) {
    init {
        lifecycle.addObserver(object : DefaultLifecycleObserver {
            override fun onStart(owner: LifecycleOwner) {
                lifecycleScope.launch {
                    val error = renderer.startMirror(app.component)
                    if (error != null) {
                        CarToast.makeText(carContext, error, CarToast.LENGTH_LONG).show()
                        screenManager.pop()
                    }
                }
            }

            override fun onStop(owner: LifecycleOwner) {
                lifecycleScope.launch { renderer.stopMirror() }
            }
        })
    }

    override fun onGetTemplate(): Template {
        val back = Action.Builder()
            .setTitle(carContext.getString(R.string.drivedeck_car_back))
            .setOnClickListener { renderer.sendBack() }
            .build()
        val close = Action.Builder()
            .setTitle(carContext.getString(R.string.drivedeck_car_close))
            .setOnClickListener { screenManager.pop() }
            .build()
        val builder = NavigationTemplate.Builder()
            .setActionStrip(ActionStrip.Builder().addAction(back).addAction(close).build())
        if (carContext.carAppApiLevel >= 2) {
            builder.setMapActionStrip(ActionStrip.Builder().addAction(Action.PAN).build())
        }
        return builder.build()
    }
}
