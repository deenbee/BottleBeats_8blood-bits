"""Compara la pantalla de Blood con dos capturas de la NES (parada y sonando).
Uso: python tests/compare_screen.py beats.exe    (necesita Pillow)"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
exe, fails = os.path.abspath(sys.argv[1]), 0


def shot(frames):
    p = os.path.join(tempfile.gettempdir(), "beats_shot.bin")
    subprocess.run([exe, "--shot", str(frames), p], check=True)
    d = open(p, "rb").read()
    os.remove(p)
    assert len(d) == 256 * 240
    return d


def diff(d, ref):
    """Pixeles distintos: a cada color de la NES le corresponde un unico RGB. Las filas 28 y 29 (la ayuda) son propias de la PC."""
    im, bad, seen = list(ref.getdata()), 0, {}
    for i in range(256 * 224):
        seen.setdefault(d[i], {}).setdefault(im[i], []).append(i)
    where = []
    for m in seen.values():
        top = max(m, key=lambda k: len(m[k]))
        where += [i for k, v in m.items() if k != top for i in v]
    return where


stop = Image.open(os.path.join(HERE, "ref_stop.png")).convert("RGB")
play = Image.open(os.path.join(HERE, "ref_play.png")).convert("RGB")
w = diff(shot(0), stop)
print("parada:", len(w), "pixeles distintos", [(i % 256, i // 256) for i in w[:5]])
fails += bool(w)
best = min(((f, diff(shot(f), play)) for f in range(40, 60)), key=lambda t: len(t[1]))   # la captura es de algun cuadro del paso 8
print("sonando: cuadro", best[0], len(best[1]), "pixeles distintos", [(i % 256, i // 256) for i in best[1][:5]])
fails += bool(best[1])
sys.exit(fails)
