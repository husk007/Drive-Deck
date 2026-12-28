#!/usr/bin/env python3
"""Apply Drive Deck additions to a pinned checkout of Open Car Project.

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
    # In-app updates come from Drive Deck's own releases (upstream APKs are another app).
    replace_once(
        prefix / "data/source/UpdateSource.kt",
        '"https://api.github.com/repos/maldos23/open-car-project/releases/latest"',
        '"https://api.github.com/repos/husk007/Drive-Deck/releases/latest"',
    )
    # With Shizuku the update installs with the Play Store as installer, so Android Auto keeps
    # listing Drive Deck; otherwise Android's own installer as upstream does.
    replace_once(
        prefix / "data/source/UpdateSource.kt",
        "    suspend fun install(context: Context, release: AppRelease): Boolean = withContext(Dispatchers.IO) {\n",
        "    suspend fun install(context: Context, release: AppRelease): Boolean =\n"
        "        org.opencarproject.launcher.shizuku.PlayInstaller.installUpdate(context, release.apkUrl)\n"
        "            ?: withContext(Dispatchers.IO) {\n",
    )
    # Android Auto + Shizuku settings, always visible (not tied to the background choice).
    replace_once(
        prefix / "presentation/settings/SettingsSheet.kt",
        "            // Only applies to the gradient.\n",
        "            DriveDeckCarSettingsSection()\n"
        "            // Only applies to the gradient.\n",
    )
    gradle = upstream / "app/build.gradle.kts"
    replace_once(
        gradle,
        '    implementation("dev.mobile:dadb:1.2.10")\n',
        '    implementation("dev.mobile:dadb:1.2.10")\n\n'
        '    // DriveDeck: Android Auto (Car App Library), Shizuku (shell rights without root).\n'
        '    implementation("androidx.car.app:app:1.7.0")\n'
        '    implementation("dev.rikka.shizuku:api:13.1.5")\n'
        '    implementation("dev.rikka.shizuku:provider:13.1.5")\n'
        '    implementation("org.lsposed.hiddenapibypass:hiddenapibypass:6.1")\n'
        '    // Lenient RSS/HTML parsing for the local news on the car screen.\n'
        '    implementation("org.jsoup:jsoup:1.17.2")\n',
    )
    replace_once(gradle, "        compose = true\n", "        compose = true\n        aidl = true\n")
    # One stable DriveDeck signature for every build (local and CI), so updates install in place.
    replace_once(
        gradle,
        "    signingConfigs {\n",
        "    signingConfigs {\n"
        '        create("drivedeckDev") {\n'
        '            storeFile = rootProject.file("signing/drivedeck-dev.jks")\n'
        '            storePassword = "drivedeck-dev"\n'
        '            keyAlias = "drivedeck"\n'
        '            keyPassword = "drivedeck-dev"\n'
        "        }\n",
    )
    replace_once(
        gradle,
        "    buildTypes {\n        release {\n"
        '            signingConfigs.findByName("release")?.let { signingConfig = it }\n',
        "    buildTypes {\n"
        '        debug { signingConfig = signingConfigs.getByName("drivedeckDev") }\n'
        "        release {\n"
        '            signingConfig = signingConfigs.findByName("release") ?: signingConfigs.getByName("drivedeckDev")\n',
    )
    manifest = upstream / "app/src/main/AndroidManifest.xml"
    replace_once(
        manifest,
        "    <application\n",
        "    <!-- DriveDeck: Android Auto navigation-category app with its own drawing surface. -->\n"
        '    <uses-permission android:name="androidx.car.app.NAVIGATION_TEMPLATES" />\n'
        '    <uses-permission android:name="androidx.car.app.ACCESS_SURFACE" />\n'
        "    <!-- DriveDeck: phone screen in the car without Shizuku (MediaProjection fallback). -->\n"
        '    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />\n'
        '    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION" />\n\n'
        "    <application\n",
    )
    replace_once(
        manifest,
        "    </application>\n\n</manifest>",
        "        <!-- DriveDeck: Android Auto app (Car App Library). -->\n"
        '        <meta-data android:name="com.google.android.gms.car.application" android:resource="@xml/automotive_app_desc" />\n'
        '        <meta-data android:name="androidx.car.app.minCarApiLevel" android:value="1" />\n'
        "        <service\n"
        '            android:name="org.opencarproject.launcher.car.DriveDeckCarAppService"\n'
        '            android:exported="true"\n'
        '            android:icon="@mipmap/ic_launcher"\n'
        '            android:label="@string/app_name">\n'
        "            <intent-filter>\n"
        '                <action android:name="androidx.car.app.CarAppService" />\n'
        '                <category android:name="androidx.car.app.category.NAVIGATION" />\n'
        "            </intent-filter>\n"
        "        </service>\n"
        "        <!-- DriveDeck: fallback without Shizuku - screen-recording consent, projection service, touch. -->\n"
        "        <activity\n"
        '            android:name="org.opencarproject.launcher.projection.ProjectionConsentActivity"\n'
        '            android:excludeFromRecents="true"\n'
        '            android:exported="false"\n'
        '            android:launchMode="singleTop"\n'
        '            android:taskAffinity=""\n'
        '            android:theme="@android:style/Theme.Translucent.NoTitleBar" />\n'
        "        <service\n"
        '            android:name="org.opencarproject.launcher.projection.ProjectionService"\n'
        '            android:exported="false"\n'
        '            android:foregroundServiceType="mediaProjection" />\n'
        "        <service\n"
        '            android:name="org.opencarproject.launcher.projection.DriveDeckTouchService"\n'
        '            android:exported="true"\n'
        '            android:label="@string/drivedeck_touch_service_label"\n'
        '            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE">\n'
        "            <intent-filter>\n"
        '                <action android:name="android.accessibilityservice.AccessibilityService" />\n'
        "            </intent-filter>\n"
        "            <meta-data\n"
        '                android:name="android.accessibilityservice"\n'
        '                android:resource="@xml/drivedeck_touch_service" />\n'
        "        </service>\n"
        "        <!-- DriveDeck: after an update, keep the Play Store as installer (Android Auto menu). -->\n"
        "        <receiver\n"
        '            android:name="org.opencarproject.launcher.shizuku.PackageReplacedReceiver"\n'
        '            android:exported="false">\n'
        "            <intent-filter>\n"
        '                <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />\n'
        "            </intent-filter>\n"
        "        </receiver>\n"
        "        <!-- DriveDeck: Shizuku hands its binder to DriveDeck through this provider. -->\n"
        "        <provider\n"
        '            android:name="rikka.shizuku.ShizukuProvider"\n'
        '            android:authorities="${applicationId}.shizuku"\n'
        '            android:enabled="true"\n'
        '            android:exported="true"\n'
        '            android:multiprocess="false"\n'
        '            android:permission="android.permission.INTERACT_ACROSS_USERS_FULL" />\n'
        "    </application>\n\n</manifest>",
    )
    # Polish in the in-app language picker (translations: overlay res/values-pl/strings.xml).
    replace_once(prefix / "core/model/Enums.kt", '    FR("fr"),\n}', '    FR("fr"),\n    PL("pl"),\n}')
    replace_once(
        prefix / "presentation/settings/SettingsSheet.kt",
        "                    AppLanguage.FR to stringResource(R.string.language_fr),\n",
        "                    AppLanguage.FR to stringResource(R.string.language_fr),\n"
        "                    AppLanguage.PL to stringResource(R.string.language_pl),\n",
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
        '            <!-- DriveDeck: also listed as a normal app in the phone app drawer. -->\n'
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
    # Drive Deck's own version (VERSION file): name for releases and the in-app update check,
    # code always above upstream's so it installs over every earlier Drive Deck build.
    version = (repo / "VERSION").read_text(encoding="utf-8").strip()
    major, minor, patch = (int(part) for part in version.split("."))
    replace_once(upstream / "app/build.gradle.kts", "versionCode = 34\n", f"versionCode = {major * 10000 + minor * 100 + patch}\n")
    replace_once(upstream / "app/build.gradle.kts", 'versionName = "0.18.0"\n', f'versionName = "{version}"\n')
    replace_once(
        upstream / "app/src/main/res/values/strings.xml",
        '<string name="app_name" translatable="false">Open Car Project</string>',
        '<string name="app_name" translatable="false">Drive Deck</string>',
    )
    replace_once(
        upstream / "settings.gradle.kts",
        'rootProject.name = "open-car-project"',
        'rootProject.name = "drivedeck"',
    )
    print("Applied Drive Deck overlay to", upstream)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    apply(args.upstream.resolve())
