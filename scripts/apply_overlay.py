#!/usr/bin/env python3
"""Apply DriveDeck additions to a pinned checkout of Open Car Project.

Run from this repository's root: python3 scripts/apply_overlay.py upstream
This fails loudly if upstream changes invalidate any integration marker.
"""
from pathlib import Path
import argparse
import shutil

repo = Path(__file__).resolve().parent.parent

def replace_once(path: Path, old: str, new: str) -> None:
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise RuntimeError(f"Expected exactly one marker in {path}: {old[:70]!r}; found {count}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8")

def apply(upstream: Path) -> None:
    if not (upstream / "app" / "build.gradle.kts").is_file():
        raise RuntimeError("Provide the root folder of the Open Car Project checkout")

    for source in sorted((repo / "overlay").rglob("*")):
        if source.is_file():
            target = upstream / source.relative_to(repo / "overlay")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

    prefix = upstream / "app/src/main/kotlin/org/opencarproject/launcher"
    replace_once(
        prefix / "core/model/Enums.kt",
        "    /** Animated gradient using the theme and accent tones. */\n    GRADIENT,\n",
        "    /** Animated gradient using the theme and accent tones. */\n    GRADIENT,\n\n"
        "    /** DriveDeck: offline thematic landscape picked from the approximate location. */\n    REGIONAL,\n",
    )
    replace_once(
        prefix / "presentation/settings/SettingsSheet.kt",
        "                    BackgroundStyle.GRADIENT to stringResource(R.string.background_gradient),\n",
        "                    BackgroundStyle.GRADIENT to stringResource(R.string.background_gradient),\n"
        "                    BackgroundStyle.REGIONAL to stringResource(R.string.background_regional),\n",
    )
    replace_once(
        prefix / "presentation/settings/SettingsSheet.kt",
        "            // Only applies to the gradient.\n",
        "            // DriveDeck: scene choice, demo overrides and diagnostics for the regional wallpaper.\n"
        "            AnimatedVisibility(settings.background == BackgroundStyle.REGIONAL) {\n"
        "                DriveDeckSettingsSection()\n"
        "            }\n"
        "            // Only applies to the gradient.\n",
    )
    # Upstream releases are another app (different package and signature): never offer them.
    replace_once(
        prefix / "data/source/UpdateSource.kt",
        "    suspend fun latest(): AppRelease? = withContext(Dispatchers.IO) {\n",
        "    suspend fun latest(): AppRelease? = if (DRIVEDECK_NO_UPSTREAM_UPDATES) null else withContext(Dispatchers.IO) {\n",
    )
    replace_once(
        prefix / "data/source/UpdateSource.kt",
        "    const val ACTION_STATUS = ",
        "    /** DriveDeck has no release channel yet; upstream APKs cannot update this package. */\n"
        "    private const val DRIVEDECK_NO_UPSTREAM_UPDATES = true\n"
        "    const val ACTION_STATUS = ",
    )
    screen = prefix / "presentation/launcher/LauncherScreen.kt"
    replace_once(
        screen,
        "import org.opencarproject.launcher.R\n",
        "import org.opencarproject.launcher.R\n"
        "import org.opencarproject.launcher.presentation.background.RegionalWallpaper\n",
    )
    replace_once(
        screen,
        "    LauncherBackground(settings.background, particles = settings.gradientParticles)\n",
        "    if (settings.background == BackgroundStyle.REGIONAL) {\n"
        "        RegionalWallpaper()\n"
        "    } else {\n"
        "        LauncherBackground(settings.background, particles = settings.gradientParticles)\n"
        "    }\n",
    )
    replace_once(
        screen,
        "        BackgroundStyle.SOLID -> Unit\n",
        "        BackgroundStyle.SOLID -> Unit\n"
        "        BackgroundStyle.REGIONAL -> Unit // rendered by RegionalWallpaper above\n",
    )

    replace_once(
        upstream / "app/src/main/AndroidManifest.xml",
        '                <category android:name="android.intent.category.DEFAULT" />\n'
        '            </intent-filter>\n'
        '        </activity>',
        '                <category android:name="android.intent.category.DEFAULT" />\n'
        '            </intent-filter>\n'
        '            <!-- Show DriveDeck in app pickers such as AA Anything. -->\n'
        '            <intent-filter>\n'
        '                <action android:name="android.intent.action.MAIN" />\n'
        '                <category android:name="android.intent.category.LAUNCHER" />\n'
        '            </intent-filter>\n'
        '        </activity>',
    )
    replace_once(
        upstream / "app/build.gradle.kts",
        'applicationId = "org.opencarproject.launcher"',
        'applicationId = "pl.drivedeck.launcher"',
    )
    replace_once(
        upstream / "app/src/main/res/values/strings.xml",
        '<string name="app_name" translatable="false">Open Car Project</string>',
        '<string name="app_name" translatable="false">AA Launcher (DriveDeck)</string>',
    )
    replace_once(
        upstream / "settings.gradle.kts",
        'rootProject.name = "open-car-project"',
        'rootProject.name = "drivedeck"',
    )
    print("Applied DriveDeck overlay to", upstream)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    apply(args.upstream.resolve())
