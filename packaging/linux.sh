#!/bin/bash
# Compila Bottle Beats y arma el AppImage para la maquina donde corre (x86_64 o aarch64).
# Necesita packaging/wgpu.sh, clang 19+, blood, curl, unzip y los paquetes de desarrollo que instala .github/workflows/build.yml
set -euo pipefail
cd "$(dirname "$0")/.."
arch=$(uname -m)
case "$arch" in
  x86_64)  tool=ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0; cpu=x86-64 ;;
  aarch64) tool=f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158; cpu=generic ;;
  *) echo "arquitectura sin soporte: $arch"; exit 1 ;;
esac
mkdir -p build dist
get() { [ -f "$2" ] || curl -sfL -o "$2" "$1"; echo "$3  $2" | sha256sum -c -; }
get "https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-$arch.AppImage" build/appimagetool "$tool"
chmod +x build/appimagetool
[ -f /usr/local/include/webgpu/webgpu.h ] || { echo "falta wgpu-native: corre antes packaging/wgpu.sh"; exit 1; }
# con esto, si falta algo para dibujar la ventana, la compilacion falla en vez de salir sin ventana
printf '#!/bin/sh\nexec %s -DUI_LINUX_HAS_WGPU=1 "$@"\n' "${CLANG:-clang}" > build/wgpu-clang
chmod +x build/wgpu-clang
BLOOD_CPU=$cpu BLOOD_CC="$PWD/build/wgpu-clang" blood build beats.main -o beats

app=build/AppDir
rm -rf "$app"
mkdir -p "$app/usr/bin" "$app/usr/lib"
cp beats "$app/usr/bin/"
mkdir -p "$app/usr/bin/assets"
cp assets/mini.bin "$app/usr/bin/assets/"
# lo que no trae cualquier escritorio; el resto (ALSA, Wayland, X11, fuentes, Vulkan) es del sistema
cp /usr/local/lib/libwgpu_native.so "$app/usr/lib/"
for l in $(ldd beats | awk '/libxkbcommon|libxcb-randr/ {print $3}'); do cp -L "$l" "$app/usr/lib/"; done
cp assets/bottlebeats.png "$app/bottlebeats.png"
cat > "$app/bottlebeats.desktop" <<'D'
[Desktop Entry]
Type=Application
Name=Bottle Beats - 8-Bit Chiptune Studio
Comment=8-Bit Chiptune Studio - Made with Blood
Exec=beats
Icon=bottlebeats
Categories=AudioVideo;Audio;Sequencer;
D
cat > "$app/AppRun" <<'R'
#!/bin/sh
here=$(dirname "$(readlink -f "$0")")
export LD_LIBRARY_PATH="$here/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$here/usr/bin/beats" "$@"
R
chmod +x "$app/AppRun"
ldd "$app/usr/bin/beats"
APPIMAGE_EXTRACT_AND_RUN=1 ARCH=$arch build/appimagetool --no-appstream "$app" "dist/BottleBeats-8-Bit-Chiptune-Studio-$arch.AppImage"
