"""Compara, cuadro por cuadro, los registros del motor en Blood con los que escribe la NES (Mesen).
Uso: python tests/compare.py beats.exe [demos]     demos: las 17, 1100 cuadros de cada una"""
import gzip
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# el primer sonido: un sample, o volumen en el ruido, los pulse o el triangle
start = lambda fr: min(f for f, w in fr.items() if any(a == 0x15 or a in (0, 4, 12) and v & 15 or a == 8 and v == 255 for a, v in w))


def frames(rows):
    d = {}
    for f, a, v in rows:
        d.setdefault(f, []).append((a & 0x1F, v))
    return d


exe = os.path.abspath(sys.argv[1])


def check(ref, N, *demo):
    nes = frames(ref["log"])
    nes = {f: w for f, w in nes.items() if f > ref["t0"] + 2}


    def dump(rng, frame):
        out = subprocess.run([exe, "--dump", str(N + 4), str(rng), str(frame), *demo], capture_output=True, text=True)
        assert out.returncode == 0, out.stderr
        return frames(tuple(map(int, l.split())) for l in out.stdout.splitlines())


    p0 = 4                                                    # --dump arranca la cancion en el cuadro 4
    play = start(nes) - start(dump(1, 0)) + p0                # se alinean con el primer sonido
    r, back = ref["rng"], play - 5 - (ref["t0"] + 1)          # el azar de la NES, llevado hasta 5 cuadros antes del primer paso
    for _ in range(back):
        r = (r << 1 & 255) ^ (0x1D if r & 128 else 0)
    pc = dump(r, (ref["frame"] + back) & 255)
    a, b, bad, seen = {}, {}, 0, 0
    for k in range(N):
        for d, src in ((a, nes.get(play + k, [])), (b, pc.get(p0 + k, []))):
            for reg, v in src:
                d[reg] = v & 7 if reg in (3, 7, 11) else v    # el resto de esos registros es el largo, que no se usa
        skip = set()
        for vol, regs in ((0, (2, 3)), (4, (6, 7)), (12, (14, 15)), (8, (10, 11))):
            if a.get(vol, 0) & (127 if vol == 8 else 15) == 0 and b.get(vol, 0) & (127 if vol == 8 else 15) == 0:
                skip.update(regs)                             # en silencio la altura no importa
        diff = {r: (a.get(r, 0), b.get(r, 0)) for r in sorted({*a, *b} - skip - {1, 5, 9, 13, 20, 22, 23, 16, 18, 19} | ({16, 18, 19} & {*b})) if a.get(r, 0) != b.get(r, 0)}
        seen += 1
        if diff:
            bad += 1
            if bad <= 6:
                print("cuadro", k, {hex(r): v for r, v in diff.items()})
    print(f"{ref.get('name', 'TECHNO')}: {seen - bad} de {seen} cuadros iguales")
    return bad


if sys.argv[2:] == ["demos"]:
    refs = json.load(gzip.open(os.path.join(HERE, "ref_demos.json.gz"), "rt"))
    sys.exit(sum(check(r, 1100, str(i)) > 0 for i, r in enumerate(refs)))
sys.exit(check(json.load(open(os.path.join(HERE, "ref_techno.json"))), 1400) > 0)
