package org.opencarproject.launcher.presentation.settings

import android.content.Intent
import android.net.Uri
import android.provider.Settings
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.opencarproject.launcher.R
import org.opencarproject.launcher.car.CarApp
import org.opencarproject.launcher.car.CarApps
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.data.source.DriveDeckPreferences
import org.opencarproject.launcher.shizuku.PlayInstaller
import org.opencarproject.launcher.shizuku.ShizukuBridge
import org.opencarproject.launcher.shizuku.ShizukuStatus
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import org.opencarproject.launcher.projection.ScreenProjection
import rikka.shizuku.Shizuku

private const val ANDROID_AUTO = "com.google.android.projection.gearhead"
private const val SHIZUKU = "moe.shizuku.privileged.api"

/** Android Auto: how DriveDeck appears there, which phone apps it offers, Shizuku setup. */
@Composable
fun DriveDeckCarSettingsSection() {
    val context = LocalContext.current
    val prefs = remember { DriveDeckPreferences(context) }
    val settings by prefs.flow.collectAsState(initial = DriveDeckSettings())
    val scope = rememberCoroutineScope()
    var status by remember { mutableStateOf(ShizukuBridge.status()) }
    var message by remember { mutableStateOf<String?>(null) }
    var picking by remember { mutableStateOf(false) }
    var confirmReinstall by remember { mutableStateOf(false) }
    val fromPlay = remember(status, message) { PlayInstaller.isFromPlay(context) }

    // A DriveDeck update from a file resets the installer and Android Auto hides the app again:
    // restore it here too (the update receiver may have run before Shizuku was up).
    LaunchedEffect(status) {
        if (status == ShizukuStatus.READY && PlayInstaller.repairIfNeeded(context)) {
            message = context.getString(R.string.drivedeck_shizuku_play_started)
        }
    }

    // Shizuku tells us when it starts, stops or answers the permission request.
    DisposableEffect(Unit) {
        val update = { status = ShizukuBridge.status() }
        val received = Shizuku.OnBinderReceivedListener { update() }
        val dead = Shizuku.OnBinderDeadListener { update() }
        val result = Shizuku.OnRequestPermissionResultListener { _, _ -> update() }
        runCatching {
            Shizuku.addBinderReceivedListenerSticky(received)
            Shizuku.addBinderDeadListener(dead)
            Shizuku.addRequestPermissionResultListener(result)
        }
        onDispose {
            runCatching {
                Shizuku.removeBinderReceivedListener(received)
                Shizuku.removeBinderDeadListener(dead)
                Shizuku.removeRequestPermissionResultListener(result)
            }
        }
    }

    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        HorizontalDivider()
        Text(stringResource(R.string.drivedeck_aa_title), style = MaterialTheme.typography.titleMedium)
        Hint(stringResource(R.string.drivedeck_aa_desc))
        OutlinedButton(
            onClick = {
                val intent = Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$ANDROID_AUTO"))
                runCatching { context.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
            },
            modifier = Modifier.heightIn(min = 48.dp),
        ) { Text(stringResource(R.string.drivedeck_aa_open)) }

        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.drivedeck_aa_apps), style = MaterialTheme.typography.bodyLarge)
                Hint(stringResource(R.string.drivedeck_aa_apps_count, settings.carApps.size))
            }
            OutlinedButton(onClick = { picking = true }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text(stringResource(R.string.drivedeck_aa_pick))
            }
        }

        Row(Modifier.fillMaxWidth().heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.drivedeck_news), style = MaterialTheme.typography.bodyLarge)
                Hint(stringResource(R.string.drivedeck_news_desc))
            }
            Switch(checked = settings.showNews, onCheckedChange = { v -> scope.launch { prefs.update { it.copy(showNews = v) } } })
        }

        Text(stringResource(R.string.drivedeck_shizuku_title), style = MaterialTheme.typography.titleSmall)
        Hint(stringResource(R.string.drivedeck_shizuku_desc))
        Text(
            stringResource(
                when (status) {
                    ShizukuStatus.NOT_RUNNING -> R.string.drivedeck_shizuku_not_running
                    ShizukuStatus.TOO_OLD -> R.string.drivedeck_shizuku_too_old
                    ShizukuStatus.NO_PERMISSION -> R.string.drivedeck_shizuku_no_permission
                    ShizukuStatus.READY -> R.string.drivedeck_shizuku_ready
                },
            ),
            style = MaterialTheme.typography.bodyMedium,
        )
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            when (status) {
                ShizukuStatus.NO_PERMISSION -> OutlinedButton(
                    onClick = { ShizukuBridge.requestPermission() },
                    modifier = Modifier.heightIn(min = 48.dp),
                ) { Text(stringResource(R.string.drivedeck_shizuku_allow)) }
                ShizukuStatus.NOT_RUNNING, ShizukuStatus.TOO_OLD -> OutlinedButton(
                    onClick = {
                        val launch = context.packageManager.getLaunchIntentForPackage(SHIZUKU)
                            ?: Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$SHIZUKU"))
                        runCatching { context.startActivity(launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                    },
                    modifier = Modifier.heightIn(min = 48.dp),
                ) { Text(stringResource(R.string.drivedeck_shizuku_get)) }
                ShizukuStatus.READY -> Unit
            }
            TextButton(onClick = { status = ShizukuBridge.status() }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text(stringResource(R.string.drivedeck_shizuku_refresh))
            }
        }

        if (status == ShizukuStatus.READY) {
            OutlinedButton(
                onClick = {
                    scope.launch {
                        val commands = ShizukuBridge.setupCommands(context.packageName)
                        val ok = commands.count { ShizukuBridge.run(context, it).ok }
                        message = context.getString(R.string.drivedeck_shizuku_setup_done, ok, commands.size)
                    }
                },
                modifier = Modifier.heightIn(min = 48.dp),
            ) { Text(stringResource(R.string.drivedeck_shizuku_setup)) }
            Hint(stringResource(R.string.drivedeck_shizuku_setup_desc))

            OutlinedButton(onClick = { confirmReinstall = true }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text(stringResource(R.string.drivedeck_shizuku_play))
            }
            Hint(stringResource(R.string.drivedeck_shizuku_play_desc))
            Hint(stringResource(if (fromPlay) R.string.drivedeck_install_play else R.string.drivedeck_install_file))
        }
        if (status != ShizukuStatus.READY && !fromPlay) Hint(stringResource(R.string.drivedeck_install_file_no_shizuku))
        if (status != ShizukuStatus.READY) MirrorFallbackSettings()
        message?.let { Text(it, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.primary) }
        Hint(stringResource(R.string.drivedeck_origin))
        HorizontalDivider()
    }

    if (picking) {
        AppPickerDialog(
            selected = settings.carApps,
            onDismiss = { picking = false },
            onConfirm = { chosen ->
                picking = false
                scope.launch { prefs.update { it.copy(carApps = chosen) } }
            },
        )
    }

    if (confirmReinstall) {
        AlertDialog(
            onDismissRequest = { confirmReinstall = false },
            title = { Text(stringResource(R.string.drivedeck_shizuku_play)) },
            text = { Text(stringResource(R.string.drivedeck_shizuku_play_confirm)) },
            confirmButton = {
                TextButton(onClick = {
                    confirmReinstall = false
                    scope.launch {
                        val apk = context.applicationInfo.sourceDir
                        val result = ShizukuBridge.run(context, ShizukuBridge.markInstalledFromPlayCommand(apk))
                        message = if (result.ok) {
                            PlayInstaller.remember(context)
                            context.getString(R.string.drivedeck_shizuku_play_started)
                        } else {
                            context.getString(R.string.drivedeck_shizuku_play_failed, result.output.trim().take(160))
                        }
                    }
                }) { Text(stringResource(R.string.drivedeck_aa_done)) }
            },
            dismissButton = {
                TextButton(onClick = { confirmReinstall = false }) { Text(stringResource(R.string.drivedeck_cancel)) }
            },
        )
    }
}

