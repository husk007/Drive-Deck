package org.opencarproject.launcher.car

import android.content.ComponentName
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.text.format.DateFormat
import android.util.Log
import androidx.car.app.AppManager
import androidx.car.app.CarContext
import androidx.car.app.SurfaceCallback
import androidx.car.app.SurfaceContainer
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.news.NewsArticle
import org.opencarproject.launcher.core.news.NewsTiming
import org.opencarproject.launcher.core.news.ScrollPlan
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.data.source.NewsRepository
import org.opencarproject.launcher.core.pure.SceneNames
import org.opencarproject.launcher.core.pure.ViewportRules
import org.opencarproject.launcher.core.pure.WeatherFreshness
import org.opencarproject.launcher.data.source.DriveDeckPreferences
import org.opencarproject.launcher.data.source.SettingsDataSource
import org.opencarproject.launcher.presentation.background.DriveDeckLabels
import org.opencarproject.launcher.presentation.background.DriveDeckWeather
import org.opencarproject.launcher.presentation.background.PreparedArt
import org.opencarproject.launcher.presentation.background.SceneArtRepository
import org.opencarproject.launcher.presentation.background.WallpaperEngine
import org.opencarproject.launcher.presentation.background.WallpaperFrame
import org.opencarproject.launcher.presentation.background.drawWallpaper
import org.opencarproject.launcher.data.source.LauncherNotificationListener
import org.opencarproject.launcher.data.source.MediaSessionSource
import android.content.Intent
import androidx.car.app.CarToast
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.withTimeoutOrNull
import org.opencarproject.launcher.core.pure.MirrorMapping
import org.opencarproject.launcher.projection.DriveDeckTouchService
import org.opencarproject.launcher.projection.KeepAwakeOverlay
import org.opencarproject.launcher.projection.ScreenProjection
import org.opencarproject.launcher.shizuku.ShizukuStatus
import org.opencarproject.launcher.shizuku.IDriveDeckShell
import org.opencarproject.launcher.shizuku.ShellResult
import org.opencarproject.launcher.shizuku.ShizukuBridge
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle
import kotlin.math.roundToInt

/**
 * Draws DriveDeck on the Android Auto surface: the same wallpaper as the phone (same engine and
 * painter), the clock, date, weather with its freshness and the scene name, the notifications,
 * what is playing (title and artist; the controls are Android Auto's own), the navigation card
 * (Maps/Waze guidance) and the news. Redrawn when the minute or the state changes; only the news
 * text is redrawn while it scrolls. While a phone app is shown ([startMirror]) the surface belongs
 * to a Shizuku virtual display and taps are forwarded to it.
 */
class CarSurfaceRenderer(private val carContext: CarContext, private val scope: CoroutineScope) : SurfaceCallback {
    private val engine = WallpaperEngine(carContext)
    private val prefs = DriveDeckPreferences(carContext)
    private val painter = CarDashboardPainter(carContext)
    private val jobs = mutableListOf<Job>()

    private var container: SurfaceContainer? = null
    private var stableArea: Rect? = null
    private var visibleArea: Rect? = null
    private var settings = DriveDeckSettings()
    private var frame: WallpaperFrame? = null
    private var art: PreparedArt? = null
    private var artKey: String? = null

    private var mirrorDisplay: Int = -1
    private var projecting = false
    private var pipe: MirrorPipe? = null
    private var mirrorDest = Rect()

    private val railPainter = CarRailPainter(carContext)
    private var mirrorRail: List<Pair<RailAction, RectF>> = emptyList()

    /** Older hosts do not forward taps on the surface: they keep more buttons in their strip. */
    val surfaceTaps: Boolean get() = carContext.carAppApiLevel >= 5
    private val hostActions: Int get() = if (surfaceTaps) 1 else 2

    /** Width the host's action strip may cover on the right (icon buttons), from the car dpi. */
    private fun reservedRight(c: SurfaceContainer): Int = carReservedRight(c.width, c.dpi, hostActions)

    /** Where a phone app is drawn: between DriveDeck's rail (left) and the host's buttons (right). */
    private fun mirrorArea(c: SurfaceContainer): Rect {
        val view = carViewport(c.width, c.height, visibleArea)
        val reserve = carReservedRight(view.width(), c.dpi, hostActions)
        return Rect(view.left + if (surfaceTaps) railPainter.width(c.dpi).toInt() else 0, 0, view.right - reserve, view.bottom)
    }

    /** MirrorPipe that also paints the Back/Close rail on every frame. */
    private fun pipeFor(c: SurfaceContainer, dest: Rect, surface: android.view.Surface): MirrorPipe {
        val view = carViewport(c.width, c.height, visibleArea)
        mirrorRail = if (surfaceTaps) railPainter.layout(view.bottom, c.dpi, listOf(RailAction.BACK, RailAction.CLOSE), view.left.toFloat()) else emptyList()
        val rail = mirrorRail
        val painter = CarRailPainter(carContext)
        return MirrorPipe(dest, surface) { canvas -> painter.draw(canvas, view.bottom, c.dpi, rail, view.left.toFloat()) }
    }

