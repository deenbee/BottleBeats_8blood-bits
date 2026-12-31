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
import -window "$win" "$2"          # parada, para comparar con la NES
xdotool key space
sleep 1
timeout 4 parec -d beats.monitor --format=s16le --rate=48000 --channels=1 > /tmp/beats.raw || true
kill -0 $app
python3 - /tmp/beats.raw "$2" "$(dirname "$0")/ref_stop.png" <<'P'
import array, sys
from PIL import Image
a = array.array("h", open(sys.argv[1], "rb").read())
peak = max(map(abs, a)) / 32768 if a else 0
im, ref = (Image.open(p).convert("RGB") for p in sys.argv[2:4])
k = min(im.width / 256, im.height / 240)
x0, y0 = (im.width - 256 * k) / 2, (im.height - 240 * k) / 2
bad = 0
for y in range(224):          # las dos filas de abajo son la ayuda de la PC
    for x in range(256):
        p, q = im.getpixel((int(x0 + (x + .5) * k), int(y0 + (y + .5) * k))), ref.getpixel((x, y))
        bad += max(abs(m - n) for m, n in zip(p, q)) > 48
print(f"nivel grabado {peak:.3f} en {len(a) / 48000:.1f} s; ventana {im.size}, {bad} de {256 * 224} pixeles distintos de la NES")
assert peak > 0.05, "no sale sonido"
assert bad < 256 * 224 // 100, "la ventana no muestra la pantalla de la NES"
P
