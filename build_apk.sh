#!/bin/bash
# Build APK Stickman Kabel tanpa Gradle: aapt2 -> javac -> d8 -> zipalign -> apksigner
# Butuh: JDK 17, Android SDK (build-tools 34.0.0, platform android-34), keystore debug sendiri.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
SDK="${ANDROID_SDK:-$HOME/Android/Sdk}"
BT="$SDK/build-tools/34.0.0"
AJAR="$SDK/platforms/android-34/android.jar"
PROJ="$ROOT/apk-project"
BUILD="$ROOT/apk-build"
OUT="$ROOT/stickman-kabel-v3.apk"
KEYSTORE="${KEYSTORE:-$ROOT/debug.keystore}"
KS_PASS="${KS_PASS:-android}"
export PATH="${JAVA_HOME:+$JAVA_HOME/bin:}$BT:$PATH"

if [ ! -f "$KEYSTORE" ]; then
  echo "Keystore tidak ditemukan: $KEYSTORE"
  echo "Buat sekali dengan:"
  echo "  keytool -genkeypair -keystore debug.keystore -alias androiddebugkey \\"
  echo "    -storepass android -keypass android -dname \"CN=Android Debug\" \\"
  echo "    -keyalg RSA -keysize 2048 -validity 10000"
  exit 1
fi

# Sinkronkan game terbaru ke assets APK
cp "$ROOT/index.html" "$PROJ/app/src/main/assets/index.html"

rm -rf "$BUILD"
mkdir -p "$BUILD/gen" "$BUILD/classes" "$BUILD/dex"
cd "$BUILD"
echo "== aapt2 compile =="
"$BT/aapt2" compile --dir "$PROJ/app/src/main/res" -o compiled.zip
echo "== aapt2 link =="
"$BT/aapt2" link -o app.unaligned.apk -I "$AJAR" \
  --manifest "$PROJ/app/src/main/AndroidManifest.xml" \
  --java gen compiled.zip
echo "== javac =="
javac --release 8 -encoding UTF-8 -cp "$AJAR" -d classes \
  "$PROJ/app/src/main/java/com/muse/stickmankabel/MainActivity.java" \
  gen/com/muse/stickmankabel/R.java
echo "== jar + d8 =="
jar cf classes.jar -C classes .
"$BT/d8" --lib "$AJAR" --output dex classes.jar
echo "== pack dex + asset =="
python3 - "$BUILD/app.unaligned.apk" "$BUILD/dex/classes.dex" "$PROJ/app/src/main/assets/index.html" <<'EOF'
import sys, zipfile
apk, dex, asset = sys.argv[1], sys.argv[2], sys.argv[3]
with zipfile.ZipFile(apk, "a", zipfile.ZIP_DEFLATED) as z:
    z.write(dex, "classes.dex")
    z.write(asset, "assets/index.html")
print("packed classes.dex + assets/index.html")
EOF
echo "== zipalign + sign =="
"$BT/zipalign" -f 4 app.unaligned.apk app.aligned.apk
"$BT/apksigner" sign --ks "$KEYSTORE" \
  --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
  --out "$OUT" app.aligned.apk
echo "== verify =="
"$BT/apksigner" verify --verbose "$OUT"
"$BT/aapt2" dump badging "$OUT" | head -3
ls -l "$OUT"
echo BUILD DONE
