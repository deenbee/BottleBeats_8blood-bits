"""Agrega a assets/mini.bin los bancos SNES y SMS: la bateria de Bottle Beats SNES y de Master System.

Correr despues de export_mini.py. Usa las herramientas y pruebas de esos repos (y su Mesen).
Uso: python tools/export_consoles.py [carpeta snes_beats] [carpeta sms_beats]
"""
import os
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
SNES = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "snes_beats")
SMS = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT.parent / "sms_beats")
BASE = 88                                   # los de Bottle Beats mini
FS = 44100


def to44(x, rate):
    n = int(len(x) * FS / rate)
    return np.interp(np.arange(n) * rate / FS, np.arange(len(x)), x)


def trim(x):
    """Desde que empieza a sonar hasta que calla, con el pico en 0.9."""
    peak = np.abs(x).max()
    if peak < 1e-4:
        return np.zeros(64)
    on = np.nonzero(np.abs(x) > peak * 0.01)[0]
    x = x[on[0]:on[-1] + 1].copy()
    n = min(200, len(x))
    x[-n:] *= np.linspace(1, 0, n)
    return x / peak * 0.9


def snes():
    """8 del kit CHIP y 16 del sinte de percusion (bancos ANALOG y ELECTRO)."""
    sys.path[:0] = [str(SNES / "tools")]
    import drums
    import kits
    out = [trim(to44(kits.drum("CHIP", lane), kits.SPEC["CHIP"][lane][0])) for lane in kits.SPEC["CHIP"]]
    assert len(out) == 8, len(out)
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "syn.wav")
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable, str(SNES / "tests" / "test_drums.py"), wav, "0", "3"], check=True, env=env, timeout=600)
        with wave.open(wav) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    chunk = int(62 / 60 * 32000)
    assert len(x) == 24 * chunk, (len(x), chunk)
    for i in [*range(0, 8), *range(16, 24)]:
        out.append(trim(to44(x[i * chunk:(i + 1) * chunk], 32000)))
    return out


def psg(log, t0, t1):
    """Decodifica los registros del PSG cuadro a cuadro y sintetiza (como tests/test_audio.py)."""
    clk, fps = 3579545, 3579545 / 228 / 262
    by = {}
    for f, v in log:
        by.setdefault(f, []).append(v)
    att, per, ctrl, latch = [15] * 4, [1] * 3, 0xE4, 0
    spf, out = FS / fps, []
    ph, nph = [0.0] * 3, 0.0
    lf = [0x8000]
    for _ in range(57336):
        s = lf[-1]
        lf.append(s >> 1 | ((s ^ s >> 3) & 1) << 15)
    white, periodic = np.array(lf) & 1, np.array([0] * 15 + [1])
    for f in range(min(by), t1):
        for v in by.get(f, []):
            if v & 0x80:
                latch = v >> 4 & 7
                c = latch >> 1
                if latch & 1:
                    att[c] = v & 15
                elif c == 3:
                    ctrl, nph = v, 0.0
                else:
                    per[c] = per[c] & 0x3F0 | v & 15
            elif latch & 1 == 0 and latch < 6:
                per[latch >> 1] = per[latch >> 1] & 15 | (v & 63) << 4
        if f < t0:
            continue
        m = int((f - t0 + 1) * spf) - int((f - t0) * spf)
        k = np.arange(m)
        mix = np.zeros(m)
        for c in range(3):
            inc = clk / (32 * max(per[c], 1)) / FS
            if att[c] != 15:
                mix += (((ph[c] + k * inc) % 1) < 0.5) * 10 ** (-att[c] / 10)
            ph[c] = (ph[c] + m * inc) % 1
        r = ctrl & 3
        inc = clk / (32 * max(per[2], 1) if r == 3 else 512 << r) / FS
        s = white if ctrl & 4 else periodic
        if att[3] != 15:
            mix += s[((nph + k * inc) % len(s)).astype(int)] * 10 ** (-att[3] / 10)
        nph = (nph + m * inc) % len(s)
        out.append(mix)
    x = np.concatenate(out)
    return x - np.convolve(x, np.ones(1100) / 1100, "same")


def sms():
    """Los 16 sonidos de bateria, cada uno solo en una cancion vacia (como tests/test_perc.py)."""
    os.environ["FM"] = "0"
    os.environ.setdefault("MESEN", str(SMS / "Mesen.exe"))
    sys.path[:0] = [str(SMS / "tests"), str(SMS / "tools")]
    from sms import SYM, Sms

    out = []
    for page in (0, 1):
        for row in range(8):
            n = Sms(psg=True).tab(-2).poke("cury", [0, 0, 0, 0, SYM["NDEMOS"]]).press("A", "A").wait(20).tab(2)
            n.poke("drpg", [page]).poke("cury", [row])
            t = n.t
            n.press("A").wait(100).run()
            out.append(trim(psg(n.log, t, n.t)))
            print("sms", page, row, len(out[-1]))
    return out + [np.zeros(64)] * 8


def main():
    path = ROOT / "assets" / "mini.bin"
    data = path.read_bytes()
    at = 8
    for _ in range(BASE):
        at += 4 + struct.unpack_from("<I", data, at)[0] * 4
    new = sms() + []
    new = snes() + new
    out = bytearray(b"BBM1" + struct.pack("<I", BASE + len(new)) + data[8:at])
    for x in new:
        pcm = np.clip(np.rint(x * 32767), -32768, 32767).astype("<i2")
        out += struct.pack("<I", len(pcm)) + np.repeat(pcm, 2).tobytes()
    path.write_bytes(out)
    print(f"{BASE + len(new)} samples, {len(out) / 1e6:.1f} MB")


main()
