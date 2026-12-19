#!/bin/sh
# Build DEAD AIR for Fire TV (and any Android TV) without Gradle: aapt2, javac, d8, zipalign, apksigner.
# Output: android/out/dead-air-firetv.apk
# The signing key is android/release.keystore; its password is in android/keystore.properties.
# Keep both: an update must be signed with the same key, or Android refuses to install it over the old one.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
SDK=${ANDROID_HOME:-$HOME/Android/Sdk}
BT=$SDK/build-tools/35.0.0
JAR=$SDK/platforms/android-35/android.jar
VERSION_CODE=${VERSION_CODE:-1}
VERSION_NAME=${VERSION_NAME:-1.0}
B=$HERE/build
rm -rf "$B"; mkdir -p "$B/classes" "$B/dex" "$B/assets/www" "$HERE/out"

# the game, exactly as the web server ships it
cp -r "$HERE/../src/." "$B/assets/www/"
cp "$HERE/../ATTRIBUTION.md" "$B/assets/www/"

# a signing key, once
if [ ! -f "$HERE/release.keystore" ]; then
  PW=$(head -c 18 /dev/urandom | base64 | tr -d '/+=')
  keytool -genkeypair -keystore "$HERE/release.keystore" -alias deadair -keyalg RSA -keysize 3072 \
    -validity 10000 -storepass "$PW" -keypass "$PW" -dname "CN=DEAD AIR" >/dev/null 2>&1
  printf 'storePassword=%s\n' "$PW" > "$HERE/keystore.properties"
  chmod 600 "$HERE/keystore.properties" "$HERE/release.keystore"
fi
PW=$(sed -n 's/^storePassword=//p' "$HERE/keystore.properties")

"$BT/aapt2" compile --dir "$HERE/res" -o "$B/res.zip"
"$BT/aapt2" link -o "$B/base.apk" -I "$JAR" --manifest "$HERE/AndroidManifest.xml" "$B/res.zip" \
  -A "$B/assets" --min-sdk-version 22 --target-sdk-version 34 \
  --version-code "$VERSION_CODE" --version-name "$VERSION_NAME" -0 png
(cd "$HERE/src" && javac -source 11 -target 11 -Xlint:-options -nowarn -cp "$JAR" -d "$B/classes" $(find . -name '*.java'))
(cd "$B/classes" && "$BT/d8" --release --min-api 22 --lib "$JAR" --output "$B/dex" $(find . -name '*.class'))
cp "$B/base.apk" "$B/unsigned.apk"
(cd "$B/dex" && zip -q -u "$B/unsigned.apk" classes.dex)
"$BT/zipalign" -p -f 4 "$B/unsigned.apk" "$B/aligned.apk"
"$BT/apksigner" sign --ks "$HERE/release.keystore" --ks-key-alias deadair --ks-pass "pass:$PW" \
  --out "$HERE/out/dead-air-firetv.apk" "$B/aligned.apk"
"$BT/apksigner" verify "$HERE/out/dead-air-firetv.apk"
ls -l "$HERE/out/dead-air-firetv.apk"