    private fun railHit(buttons: List<Pair<RailAction, RectF>>, x: Float, y: Float): RailAction? {
        val slack = 8f * (container?.dpi ?: 160) / 160f
        return buttons.firstOrNull { (_, r) -> RectF(r).apply { inset(-slack, -slack) }.contains(x, y) }?.first
    }
    private var mirrorShell: IDriveDeckShell? = null
    private var pendingScrollX = 0f
    private var pendingScrollY = 0f
    private var scrollJob: Job? = null

    private var panels = CarPanels.EMPTY
    private var targets = CarHitTargets()

    // News ticker: one article at a time, held, scrolled by its length, then the next (in a loop).
    private var news: List<NewsArticle> = emptyList()
    private var newsIndex = 0
    private var newsStartMs = 0L
    private var newsPlan: ScrollPlan? = null
    private var newsDistance = 0f
    private var newsPlanKey: String? = null
    private var tickerJob: Job? = null

    // The dashboard below the news card is recorded once per change and replayed every frame.
    private var baseNode: android.graphics.RenderNode? = null
    private var baseDirty = true
    private var useBaseNode = true

    val currentSettings: DriveDeckSettings get() = settings
    val currentPanels: CarPanels get() = panels
    val isMirroring: Boolean get() = mirrorDisplay >= 0 || projecting

    /** Called when the phone-screen mirror ends on its own (projection stopped on the phone). */
    var onMirrorEnded: (() -> Unit)? = null

    /** Rail buttons: set by the dashboard (Apps) and by the app view (Close). */
    var onOpenApps: (() -> Unit)? = null
    var onCloseMirror: (() -> Unit)? = null

    /** Set by the dashboard screen: open the notification list / refresh its action strip. */
    var onOpenNotifications: (() -> Unit)? = null

    /** Set by the dashboard screen: open a phone app on the car screen (like the Apps grid). */
    var onOpenApp: ((CarApp) -> Unit)? = null

    /** Navigation card or "Maps" tapped: the app that is guiding, else the installed maps app. */
    private fun openNavigationApp() {
        val app = CarApps.navigationApp(carContext, LauncherNotificationListener.navigation.value?.packageName)
        if (app != null) onOpenApp?.invoke(app)
    }
    var onPlaybackChanged: (() -> Unit)? = null

    /** Called when the list of apps chosen for the car changes (shows/hides the Apps button). */
    var onAppsChanged: (() -> Unit)? = null

    fun start() {
        carContext.getCarService(AppManager::class.java).setSurfaceCallback(this)
        // The launcher's own sources: media session (via notification access) and notifications.
        MediaSessionSource.start(carContext.applicationContext)
        LauncherNotificationListener.ensureBound(carContext.applicationContext)
        jobs += scope.launch { MediaSessionSource.nowPlaying.collect { updatePanels() } }
        jobs += scope.launch { LauncherNotificationListener.notifications.collect { updatePanels() } }
        jobs += scope.launch { LauncherNotificationListener.navigation.collect { updatePanels() } }
        jobs += scope.launch {
            ScreenProjection.projection.collect { projection ->
                if (projection == null && projecting) {
                    projecting = false
                    KeepAwakeOverlay.hide(carContext)
                    closePipe()
                    render()
                    onMirrorEnded?.invoke()
                }
            }
        }
        jobs += scope.launch {
            prefs.flow.collect {
                val appsChanged = it.carApps != settings.carApps
                settings = it
                if (appsChanged) onAppsChanged?.invoke()
                refresh()
            }
        }
        jobs += scope.launch { DriveDeckWeather.state.collect { refresh() } }
        // Accent color from the launcher settings (same as on the phone).
        jobs += scope.launch {
            SettingsDataSource(carContext.applicationContext).settingsFlow.map { it.accentColor }.distinctUntilChanged().collect {
                if (CarAccent.update(carContext, it)) refresh()
            }
        }
        jobs += scope.launch { NewsRepository.articles.collect { onNews(it) } }
        jobs += scope.launch { NewsRepository.status.collect { render() } }
        tickerJob = scope.launch { runTicker() }
        jobs += tickerJob!!
        jobs += scope.launch {
            while (isActive) {
                withContext(Dispatchers.IO) { engine.updateLocation() }
                DriveDeckWeather.refreshIfOld(carContext, frame?.state?.scene?.id ?: engine.located?.id ?: engine.remembered?.sceneId)
                MediaSessionSource.resync()
                if (settings.showNews) {
                    val place = frame?.state?.scene?.id ?: engine.located?.id ?: engine.remembered?.sceneId
                    scope.launch { NewsRepository.refreshIfOld(carContext, place) }
                }
                refresh()
                // Wake at the next minute so the clock is exact.
                delay(60_000L - System.currentTimeMillis() % 60_000L + 50L)
            }
        }
    }

