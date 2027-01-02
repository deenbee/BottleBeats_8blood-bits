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
sleep 1
xdotool windowfocus "$win" || true
xdotool key z                        # saltea el splash
sleep 3
import -window "$win" "$2"          # parada, para comparar con la NES
xdotool key space
sleep 1
timeout 4 parec -d beats.monitor --format=s16le --rate=48000 --channels=1 > /tmp/beats.raw || true
# clic en la pestana DEM de la columna izquierda
eval "$(xdotool getwindowgeometry --shell "$win" | grep -E '^(WIDTH|HEIGHT)=')"
read -r cx cy < <(python3 -c "k=min($WIDTH/304,$HEIGHT/240); print(int(($WIDTH-304*k)/2+22*k), int(($HEIGHT-240*k)/2+102*k))")
xdotool mousemove --window "$win" "$cx" "$cy" click 1
sleep 1
import -window "$win" "${2%.png}_dem.png"
kill -0 $app
python3 - /tmp/beats.raw "$2" "$(dirname "$0")" <<'P'
import array, sys
from PIL import Image
a = array.array("h", open(sys.argv[1], "rb").read())
peak = max(map(abs, a)) / 32768 if a else 0


def bad(shot, ref, rows):
    """Pixeles de la ventana distintos de la captura de la NES, en esas filas de mosaicos."""
    im, ref = Image.open(shot).convert("RGB"), Image.open(ref).convert("RGB")
    k = min(im.width / 304, im.height / 240)
    # la pantalla de la NES va despues de la columna de pestanas (48 puntos)
    x0, y0, n = (im.width - 304 * k) / 2 + 48 * k, (im.height - 240 * k) / 2, 0
    for y in range(rows * 8):
        if 16 <= y < 24:
            continue                  # la barra de pestanas de la NES: aqui va a la izquierda
        for x in range(256):
            p, q = im.getpixel((int(x0 + (x + .5) * k), int(y0 + (y + .5) * k))), ref.getpixel((x, y))
            n += max(abs(m - n) for m, n in zip(p, q)) > 48
    return n


shot, here = sys.argv[2], sys.argv[3]
seq = bad(shot, here + "/ref_stop.png", 28)
dem = bad(shot[:-4] + "_dem.png", here + "/ref_demo_play.png", 16)
print(f"nivel grabado {peak:.3f} en {len(a) / 48000:.1f} s; distintos de la NES: SEQ {seq} de 57344 pixeles, DEM tras el clic {dem} de 32768")
assert peak > 0.05, "no sale sonido"
assert seq < 500, "la ventana no muestra la pantalla de la NES"
assert dem < 300, "el clic en la pestana DEM no anduvo"
P
