#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
sdk=${ANDROID_HOME:?}
tools=${TOOLS:-$sdk/build-tools/35.0.0}
jar="$sdk/platforms/android-35/android.jar"
mkdir -p build/classes build/res/drawable-nodpi
cp ../frontend/Logo.png build/res/drawable-nodpi/brand.png
"$tools/aapt2" compile --dir build/res -o build/brand.zip
"$tools/aapt2" compile --dir res -o build/resources.zip
"$tools/aapt2" link --java build -I "$jar" --manifest AndroidManifest.xml -o build/base.apk build/resources.zip build/brand.zip
if [ -n "${ECJ:-}" ]; then
 java -jar "$ECJ" -8 -proc:none -warn:none -bootclasspath "$jar:$tools/core-lambda-stubs.jar" -d build/classes *.java build/co/visualcontrol/mobile/R.java
else
 javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$jar:$tools/core-lambda-stubs.jar" -d build/classes *.java build/co/visualcontrol/mobile/R.java
fi
"$tools/d8" --min-api 26 --lib "$jar" --output build build/classes/co/visualcontrol/mobile/*.class
(cd build && zip -q base.apk classes.dex)
"$tools/zipalign" -f 4 build/base.apk build/aligned.apk
ks=${VC_KEYSTORE:-$HOME/.vc-debug.p12}
export VC_PASS=${VC_PASS:-android}
if [ ! -f "$ks" ]; then
 keytool -genkeypair -alias vc -keystore "$ks" -storepass:env VC_PASS -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Visual Control Development"
fi
"$tools/apksigner" sign --ks "$ks" --ks-pass env:VC_PASS --out build/VisualControl.apk build/aligned.apk
"$tools/apksigner" verify --verbose build/VisualControl.apk