    fun stop() {
        jobs.forEach { it.cancel() }
        jobs.clear()
        MediaSessionSource.stop()
        ScreenProjection.stop(carContext.applicationContext)
        if (isMirroring) releaseMirrorNow()
    }

    private fun updatePanels() {
        val wasPlaying = panels.media?.playing
        panels = CarPanels.snapshot(carContext)
        if (panels.media?.playing != wasPlaying) onPlaybackChanged?.invoke()
        render()
    }

    fun togglePlayback() {
        val controls = MediaSessionSource.controller?.transportControls
        if (panels.media?.playing == true) controls?.pause() else MediaSessionSource.play(carContext.applicationContext)
    }

    private suspend fun refresh() {
        val next = engine.frame(settings, DriveDeckWeather.state.value, System.currentTimeMillis())
        frame = next
        val state = next.state
        val key = state.scene.id + "|" + state.season + "|" + state.dayPhase + "|" + settings.useArtwork
        if (key != artKey) {
            artKey = key
            art = if (!settings.useArtwork) null else withContext(Dispatchers.IO) {
                val loaded = SceneArtRepository.load(carContext, state.scene.id, state.season, state.dayPhase)
                loaded.prepare()
            }
        }
        render()
    }

    // ---------------------------------------------------------------- SurfaceCallback

    override fun onSurfaceAvailable(surfaceContainer: SurfaceContainer) {
        container = surfaceContainer
        Log.i(
            "DriveDeck/CarViewport",
            "Android Auto surface " + surfaceContainer.width + "x" + surfaceContainer.height + " px, dpi=" + surfaceContainer.dpi,
        )
        render()
    }

    override fun onVisibleAreaChanged(visibleArea: Rect) {
        this.visibleArea = visibleArea
        Log.i("DriveDeck/CarViewport", "visible area " + visibleArea.toShortString())
        render()
    }

    override fun onStableAreaChanged(stableArea: Rect) {
        this.stableArea = stableArea
        Log.i("DriveDeck/CarViewport", "stable area " + stableArea.toShortString())
        render()
    }

    override fun onSurfaceDestroyed(surfaceContainer: SurfaceContainer) {
        val wasMirroring = isMirroring
        if (wasMirroring) releaseMirrorNow()
        container = null
        // The surface changes size e.g. when the Android Auto screen is split: leave the app view.
        if (wasMirroring) onMirrorEnded?.invoke()
    }

    override fun onClick(x: Float, y: Float) {
        if (!isMirroring) {
            when (railHit(targets.rail, x, y)) {
                RailAction.APPS -> return run { onOpenApps?.invoke() }
                RailAction.MAPS -> return openNavigationApp()
                else -> Unit
            }
            // Dashboard cards: now playing (play/pause), navigation, notifications, news.
            val controls = MediaSessionSource.controller?.transportControls
            when {
                targets.playPause?.contains(x, y) == true -> togglePlayback()
                targets.navigation?.contains(x, y) == true -> openNavigationApp()
                targets.notices?.contains(x, y) == true -> onOpenNotifications?.invoke()
                targets.news?.contains(x, y) == true -> nextArticle()
            }
            return
        }
        when (railHit(mirrorRail, x, y)) {
            RailAction.BACK -> return sendBack()
            RailAction.CLOSE -> return run { onCloseMirror?.invoke() }
            else -> Unit
        }
        if (!mirrorDest.contains(x.roundToInt(), y.roundToInt())) return
        val lx = x - mirrorDest.left
        val ly = y - mirrorDest.top
        if (projecting) {
            toPhone(lx, ly)?.let { (px, py) -> DriveDeckTouchService.tap(px, py) }
        } else {
            shellAsync("input -d $mirrorDisplay tap ${lx.roundToInt()} ${ly.roundToInt()}")
        }
    }

    override fun onScroll(distanceX: Float, distanceY: Float) {
        if (!isMirroring) return
        // Scroll events arrive in small steps: merge them into one swipe.
        pendingScrollX += distanceX
        pendingScrollY += distanceY
        if (scrollJob?.isActive == true) return
        scrollJob = scope.launch {
            delay(120)
            val d = mirrorDest
            val cx = d.width() / 2f
            val cy = d.height() / 2f
            val tx = (cx - pendingScrollX).coerceIn(0f, d.width() - 1f)
            val ty = (cy - pendingScrollY).coerceIn(0f, d.height() - 1f)
            pendingScrollX = 0f
            pendingScrollY = 0f
            swipe(cx, cy, tx, ty, 150)
        }
    }

