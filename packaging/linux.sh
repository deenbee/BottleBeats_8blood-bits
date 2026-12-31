#!/bin/bash
# Compila Bottle Beats y arma el AppImage para la maquina donde corre (x86_64 o aarch64).
# Necesita clang 19+, blood, curl, unzip y los paquetes de desarrollo que instala .github/workflows/build.yml
set -euo pipefail
cd "$(dirname "$0")/.."
arch=$(uname -m)
case "$arch" in
  x86_64)  wgpu=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a; tool=ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0; cpu=x86-64 ;;
  aarch64) wgpu=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a; tool=f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158; cpu=generic ;;
  *) echo "arquitectura sin soporte: $arch"; exit 1 ;;
esac
mkdir -p build dist
get() { [ -f "$2" ] || curl -sfL -o "$2" "$1"; echo "$3  $2" | sha256sum -c -; }
get "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-$arch-release.zip" build/wgpu.zip "$wgpu"
get "https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-$arch.AppImage" build/appimagetool "$tool"
unzip -qo build/wgpu.zip -d build/wgpu
prefix="$PWD/build/wgpu"
cat > build/wgpu-clang <<W
#!/bin/sh
exec ${CLANG:-clang} -DUI_LINUX_HAS_WGPU=1 -I"$prefix/include" -L"$prefix/lib" "\$@"
W
chmod +x build/wgpu-clang build/appimagetool
BLOOD_CPU=$cpu BLOOD_CC="$PWD/build/wgpu-clang" blood build beats.main -o beats

app=build/AppDir
rm -rf "$app"
mkdir -p "$app/usr/bin" "$app/usr/lib"
cp beats "$app/usr/bin/"
# lo que no trae cualquier escritorio; el resto (ALSA, Wayland, X11, fuentes, Vulkan) es del sistema
cp "$prefix/lib/libwgpu_native.so" "$app/usr/lib/"
export LD_LIBRARY_PATH="$prefix/lib"
for l in $(ldd beats | awk '/libxkbcommon|libxcb-randr/ {print $3}'); do cp -L "$l" "$app/usr/lib/"; done
cp assets/bottlebeats.png "$app/bottlebeats.png"
cat > "$app/bottlebeats.desktop" <<'D'
[Desktop Entry]
Type=Application
Name=Bottle Beats 8blood-bits
Comment=NES step sequencer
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
unset LD_LIBRARY_PATH
APPIMAGE_EXTRACT_AND_RUN=1 ARCH=$arch build/appimagetool --no-appstream "$app" "dist/BottleBeats-8blood-bits-$arch.AppImage"
