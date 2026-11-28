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

private fun CarContext.icon(res: Int): CarIcon = CarIcon.Builder(IconCompat.createWithResource(this, res)).build()

/** Home on the car screen: wallpaper dashboard on the surface, the app list in the action strip. */
class DashboardScreen(carContext: CarContext, private val renderer: CarSurfaceRenderer) : Screen(carContext) {
    override fun onGetTemplate(): Template {
        val apps = Action.Builder()
            .setTitle(carContext.getString(R.string.drivedeck_car_apps))
            .setIcon(carContext.icon(R.drawable.drivedeck_ic_apps))
            .setOnClickListener { screenManager.push(AppsScreen(carContext, renderer)) }
            .build()
        return NavigationTemplate.Builder()
            .setActionStrip(ActionStrip.Builder().addAction(apps).build())
            .build()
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
