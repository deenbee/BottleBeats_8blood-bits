"""Los samples de Bottle Beats mini, enteros (44100, estereo, 16 bits), en assets/mini.bin.

"BBM1", u32 cuantos; por cada uno u32 cuadros y los cuadros L,R en int16.
Orden: 24 del banco 808, 24 del 909, 24 del C64 y los 17 comunes (4 propios y 13 del tracker).
Uso: python tools/export_mini.py [carpeta de Bottle Beats mini]
"""
import ast
import struct
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
MINI = Path(sys.argv[1] if len(sys.argv) > 1 else "Q:/BottleBeats-mini")


def lists():
    tree = ast.parse((MINI / "src" / "samples_banks_.py").read_text(encoding="utf-8"))
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.List):
            name = getattr(node.targets[0], "attr", "")
            found[name] = [ast.literal_eval(x) for x in node.value.elts]
    return found["wav_files"], found["T909"], found["C64"]


def main():
    a, b, c = lists()
    print(len(a), len(b), len(c), [x[15:] for x in b[24:] if x not in a], [x[15:] for x in c[24:] if x not in a])
    files = a[:24] + b[:24] + c[:24] + a[24:]
    out = bytearray(b"BBM1" + struct.pack("<I", len(files)))
    for name in files:
        audio, rate = sf.read(MINI / name, dtype="float64", always_2d=True)
        assert rate in (44100, 22050, 48000, 11025, 32000), (name, rate)
        if audio.shape[1] == 1:
            audio = np.repeat(audio, 2, axis=1)
        if rate != 44100:
            n = int(round(len(audio) * 44100 / rate))
            at = np.arange(n) * rate / 44100
            audio = np.stack([np.interp(at, np.arange(len(audio)), audio[:, k]) for k in (0, 1)], axis=1)
        pcm = np.clip(np.rint(audio[:, :2] * 32767), -32768, 32767).astype("<i2")
        out += struct.pack("<I", len(pcm)) + pcm.tobytes()
    (ROOT / "assets" / "mini.bin").write_bytes(out)
    print(f"{len(files)} samples, {len(out) / 1e6:.1f} MB")


main()
