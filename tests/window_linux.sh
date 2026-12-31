#!/bin/bash
# Abre el programa en una pantalla virtual, pulsa teclas, graba lo que suena y guarda una captura.
# Uso: tests/window_linux.sh PROGRAMA CAPTURA.png     (Xvfb, xdotool, imagemagick, pulseaudio, vulkan por software)
set -euo pipefail
export APPIMAGE_EXTRACT_AND_RUN=1 XDG_RUNTIME_DIR=$(mktemp -d)
unset WAYLAND_DISPLAY
pulseaudio --start --exit-idle-time=-1 --load="module-null-sink sink_name=beats" --load="module-native-protocol-unix"
pactl set-default-sink beats
Xvfb :77 -screen 0 1100x1000x24 & xvfb=$!
export DISPLAY=:77
sleep 1
"$1" & app=$!
trap 'kill $app $xvfb 2>/dev/null || true; pulseaudio --kill || true' EXIT
for _ in $(seq 40); do win=$(xdotool search --name "Bottle Beats" 2>/dev/null | head -1) && [ -n "$win" ] && break; sleep 0.5; done
[ -n "$win" ] || { echo "no abrio la ventana"; exit 1; }
sleep 3
xdotool windowfocus "$win" || true
xdotool key space
sleep 1
timeout 4 parec -d beats.monitor --format=s16le --rate=48000 --channels=1 > /tmp/beats.raw || true
import -window root "$2"
kill -0 $app
python3 - /tmp/beats.raw "$2" <<'P'
import array, sys
from PIL import Image
a = array.array("h", open(sys.argv[1], "rb").read())
peak = max(map(abs, a)) / 32768 if a else 0
im = Image.open(sys.argv[2]).convert("RGB")
red = sum(1 for p in im.getdata() if p[0] > 150 and p[1] < 80 and p[2] < 60)
print(f"nivel grabado {peak:.3f} en {len(a) / 48000:.1f} s, pixeles rojos del titulo y del kick: {red}")
assert peak > 0.05, "no sale sonido"
assert red > 2000, "la ventana no muestra la pantalla"
P