    override fun onFling(velocityX: Float, velocityY: Float) {
        if (!isMirroring) return
        val d = mirrorDest
        val cx = d.width() / 2f
        val cy = d.height() / 2f
        val tx = (cx + velocityX * 0.08f).coerceIn(0f, d.width() - 1f)
        val ty = (cy + velocityY * 0.08f).coerceIn(0f, d.height() - 1f)
        swipe(cx, cy, tx, ty, 80)
    }

    private fun swipe(fromX: Float, fromY: Float, toX: Float, toY: Float, durationMs: Long) {
        if (projecting) {
            val from = toPhone(fromX, fromY) ?: return
            val to = toPhone(toX, toY) ?: return
            DriveDeckTouchService.swipe(from.first, from.second, to.first, to.second, durationMs)
        } else {
            shellAsync(
                "input -d $mirrorDisplay swipe ${fromX.roundToInt()} ${fromY.roundToInt()} ${toX.roundToInt()} ${toY.roundToInt()} $durationMs",
            )
        }
    }

    /** Point inside the mirror area -> phone screen point (the phone screen is letterboxed). */
    private fun toPhone(x: Float, y: Float): Pair<Float, Float>? {
        val phone = ScreenProjection.phoneSize(carContext)
        return MirrorMapping.toPhone(x, y, mirrorDest.width(), mirrorDest.height(), phone.x, phone.y)
    }

    // ---------------------------------------------------------------- phone app on the car screen

    /**
     * Shows [component] on the car screen. With Shizuku: the app runs on its own virtual display.
     * Without Shizuku: fallback — the app opens on the phone and the whole phone screen is
     * mirrored with MediaProjection (needs "display over other apps"; touch needs the DriveDeck
     * accessibility service). Returns `null` on success, otherwise a message for the driver.
     */
    suspend fun startMirror(component: ComponentName): String? {
        if (ShizukuBridge.status() == ShizukuStatus.READY) return startShizukuMirror(component)
        return startProjectionMirror(component)
    }

    private suspend fun startShizukuMirror(component: ComponentName): String? {
        val c = container ?: return carContext.getString(R.string.drivedeck_car_no_surface)
        val surface = c.surface ?: return carContext.getString(R.string.drivedeck_car_no_surface)
        val shell = ShizukuBridge.shell(carContext) ?: return carContext.getString(R.string.drivedeck_car_need_shizuku)
        if (isMirroring) stopMirror()
        val dest = mirrorArea(c)
        val newPipe = pipeFor(c, dest, surface)
        val id = withContext(Dispatchers.IO) {
            runCatching { shell.createDisplay(newPipe.inputSurface, dest.width(), dest.height(), c.dpi) }.getOrDefault(-1)
        }
        if (id < 0) {
            newPipe.close()
            val why = runCatching { shell.lastError() }.getOrDefault("")
            Log.w("DriveDeck/Mirror", "createDisplay failed: $why")
            render()
            return carContext.getString(R.string.drivedeck_car_display_failed, why.take(120))
        }
        mirrorDisplay = id
        mirrorShell = shell
        pipe = newPipe
        mirrorDest = dest
        val result = withContext(Dispatchers.IO) {
            ShellResult.parse(
                runCatching {
                    shell.exec("am start --display $id --windowingMode 1 -f 0x18000000 -n " + component.flattenToShortString())
                }.getOrNull(),
            )
        }
        Log.i("DriveDeck/Mirror", "display=$id start ${component.flattenToShortString()} -> ${result.exitCode} ${result.output.take(200)}")
        if (!result.ok || result.output.contains("Error", ignoreCase = true)) {
            stopMirror()
            return carContext.getString(R.string.drivedeck_car_launch_failed, result.output.trim().take(120))
        }
        return null
    }

