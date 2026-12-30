#!/usr/bin/env bash
# Detiene la compilación ante errores y variables sin definir.
set -eu
# Restringe el acceso a los archivos nuevos al usuario actual.
umask 077
# Trabaja desde la carpeta del propio script.
cd "$(dirname "$0")"
# Exige que ANDROID_HOME apunte al SDK.
sdk=${ANDROID_HOME:?}
# Elige la ruta de las herramientas con la versión 35.0.0 como alternativa.
tools=${TOOLS:-$sdk/build-tools/35.0.0}
# Localiza las clases de Android 35.
jar="$sdk/platforms/android-35/android.jar"
# Prepara las carpetas de las clases y el logo.
mkdir -p build/classes build/res/drawable-nodpi
# Copia la marca con el nombre que espera Android.
cp ../frontend/Logo.png build/res/drawable-nodpi/brand.png
# Compila la imagen en un archivo de recursos.
"$tools/aapt2" compile --dir build/res -o build/brand.zip
# Compila el resto de los recursos XML.
"$tools/aapt2" compile --dir res -o build/resources.zip
# Enlaza el manifiesto y genera los identificadores Java.
"$tools/aapt2" link --java build -I "$jar" --manifest AndroidManifest.xml -o build/base.apk build/resources.zip build/brand.zip
# Comprueba si se proporcionó el compilador Eclipse.
if [ -n "${ECJ:-}" ]; then
 # Usa Eclipse y guarda las clases en build/classes.
 java -jar "$ECJ" -8 -proc:none -warn:none -bootclasspath "$jar:$tools/core-lambda-stubs.jar" -d build/classes *.java build/co/visualcontrol/mobile/R.java
# En caso contrario usa el compilador del JDK.
else
 # Compila las fuentes para Java 8 y guarda los archivos de clase.
 javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$jar:$tools/core-lambda-stubs.jar" -d build/classes *.java build/co/visualcontrol/mobile/R.java
# Reúne ambas rutas de compilación.
fi
# D8 traduce las clases al formato DEX desde API 26.
"$tools/d8" --min-api 26 --lib "$jar" --output build build/classes/co/visualcontrol/mobile/*.class
# Incorpora classes.dex al paquete dentro de un subproceso.
(cd build && zip -q base.apk classes.dex)
# Alinea los datos a 4 bytes antes de firmar.
"$tools/zipalign" -f 4 build/base.apk build/aligned.apk
# Una distribución nunca debe inventar otra clave si falta el almacén privado.
# Elige la firma de distribución si se pidió o se indicó un almacén.
if [ "${VC_RELEASE:-0}" = 1 ] || [ -n "${VC_KEYSTORE:-}" ]; then
 # Detiene el proceso si falta la ruta del almacén.
 : "${VC_KEYSTORE:?Indica el almacén de firma existente}"
 # Exige la contraseña en el entorno.
 : "${VC_PASS:?Falta la contraseña del almacén privado}"
 # Usa la ruta del almacén suministrado.
 ks=$VC_KEYSTORE
 # Interrumpe la compilación si no existe el archivo de firma.
 [ -f "$ks" ] || { echo "No se encuentra la clave de distribución." >&2; exit 1; }
# Para desarrollo admite una clave independiente.
else
 # Define la ruta del almacén de pruebas.
 ks="$HOME/.vc-debug.p12"
 # Usa la contraseña de pruebas si no se indicó otra.
 export VC_PASS=${VC_PASS:-android}
 # Advierte que esta compilación es de uso interno.
 echo "Compilación de desarrollo. No distribuir." >&2
 # Comprueba si hace falta crear la clave local.
 if [ ! -f "$ks" ]; then
  # Genera una clave para las instalaciones de desarrollo.
  keytool -genkeypair -alias vc -keystore "$ks" -storepass:env VC_PASS -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Visual Control Development"
 # Termina la preparación del almacén local.
 fi
# Ambas rutas dejan elegida la clave de firma.
fi
# Firma el APK alineado usando el almacén elegido.
"$tools/apksigner" sign --ks "$ks" --ks-pass env:VC_PASS --out build/signed.apk build/aligned.apk
# Verifica la firma y muestra el certificado utilizado.
"$tools/apksigner" verify --verbose --print-certs build/signed.apk
# Da al APK verificado el nombre de entrega.
mv -f build/signed.apk build/VisualControl.apk
# Conserva la firma auxiliar si se generó.
if [ -f build/signed.apk.idsig ]; then mv -f build/signed.apk.idsig build/VisualControl.apk.idsig; fi
