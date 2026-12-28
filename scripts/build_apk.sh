#!/usr/bin/env bash
# Builds the Drive Deck APK locally: pinned Open Car Project + overlay, unit tests, APK.
# Requirements: git, Python 3, JDK 21, Android SDK with platforms;android-37.0 and
# build-tools;37.0.0 (ANDROID_HOME set or sdk.dir in build/upstream/local.properties).
# Usage: scripts/build_apk.sh [work-dir]   (default: build/upstream inside this repo)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
UPSTREAM_URL="https://github.com/maldos23/open-car-project.git"
UPSTREAM_REF="8551c3406f597ed87b4b93517a564bfa59bb7aad"
WORK="${1:-$ROOT/build/upstream}"

if [ ! -d "$WORK/.git" ]; then
  git clone --quiet "$UPSTREAM_URL" "$WORK"
fi
git -C "$WORK" cat-file -e "$UPSTREAM_REF^{commit}" 2>/dev/null || git -C "$WORK" fetch --quiet origin
# Always start from the pristine pinned source so the overlay applies exactly once.
git -C "$WORK" checkout --quiet --force "$UPSTREAM_REF"
git -C "$WORK" clean -fdq

if [ -n "${ANDROID_HOME:-}" ] && [ ! -f "$WORK/local.properties" ]; then
  echo "sdk.dir=$ANDROID_HOME" > "$WORK/local.properties"
fi

python3 "$ROOT/scripts/apply_overlay.py" "$WORK"
(cd "$WORK" && chmod +x ./gradlew && ./gradlew testDebugUnitTest assembleDebug --console=plain)

VERSION="$(tr -d '[:space:]' < "$ROOT/VERSION")"
APK="$ROOT/build/drive-deck-$VERSION.apk"
mkdir -p "$ROOT/build"
cp "$WORK/app/build/outputs/apk/debug/app-debug.apk" "$APK"
echo
echo "APK: $APK"
sha256sum "$APK"