    private suspend fun startProjectionMirror(component: ComponentName): String? {
        val app = carContext.applicationContext
        if (!ScreenProjection.canDrawOverlays(app)) return carContext.getString(R.string.drivedeck_car_need_overlay)
        val c = container ?: return carContext.getString(R.string.drivedeck_car_no_surface)
        val surface = c.surface ?: return carContext.getString(R.string.drivedeck_car_no_surface)
        if (isMirroring) stopMirror()
        if (ScreenProjection.projection.value == null) {
            ScreenProjection.requestConsent(app)
            CarToast.makeText(carContext, carContext.getString(R.string.drivedeck_car_confirm_on_phone), CarToast.LENGTH_LONG).show()
            withTimeoutOrNull(90_000) { ScreenProjection.projection.filterNotNull().first() }
                ?: return carContext.getString(R.string.drivedeck_car_consent_timeout)
        }
        // Keep the phone awake, open the chosen app on the phone, then mirror the phone screen.
        KeepAwakeOverlay.show(app)
        runCatching {
            app.startActivity(
                Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER).setComponent(component)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED),
            )
        }.onFailure { Log.w("DriveDeck/Projection", "cannot open ${component.flattenToShortString()}", it) }
        val dest = mirrorArea(c)
        val newPipe = pipeFor(c, dest, surface)
        if (!ScreenProjection.attach(newPipe.inputSurface, dest.width(), dest.height(), c.dpi)) {
            newPipe.close()
            KeepAwakeOverlay.hide(app)
            render()
            return carContext.getString(R.string.drivedeck_car_display_failed, "MediaProjection")
        }
        projecting = true
        pipe = newPipe
        mirrorDest = dest
        if (!DriveDeckTouchService.isActive) {
            CarToast.makeText(carContext, carContext.getString(R.string.drivedeck_car_view_only), CarToast.LENGTH_LONG).show()
        }
        Log.i("DriveDeck/Projection", "mirroring phone screen for ${component.flattenToShortString()}")
        return null
    }

    suspend fun stopMirror() {
        if (projecting) {
            projecting = false
            ScreenProjection.detach()
            KeepAwakeOverlay.hide(carContext)
            closePipe()
            render()
            return
        }
        val id = mirrorDisplay
        val shell = mirrorShell
        mirrorDisplay = -1
        mirrorShell = null
        if (id >= 0 && shell != null) {
            withContext(Dispatchers.IO) { runCatching { shell.releaseDisplay(id) } }
        }
        closePipe()
        render()
    }

    private fun closePipe() {
        pipe?.close()
        pipe = null
    }

    private fun releaseMirrorNow() {
        if (projecting) {
            projecting = false
            ScreenProjection.detach()
            KeepAwakeOverlay.hide(carContext)
        }
        closePipe()
        val id = mirrorDisplay
        val shell = mirrorShell
        mirrorDisplay = -1
        mirrorShell = null
        if (id >= 0 && shell != null) scope.launch(Dispatchers.IO) { runCatching { shell.releaseDisplay(id) } }
    }

    fun sendBack() {
        if (projecting) DriveDeckTouchService.back() else shellAsync("input -d $mirrorDisplay keyevent KEYCODE_BACK")
    }

    private fun shellAsync(command: String) {
        val shell = mirrorShell ?: return
        scope.launch(Dispatchers.IO) { runCatching { shell.exec(command) } }
    }

    // ---------------------------------------------------------------- drawing

    /** Something on the dashboard changed: record it again and draw. */
    fun render() {
        baseDirty = true
        drawFrame()
    }

    private fun drawFrame() {
        if (isMirroring) return
        val c = container ?: return
        val surface = c.surface ?: return
        if (!surface.isValid || c.width <= 0 || c.height <= 0) return
        val current = frame ?: return
        val canvas = runCatching { surface.lockHardwareCanvas() }.getOrNull() ?: return
        try {
            if (useBaseNode && android.os.Build.VERSION.SDK_INT >= 29 && canvas.isHardwareAccelerated) {
                val node = baseNode ?: android.graphics.RenderNode("DriveDeck-dashboard").also { baseNode = it }
                if (baseDirty || !node.hasDisplayList() || node.width != c.width || node.height != c.height) {
                    node.setPosition(0, 0, c.width, c.height)
                    val recording = node.beginRecording(c.width, c.height)
                    try {
                        drawDashboard(recording, c, current)
                    } finally {
                        node.endRecording()
                    }
                    baseDirty = false
                }
                canvas.drawRenderNode(node)
            } else {
                drawDashboard(canvas, c, current)
            }
            targets.news?.let { box -> drawNewsContent(canvas, c, box) }
        } catch (e: RuntimeException) {
            // Never leave the car screen blank: draw the plain way from now on.
            Log.e("DriveDeck/CarViewport", "dashboard frame failed", e)
            if (useBaseNode) {
                useBaseNode = false
                baseDirty = true
                runCatching { drawDashboard(canvas, c, current) }
            }
        } finally {
            runCatching { surface.unlockCanvasAndPost(canvas) }
        }
    }

    private fun drawDashboard(canvas: android.graphics.Canvas, c: SurfaceContainer, current: WallpaperFrame) {
        val weather = DriveDeckWeather.state.value?.weather?.celsius
        val rail = if (!surfaceTaps) {
            emptyList()
        } else {
            listOfNotNull(
                RailAction.APPS.takeIf { CarApps.resolve(carContext, settings.carApps).isNotEmpty() },
                RailAction.MAPS.takeIf { CarApps.navigationApp(carContext, null) != null },
            )
        }
        targets = painter.draw(canvas, c.width, c.height, c.dpi, stableArea, current, art, weather, panels, rail, hostActions, settings.showNews, visibleArea)
    }

    // ---------------------------------------------------------------- news ticker

    private fun onNews(list: List<NewsArticle>) {
        val current = news.getOrNull(newsIndex)
        news = list
        // Keep the article being read; a new list takes over from the next article on.
        newsIndex = current?.let { c -> list.indexOfFirst { it.link == c.link } }?.takeIf { it >= 0 } ?: 0
        if (current == null || list.none { it.link == current.link }) startArticle()
        render()
    }

    private fun startArticle() {
        newsStartMs = System.currentTimeMillis()
        newsPlan = null
        newsPlanKey = null
    }

    private fun nextArticle() {
        if (news.isEmpty()) return
        newsIndex = (newsIndex + 1) % news.size
        startArticle()
        drawFrame()
    }

    private fun drawNewsContent(canvas: android.graphics.Canvas, c: SurfaceContainer, box: RectF) {
        val article = news.getOrNull(newsIndex)
        if (article == null) {
            val placeholder = carContext.getString(
                if (NewsRepository.status.value == NewsRepository.Status.OFFLINE) R.string.drivedeck_news_offline else R.string.drivedeck_news_loading,
            )
            painter.drawNews(canvas, box, c.height, c.width, null, "", 0f, placeholder)
            return
        }
        val key = article.link + "|" + box.width() + "x" + box.height()
        if (newsPlanKey != key) {
            val (content, visible) = painter.newsGeometry(box, c.height, c.width, article)
            newsDistance = (content - visible).coerceAtLeast(0f)
            newsPlan = NewsTiming.plan(article.length, content, visible)
            newsPlanKey = key
        }
        val plan = newsPlan ?: return
        val elapsed = System.currentTimeMillis() - newsStartMs
        val offset = NewsTiming.offset(plan, newsDistance, elapsed)
        val progress = if (plan.totalMs > 0) elapsed.toFloat() / plan.totalMs else 0f
        painter.drawNews(canvas, box, c.height, c.width, article, (newsIndex + 1).toString() + "/" + news.size, offset, null, progress)
    }

    /** Frames only while the text moves (~25 fps); during holds it sleeps until the next change. */
    private suspend fun runTicker() {
        while (scope.isActive) {
            val wait = tick()
            delay(wait)
        }
    }

    private fun tick(): Long {
        if (!settings.showNews || isMirroring || container == null || targets.news == null || news.isEmpty()) return 1_000L
        val plan = newsPlan ?: run { drawFrame(); newsPlan } ?: return 500L
        val elapsed = System.currentTimeMillis() - newsStartMs
        if (elapsed >= plan.totalMs) {
            nextArticle()
            return 40L
        }
        if (NewsTiming.isScrolling(plan, elapsed)) {
            drawFrame()
            return 40L
        }
        // Holding: draw the final position once, then sleep until the hold ends.
        drawFrame()
        val holdEnds = if (elapsed < plan.holdTopMs) plan.holdTopMs else plan.totalMs
        return (holdEnds - elapsed).coerceIn(40L, 1_000L)
    }
}

