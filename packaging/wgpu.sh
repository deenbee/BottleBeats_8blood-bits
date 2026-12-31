#!/bin/bash
# Instala wgpu-native v29 en /usr/local, donde lo busca la biblioteca de ventanas de Blood. Usa sudo.
set -euo pipefail
cd "$(dirname "$0")/.."
arch=$(uname -m)
case "$arch" in
  x86_64)  sum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a ;;
  aarch64) sum=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a ;;
  *) echo "arquitectura sin soporte: $arch"; exit 1 ;;
esac
mkdir -p build
curl -sfL -o build/wgpu.zip "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-$arch-release.zip"
echo "$sum  build/wgpu.zip" | sha256sum -c -
unzip -qo build/wgpu.zip -d build/wgpu
sudo mkdir -p /usr/local/include /usr/local/lib
sudo cp -r build/wgpu/include/webgpu /usr/local/include/
sudo cp build/wgpu/lib/libwgpu_native.so /usr/local/lib/
sudo ldconfig
