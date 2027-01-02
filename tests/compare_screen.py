"""Compara la pantalla de Blood con dos capturas de la NES (parada y sonando).
Uso: python tests/compare_screen.py beats.exe    (necesita Pillow)"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
exe, fails = os.path.abspath(sys.argv[1]), 0


def shot(frames, *tab):
    p = os.path.join(tempfile.gettempdir(), "beats_shot.bin")
    subprocess.run([exe, "--shot", str(frames), p, *tab], check=True)
    d = open(p, "rb").read()
    os.remove(p)
    assert len(d) == 256 * 240
    return d


def diff(d, ref, rows=range(28), own=()):
    """Pixeles distintos: a cada color de la NES le corresponde un unico RGB. Las filas 28 y 29 (la ayuda) son propias de la PC,
    y tambien las celdas (columna, fila) de `own`."""
    im, bad, seen = list(ref.getdata()), 0, {}
    for i in (y * 2048 + k for y in rows for k in range(2048)):
        seen.setdefault(d[i], {}).setdefault(im[i], []).append(i)
    where = []
    for m in seen.values():
        top = max(m, key=lambda k: len(m[k]))
        where += [i for k, v in m.items() if k != top for i in v]
    return [i for i in where if (i % 256 // 8, i // 2048) not in own]


stop = Image.open(os.path.join(HERE, "ref_stop.png")).convert("RGB")
play = Image.open(os.path.join(HERE, "ref_play.png")).convert("RGB")
w = diff(shot(0), stop)
print("parada:", len(w), "pixeles distintos", [(i % 256, i // 256) for i in w[:5]])
fails += bool(w)
best = min(((f, diff(shot(f), play)) for f in range(40, 60)), key=lambda t: len(t[1]))   # la captura es de algun cuadro del paso 8
print("sonando: cuadro", best[0], len(best[1]), "pixeles distintos", [(i % 256, i // 256) for i in best[1][:5]])
fails += bool(best[1])
# las otras pestanas; en DEM las filas 16 y 18 a 25 son los textos de teclas de la PC
for name, tab, rows in (("mix", "4", range(28)), ("song", "6", range(28)), ("demo", "7", [*range(16), 17, 26, 27])):
    for kind, when in (("", [0]), ("_play", range(130, 165))):
        if name == "demo" and kind:
            continue                                      # ahi la NES toca el patron, igual que en SEQ
        # la PC tiene una pagina mas en MIX y mas demos: el numero de paginas no coincide
        own = {(4, 3)} if name == "mix" else {(11, 4)} if name == "demo" else ()
        ref = Image.open(os.path.join(HERE, f"ref_{name}{kind}.png")).convert("RGB")
        f, w = min(((f, diff(shot(f, tab, "song"), ref, rows, own)) for f in when), key=lambda t: len(t[1]))
        print(name + kind, "cuadro", f, len(w), "pixeles distintos", [(i % 256, i // 256) for i in w[:5]])
        fails += bool(w)
sys.exit(fails)