/** Draws the car dashboard into any Android canvas (the car surface, or a bitmap in tests). */
class CarDashboardPainter(private val context: android.content.Context) {
    private val drawScope = CanvasDrawScope()
    private val panelPainter = CarPanelPainter(context)
    private val railPainter = CarRailPainter(context)
    private val newsPainter = CarNewsPainter(context)

    fun draw(
        canvas: android.graphics.Canvas,
        width: Int,
        height: Int,
        dpi: Int,
        stableArea: Rect?,
        frame: WallpaperFrame,
        art: PreparedArt?,
        celsius: Double?,
        panels: CarPanels = CarPanels.EMPTY,
        rail: List<RailAction> = emptyList(),
        hostActions: Int = 1,
        showNews: Boolean = false,
        visibleArea: Rect? = null,
    ): CarHitTargets {
        val density = (dpi / 160f).coerceAtLeast(0.5f)
        // When Android Auto splits the screen it may keep the full-size surface and show only a
        // part of it (the visible area, e.g. the left card). Everything is laid out inside that
        // part. Its top inset is ignored as before (the band beside the host's button is shown).
        val view = carViewport(width, height, visibleArea)
        canvas.drawColor(0xFF000000.toInt())
        val viewWidth = view.width()
        val viewHeight = view.height()
        val spec = ViewportRules.fromPixels(viewWidth, viewHeight, dpi)
        canvas.save()
        canvas.clipRect(view)
        canvas.translate(view.left.toFloat(), view.top.toFloat())
        drawScope.draw(
            Density(density),
            LayoutDirection.Ltr,
            androidx.compose.ui.graphics.Canvas(canvas),
            Size(viewWidth.toFloat(), viewHeight.toFloat()),
        ) {
            drawWallpaper(frame.state, frame.environment, spec.horizonFraction, art)
        }
        canvas.restore()
        // Soft shade behind the text column so it stays readable on bright scenes.
        val shadeRight = view.left + viewWidth * 0.55f
        val shade = android.graphics.Paint().apply {
            shader = android.graphics.LinearGradient(
                view.left.toFloat(), 0f, shadeRight, 0f, 0x73000000, 0x00000000, android.graphics.Shader.TileMode.CLAMP,
            )
        }
        canvas.drawRect(view.left.toFloat(), view.top.toFloat(), shadeRight, view.bottom.toFloat(), shade)

        // DriveDeck's own buttons on the left, next to the driver; content starts right of them.
        val railButtons = railPainter.layout(view.bottom, dpi, rail, view.left.toFloat())
        railPainter.draw(canvas, view.bottom, dpi, railButtons, view.left.toFloat())
        val stable = stableArea ?: Rect(0, 0, width, height)
        val full = Rect(maxOf(stable.left, view.left), stable.top, minOf(stable.right, view.right), minOf(stable.bottom, view.bottom))
        val contentLeft = if (railButtons.isEmpty()) full.left else maxOf(full.left, view.left + railPainter.width(dpi).toInt())
        // Split-screen card (narrower than ~7:4 of the stable area): one column instead of two.
        val compact = (full.right - contentLeft).toFloat() / full.height() < 1.75f
        // Text sizes follow the stable area as before (clock, date, weather were found right);
        // a half-screen card uses smaller ones, so the notifications and the news fit under them.
        val unit = minOf(full.right - contentLeft, full.height()).toFloat() * (if (compact) 0.88f else 1f)
        lastUnit = unit
        val margin = unit * 0.035f
        // The host reports a stable (and visible) area that starts below its action button across
        // the whole width, but only the top-right corner is ever covered: the band left of it is
        // used. [notch] is that corner; nothing that must stay readable goes under it.
        val reserveRight = carReservedRight(viewWidth, dpi, hostActions).toFloat()
        val notch = RectF(view.right - reserveRight, 0f, view.right.toFloat(), 80f * density)
        val area = RectF(contentLeft.toFloat(), 0f, full.right.toFloat(), full.bottom.toFloat())
        newsPainter.notch = notch
        val split = if (compact) area.right else area.left + area.width() * 0.47f
        val infoMax = (if (compact) area.right else split) - area.left - unit * 0.06f - margin
        val infoBottom = drawInfo(canvas, frame, area.left + unit * 0.06f, area.top + margin * 0.3f, unit, infoMax, density, celsius)

        val now = System.currentTimeMillis()
        var playCard: RectF? = null
        var navCard: RectF? = null
        var newsBox: RectF? = null
        val noticeCard: RectF?
        if (!compact) {
            // Left: clock block, then all notifications (one card, newest first).
            noticeCard = panelPainter.drawNotices(
                canvas, RectF(area.left + margin, infoBottom + margin * 0.2f, split - margin * 0.5f, area.bottom - margin), unit, panels, now,
            )
            // Right: now playing next to Android Auto's button, navigation, then the news.
            val colLeft = split + margin * 0.5f
            val colRight = area.right - margin
            var top = area.top + margin
            panels.media?.let { media ->
                playCard = panelPainter.drawNowPlaying(canvas, colLeft, top, notch.left - margin * 0.5f, unit, media)
                top = playCard!!.bottom + margin * 0.6f
            }
            panels.navigation?.let { nav ->
                val right = if (top < notch.bottom) notch.left - margin * 0.5f else colRight
                navCard = panelPainter.drawNavigation(canvas, colLeft, top, right, unit, nav)
                top = navCard!!.bottom + margin * 0.6f
            }
            if (showNews && area.bottom - margin - top >= unit * 0.3f) {
                newsBox = RectF(colLeft, top, colRight, area.bottom - margin)
            }
        } else {
            // Half screen (split with another app, which usually plays the music): no "now playing"
            // and no navigation card; clock block, notifications, then the news below them.
            val top = infoBottom + margin * 0.2f
            val right = area.right - margin
            val newsMin = unit * 0.3f
            val bottom = area.bottom - margin
            val withNews = showNews && bottom - top >= newsMin + unit * 0.25f
            // Notifications take what they need, at most ~45% of the space when news is shown.
            val noticeBottom = if (withNews) maxOf(top + unit * 0.25f, minOf(bottom - newsMin - margin * 0.6f, top + (bottom - top) * 0.45f)) else bottom
            noticeCard = panelPainter.drawNotices(canvas, RectF(area.left + margin, top, right, noticeBottom), unit, panels, now)
            if (withNews) {
                val newsTop = (noticeCard?.bottom ?: top) + margin * 0.6f
                if (bottom - newsTop >= newsMin) newsBox = RectF(area.left + margin, newsTop, right, bottom)
            }
        }
        newsBox?.let { newsPainter.drawCard(canvas, it, unit) }
        return CarHitTargets(playPause = playCard, notices = noticeCard, rail = railButtons, news = newsBox, navigation = navCard)
    }

