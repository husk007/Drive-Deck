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

@Suppress("DEPRECATION")
private fun CarContext.icon(res: Int): CarIcon = CarIcon.Builder(IconCompat.createWithResource(this, res)).build()

/**
 * Home on the car screen: wallpaper dashboard with the clock, weather, notifications, now playing,
 * navigation and news on the surface; Apps and Maps on DriveDeck's rail, the notification list in
 * the host's action strip (the host hides the strip after a few seconds and shows it again on a
 * tap). Media controls are Android Auto's own.
 */
class DashboardScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer) : Screen(carContext) {
    init {
        renderer.onOpenNotifications = { screenManager.push(NotificationsScreen(carContext, renderer)) }
        renderer.onAppsChanged = { invalidate(); renderer.render() }
        renderer.onOpenApps = { screenManager.push(AppsScreen(carContext, renderer)) }
        renderer.onOpenApp = { app -> screenManager.push(MirrorScreen(carContext, renderer, app)) }
    }

    override fun onGetTemplate(): Template {
        val strip = ActionStrip.Builder()
        // Main buttons are DriveDeck's own rail on the left (next to the driver): Apps and Maps.
        // The host's strip (always top right, required) holds only the bell, so no button is
        // shown twice; "Apps" joins it only on hosts that do not forward surface taps.
        if (!renderer.surfaceTaps && CarApps.resolve(carContext, renderer.currentSettings.carApps).isNotEmpty()) {
            strip.addAction(
                Action.Builder()
                    .setIcon(carContext.icon(R.drawable.drivedeck_ic_apps))
                    .setOnClickListener { screenManager.push(AppsScreen(carContext, renderer)) }
                    .build(),
            )
        }
        // Icons only: the strip floats over the top-right corner, which the dashboard keeps free.
        strip.addAction(
            Action.Builder()
                .setIcon(carContext.icon(R.drawable.drivedeck_ic_bell))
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

    /** With Shizuku: the app on its own car display. Without: the phone screen is mirrored (fallback). */
    private fun open(app: CarApp) {
        screenManager.push(MirrorScreen(carContext, renderer, app))
    }
}

/**
 * A phone app shown on the car screen through a Shizuku virtual display. Tap = tap; to scroll,
 * enable the host's pan mode (hand button) and drag. "Back" sends Back to the app, "Close" returns.
 */
class MirrorScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer, private val app: CarApp) : Screen(carContext) {
    init {
        renderer.onMirrorEnded = { screenManager.pop() }
        renderer.onCloseMirror = { screenManager.pop() }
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
        // Icons only; the phone app is drawn inside the stable area, so they never cover it.
        val back = Action.Builder()
            .setIcon(carContext.icon(R.drawable.drivedeck_ic_back))
            .setOnClickListener { renderer.sendBack() }
            .build()
        val close = Action.Builder()
            .setIcon(carContext.icon(R.drawable.drivedeck_ic_close))
            .setOnClickListener { screenManager.pop() }
            .build()
        // Back/Close are on DriveDeck's rail on the left. The host's strip is required: it gets
        // "switch app" (the apps grid) instead of a second Close. Hosts that do not forward surface
        // taps have no rail, so there the strip carries Back and Close.
        val strip = ActionStrip.Builder()
        if (renderer.surfaceTaps) {
            strip.addAction(
                Action.Builder()
                    .setIcon(carContext.icon(R.drawable.drivedeck_ic_apps))
                    .setOnClickListener {
                        screenManager.popToRoot()
                        screenManager.push(AppsScreen(carContext, renderer))
                    }
                    .build(),
            )
        } else {
            strip.addAction(back)
            strip.addAction(close)
        }
        val builder = NavigationTemplate.Builder()
            .setActionStrip(strip.build())
        if (carContext.carAppApiLevel >= 2) {
            builder.setMapActionStrip(ActionStrip.Builder().addAction(Action.PAN).build())
        }
        return builder.build()
    }
}
