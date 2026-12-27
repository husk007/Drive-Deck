package org.opencarproject.launcher.presentation.settings

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.ArrowDropDown
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch
import org.opencarproject.launcher.R
import org.opencarproject.launcher.core.pure.DayPhase
import org.opencarproject.launcher.core.pure.DriveDeckSettings
import org.opencarproject.launcher.core.pure.Holiday
import org.opencarproject.launcher.core.pure.RegionResolver
import org.opencarproject.launcher.core.pure.SceneNames
import org.opencarproject.launcher.core.pure.Season
import org.opencarproject.launcher.core.pure.SkyCondition
import org.opencarproject.launcher.data.source.DriveDeckPreferences
import org.opencarproject.launcher.presentation.background.DriveDeckLabels

/** DriveDeck wallpaper options, shown under the background choice when "Regional" is active. */
@Composable
fun DriveDeckSettingsSection() {
    val context = LocalContext.current
    val prefs = remember { DriveDeckPreferences(context) }
    val settings by prefs.flow.collectAsState(initial = DriveDeckSettings())
    val scope = rememberCoroutineScope()
    val update: ((DriveDeckSettings) -> DriveDeckSettings) -> Unit = { t -> scope.launch { prefs.update(t) } }
    val auto = stringResource(R.string.drivedeck_auto)

    Column(Modifier.padding(start = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        HorizontalDivider()
        Text(stringResource(R.string.drivedeck_section_title), style = MaterialTheme.typography.titleMedium)

        val scenes = listOf<Pair<String?, String>>(null to stringResource(R.string.drivedeck_scene_auto)) +
            RegionResolver.ALL_SCENES.map { it.id to SceneNames.of(it.id) }.sortedBy { it.second }
        DropdownRow(stringResource(R.string.drivedeck_scene), scenes, settings.manualSceneId) { id ->
            update { it.copy(manualSceneId = id) }
        }
        Hint(stringResource(R.string.drivedeck_scene_desc))
        SwitchLine(
            stringResource(R.string.drivedeck_artwork),
            stringResource(R.string.drivedeck_artwork_desc),
            settings.useArtwork,
        ) { v -> update { it.copy(useArtwork = v) } }
        SwitchLine(
            stringResource(R.string.drivedeck_festive),
            stringResource(R.string.drivedeck_festive_desc),
            settings.showFestive,
        ) { v -> update { it.copy(showFestive = v) } }

        Text(stringResource(R.string.drivedeck_demo_title), style = MaterialTheme.typography.titleSmall)
        Hint(stringResource(R.string.drivedeck_demo_desc))
        DropdownRow(
            stringResource(R.string.drivedeck_day_phase),
            listOf<Pair<DayPhase?, String>>(null to auto) + DayPhase.entries.map { it to stringResource(DriveDeckLabels.of(it)) },
            settings.demoDayPhase,
        ) { v -> update { it.copy(demoDayPhase = v) } }
        DropdownRow(
            stringResource(R.string.drivedeck_season),
            listOf<Pair<Season?, String>>(null to auto) + Season.entries.map { it to stringResource(DriveDeckLabels.of(it)) },
            settings.demoSeason,
        ) { v -> update { it.copy(demoSeason = v) } }
        DropdownRow(
            stringResource(R.string.drivedeck_weather),
            listOf<Pair<SkyCondition?, String>>(null to auto) +
                SkyCondition.entries.filter { it != SkyCondition.UNKNOWN }.map { it to stringResource(DriveDeckLabels.of(it)) },
            settings.demoSky,
        ) { v -> update { it.copy(demoSky = v) } }
        DropdownRow(
            stringResource(R.string.drivedeck_holiday),
            listOf<Pair<Holiday?, String>>(null to auto) + Holiday.entries.map { it to stringResource(DriveDeckLabels.of(it)) },
            settings.demoHoliday,
        ) { v -> update { it.copy(demoHoliday = v) } }
        if (settings.isDemo) {
            TextButton(onClick = { update { it.withoutDemo() } }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text(stringResource(R.string.drivedeck_demo_reset))
            }
        }

        SwitchLine(
            stringResource(R.string.drivedeck_diagnostics),
            stringResource(R.string.drivedeck_diagnostics_desc),
            settings.showDiagnostics,
        ) { v -> update { it.copy(showDiagnostics = v) } }
        HuskMark()
        HorizontalDivider()
    }
}

@Composable
private fun SwitchLine(title: String, subtitle: String, checked: Boolean, onChange: (Boolean) -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .toggleable(value = checked, role = Role.Switch, onValueChange = onChange),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Hint(subtitle)
        }
        Switch(checked = checked, onCheckedChange = null)
    }
}

@Composable
private fun Hint(text: String) {
    Text(text, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

/** Label + button that opens a list; long lists (all scenes) scroll inside the menu. */
@Composable
private fun <T> DropdownRow(title: String, options: List<Pair<T, String>>, selected: T, onSelect: (T) -> Unit) {
    var open by rememberSaveable { mutableStateOf(false) }
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(title, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
        Box {
            OutlinedButton(onClick = { open = true }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text(
                    options.firstOrNull { it.first == selected }?.second ?: options.first().second,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Icon(Icons.Rounded.ArrowDropDown, contentDescription = null)
            }
            DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
                options.forEach { (value, label) ->
                    DropdownMenuItem(
                        text = { Text(label) },
                        onClick = {
                            open = false
                            onSelect(value)
                        },
                        modifier = Modifier.heightIn(min = 48.dp),
                    )
                }
            }
        }
    }
}