    /** Header and the article inside the card drawn by [draw] (called every scroll frame). */
    fun drawNews(canvas: android.graphics.Canvas, box: RectF, height: Int, width: Int, article: NewsArticle?, position: String, offset: Float, placeholder: String?, progress: Float = -1f) =
        newsPainter.drawContent(canvas, box, unit(width, height, box), article, position, offset, placeholder, progress)

    /** Scroll geometry of [article] in [box]: content height and visible height in pixels. */
    fun newsGeometry(box: RectF, height: Int, width: Int, article: NewsArticle): Pair<Float, Float> {
        val unit = unit(width, height, box)
        val area = newsPainter.textArea(box, unit)
        return newsPainter.layout(article, area.width().toInt(), unit).height.toFloat() to area.height()
    }

    // Same unit as [draw]: the content area's shorter side (the card's height is a lower bound).
    private var lastUnit = 0f
    private fun unit(width: Int, height: Int, box: RectF): Float = lastUnit.takeIf { it > 0f } ?: minOf(width, height).toFloat()

    private val shadow = 0x99000000.toInt()
    private val clockPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xFFFFFFFF.toInt()
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFF2F2F2.toInt() }
    private val badgePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }

    /** Clock, date, weather and place from ([left], [top]); returns the bottom of the block. */
    private fun drawInfo(
        canvas: android.graphics.Canvas,
        current: WallpaperFrame,
        left: Float,
        top: Float,
        unit: Float,
        maxWidth: Float,
        density: Float,
        celsius: Double?,
    ): Float {
        var y = top + unit * 0.24f
        clockPaint.textSize = unit * 0.2f
        textPaint.textSize = unit * 0.06f
        badgePaint.textSize = unit * 0.05f
        badgePaint.color = CarAccent.color
        listOf(clockPaint, textPaint, badgePaint).forEach { it.setShadowLayer(4f * density, 0f, 1f * density, shadow) }
        fun fit(text: String, paint: Paint) =
            android.text.TextUtils.ellipsize(text, android.text.TextPaint(paint), maxWidth, android.text.TextUtils.TruncateAt.END).toString()

        val now = ZonedDateTime.now()
        val clock = now.format(DateTimeFormatter.ofPattern(if (DateFormat.is24HourFormat(context)) "HH:mm" else "h:mm"))
        canvas.drawText(clock, left, y, clockPaint)
        y += unit * 0.09f
        canvas.drawText(fit(now.format(DateTimeFormatter.ofLocalizedDate(FormatStyle.FULL)), textPaint), left, y, textPaint)

        val state = current.state
        y += unit * 0.085f
        val sky = context.getString(DriveDeckLabels.of(state.sky))
        val freshness = context.getString(DriveDeckLabels.of(state.weatherFreshness))
        val line = when {
            state.weatherFreshness == WeatherFreshness.UNAVAILABLE ->
                context.getString(R.string.drivedeck_weather) + ": " + freshness
            celsius != null && state.weatherFreshness != WeatherFreshness.DEMO ->
                celsius.roundToInt().toString() + "°C  " + sky + " (" + freshness + ")"
            else -> "$sky ($freshness)"
        }
        canvas.drawText(fit(line, textPaint), left, y, textPaint)
        y += unit * 0.075f
        canvas.drawText(fit(SceneNames.of(state.scene.id), textPaint), left, y, textPaint)
        if (state.isDemo) {
            y += unit * 0.075f
            canvas.drawText(context.getString(R.string.drivedeck_demo_badge), left, y, badgePaint)
        }
        return y + unit * 0.03f
    }
}

/**
 * Width of the band on the right that Android Auto may cover with its floating action strip
 * (DriveDeck keeps one icon there, two on hosts without surface taps; ~64 dp each + margins). The host's reported stable
 * area did not exclude it in the Corolla test, so DriveDeck keeps this band free itself.
 */
internal fun carReservedRight(width: Int, dpi: Int, hostActions: Int = 1): Int =
    ((hostActions * 64f + 32f) * dpi.coerceAtLeast(120) / 160f).toInt().coerceAtMost(width / 4)

/**
 * The part of the surface the driver sees. A visible area narrower or shorter than 80% of the
 * surface is a split-screen card and is used; otherwise the whole surface (the host's top
 * inset and its button column do not count: that band is shown and used).
 */
internal fun carViewport(width: Int, height: Int, visible: Rect?): Rect {
    val v = visible?.takeIf { !it.isEmpty } ?: return Rect(0, 0, width, height)
    val narrow = v.width() < width * 0.8f
    val short = v.bottom < height * 0.8f
    return Rect(
        if (narrow) v.left.coerceIn(0, width - 1) else 0,
        0,
        if (narrow) v.right.coerceIn(1, width) else width,
        if (short) v.bottom.coerceIn(1, height) else height,
    )
}