/**
 * Shown only while Shizuku is not connected: the fallback that mirrors the phone screen into the
 * car (MediaProjection). Overlay permission is required, the accessibility service is optional.
 */
@Composable
private fun MirrorFallbackSettings() {
    val context = LocalContext.current
    var overlay by remember { mutableStateOf(ScreenProjection.canDrawOverlays(context)) }
    var touch by remember { mutableStateOf(ScreenProjection.touchEnabled(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        overlay = ScreenProjection.canDrawOverlays(context)
        touch = ScreenProjection.touchEnabled(context)
    }
    Text(stringResource(R.string.drivedeck_mirror_title), style = MaterialTheme.typography.titleSmall)
    Hint(stringResource(R.string.drivedeck_mirror_desc))
    PermissionRow(
        title = stringResource(R.string.drivedeck_mirror_overlay),
        subtitle = stringResource(R.string.drivedeck_mirror_overlay_desc),
        granted = overlay,
    ) {
        val intent = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:${context.packageName}"))
        runCatching { context.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
    }
    PermissionRow(
        title = stringResource(R.string.drivedeck_mirror_touch),
        subtitle = stringResource(R.string.drivedeck_mirror_touch_desc),
        granted = touch,
    ) {
        runCatching { context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
    }
}

@Composable
private fun PermissionRow(title: String, subtitle: String, granted: Boolean, onEnable: () -> Unit) {
    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Hint(subtitle)
        }
        if (granted) {
            Text(stringResource(R.string.drivedeck_mirror_on), color = MaterialTheme.colorScheme.primary)
        } else {
            OutlinedButton(onClick = onEnable, modifier = Modifier.heightIn(min = 48.dp)) {
                Text(stringResource(R.string.drivedeck_mirror_enable))
            }
        }
    }
}

@Composable
private fun Hint(text: String) {
    Text(text, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

/** Checklist of all launchable apps; order of choice = order on the car screen. */
@Composable
private fun AppPickerDialog(selected: List<String>, onDismiss: () -> Unit, onConfirm: (List<String>) -> Unit) {
    val context = LocalContext.current
    var apps by remember { mutableStateOf<List<CarApp>>(emptyList()) }
    val chosen = remember { mutableStateListOf<String>().apply { addAll(selected) } }
    LaunchedEffect(Unit) { apps = withContext(Dispatchers.IO) { CarApps.launchable(context) } }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(stringResource(R.string.drivedeck_aa_apps)) },
        text = {
            LazyColumn(Modifier.heightIn(max = 420.dp)) {
                items(apps, key = { it.component.flattenToString() }) { app ->
                    val key = app.component.flattenToString()
                    val checked = key in chosen
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .heightIn(min = 48.dp)
                            .clickable { if (checked) chosen.remove(key) else chosen.add(key) }
                            .padding(horizontal = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Checkbox(checked = checked, onCheckedChange = null)
                        Text(app.label, modifier = Modifier.padding(start = 12.dp))
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = { onConfirm(chosen.toList()) }) { Text(stringResource(R.string.drivedeck_aa_done)) } },
        dismissButton = { TextButton(onClick = onDismiss) { Text(stringResource(R.string.drivedeck_cancel)) } },
    )
}
