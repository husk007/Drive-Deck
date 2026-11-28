package org.opencarproject.launcher.car

import android.content.Intent
import android.content.pm.ApplicationInfo
import androidx.car.app.CarAppService
import androidx.car.app.Screen
import androidx.car.app.Session
import androidx.car.app.validation.HostValidator
import androidx.lifecycle.DefaultLifecycleObserver
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.lifecycleScope

/**
 * Android Auto entry point (declared in the manifest with the NAVIGATION category: the only
 * Car App category that gets a full drawing surface, which DriveDeck needs for its wallpaper
 * dashboard and for showing phone apps through Shizuku).
 */
class DriveDeckCarAppService : CarAppService() {
    override fun createHostValidator(): HostValidator {
        val debuggable = applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0
        return if (debuggable) {
            HostValidator.ALLOW_ALL_HOSTS_VALIDATOR
        } else {
            // Release builds accept only known hosts (Android Auto, Android Automotive templates host).
            HostValidator.Builder(applicationContext)
                .addAllowedHosts(androidx.car.app.R.array.hosts_allowlist_sample)
                .build()
        }
    }

    override fun onCreateSession(): Session = DriveDeckSession()
}

class DriveDeckSession : Session() {
    lateinit var renderer: CarSurfaceRenderer
        private set

    init {
        lifecycle.addObserver(object : DefaultLifecycleObserver {
            override fun onDestroy(owner: LifecycleOwner) {
                if (::renderer.isInitialized) renderer.stop()
            }
        })
    }

    override fun onCreateScreen(intent: Intent): Screen {
        renderer = CarSurfaceRenderer(carContext, lifecycleScope)
        renderer.start()
        return DashboardScreen(carContext, renderer)
    }
}
