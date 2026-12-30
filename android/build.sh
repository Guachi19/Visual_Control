#!/usr/bin/env bash
# Interrumpe la construcción ante errores o variables sin definir.
set -eu
# Restringe los permisos de los archivos nuevos al usuario que compila.
umask 077
cd "$(dirname "$0")"
# Resuelve las herramientas y la plataforma del SDK para compilar los recursos.
sdk=${ANDROID_HOME:?}
tools=${TOOLS:-$sdk/build-tools/35.0.0}
jar="$sdk/platforms/android-35/android.jar"
mkdir -p build/classes build/res/drawable-nodpi
cp ../frontend/Logo.png build/res/drawable-nodpi/brand.png
"$tools/aapt2" compile --dir build/res -o build/brand.zip
"$tools/aapt2" compile --dir res -o build/resources.zip
# El enlazador incorpora el manifiesto y genera los identificadores de recursos que usa Java.
"$tools/aapt2" link --java build -I "$jar" --manifest AndroidManifest.xml -o build/base.apk build/resources.zip build/brand.zip
if [ -n "${ECJ:-}" ]; then
 java -jar "$ECJ" -8 -proc:none -warn:none -bootclasspath "$jar:$tools/core-lambda-stubs.jar" -d build/classes *.java build/co/visualcontrol/mobile/R.java
else
 javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$jar:$tools/core-lambda-stubs.jar" -d build/classes *.java build/co/visualcontrol/mobile/R.java
fi
# D8 transforma las clases en instrucciones DEX para el entorno de Android.
"$tools/d8" --min-api 26 --lib "$jar" --output build build/classes/co/visualcontrol/mobile/*.class
(cd build && zip -q base.apk classes.dex)
# Alinea el contenido antes de firmar para no invalidar la firma después.
"$tools/zipalign" -f 4 build/base.apk build/aligned.apk
# Una distribución nunca debe inventar otra clave si falta el almacén privado.
# En distribución es obligatorio proporcionar la clave propia. La otra ruta usa una identidad de
# desarrollo.
if [ "${VC_RELEASE:-0}" = 1 ] || [ -n "${VC_KEYSTORE:-}" ]; then
 : "${VC_KEYSTORE:?Indica el almacén de firma existente}"
 : "${VC_PASS:?Falta la contraseña del almacén privado}"
 ks=$VC_KEYSTORE
 [ -f "$ks" ] || { echo "No se encuentra la clave de distribución." >&2; exit 1; }
else
 ks="$HOME/.vc-debug.p12"
 export VC_PASS=${VC_PASS:-android}
 echo "Compilación de desarrollo. No distribuir." >&2
 if [ ! -f "$ks" ]; then
  keytool -genkeypair -alias vc -keystore "$ks" -storepass:env VC_PASS -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Visual Control Development"
 fi
fi
"$tools/apksigner" sign --ks "$ks" --ks-pass env:VC_PASS --out build/signed.apk build/aligned.apk
# Comprueba la firma antes de entregar al usuario el archivo definitivo.
"$tools/apksigner" verify --verbose --print-certs build/signed.apk
mv -f build/signed.apk build/VisualControl.apk
if [ -f build/signed.apk.idsig ]; then mv -f build/signed.apk.idsig build/VisualControl.apk.idsig; fi
