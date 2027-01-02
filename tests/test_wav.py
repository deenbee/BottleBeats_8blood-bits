"""Prueba la lectura de .wav: formatos, frecuencias y archivos rotos.
Uso: python tests/test_wav.py beats.exe     (necesita numpy)"""
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

exe = os.path.abspath(sys.argv[1])
tmp = tempfile.mkdtemp()
fails = 0


def wav(samples, rate, kind, extensible=False, extra=b""):
    """samples: (cuadros, canales) de -1 a 1."""
    ch = samples.shape[1]
    flat = samples.ravel()
    if kind == "u8":
        data, fmt, bits = (np.round(flat * 127) + 128).astype(np.uint8).tobytes(), 1, 8
    elif kind == "i16":
        data, fmt, bits = np.round(flat * 32767).astype("<i2").tobytes(), 1, 16
    elif kind == "i24":
        data, fmt, bits = b"".join(int(v).to_bytes(3, "little", signed=True) for v in np.round(flat * 8388607)), 1, 24
    elif kind == "i32":
        data, fmt, bits = np.round(flat * 2147483647).astype("<i4").tobytes(), 1, 32
    else:
        data, fmt, bits = flat.astype("<f4").tobytes(), 3, 32
    head = struct.pack("<HHIIHH", 65534 if extensible else fmt, ch, rate, rate * ch * bits // 8, ch * bits // 8, bits)
    if extensible:
        head += struct.pack("<HHIH", 22, bits, 0, fmt) + bytes(14)
    body = b"WAVE" + extra + b"fmt " + struct.pack("<I", len(head)) + head + b"data" + struct.pack("<I", len(data)) + data
    return b"RIFF" + struct.pack("<I", len(body)) + body


def read(raw):
    src, dst = os.path.join(tmp, "in.wav"), os.path.join(tmp, "out.raw")
    with open(src, "wb") as f:
        f.write(raw)
    r = subprocess.run([exe, "--wav", src, dst], timeout=60)
    if r.returncode != 0:
        return None
    return np.fromfile(dst, "<i2").reshape(-1, 2) / 32767.0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print(f"{name:44} {detail:34} {'ok' if ok else 'MAL'}")


for rate in (44100, 22050, 48000, 96000, 8000):
    for kind in ("u8", "i16", "i24", "i32", "f32"):
        for ch in (1, 2):
            t = np.arange(rate // 2) / rate
            x = np.stack([0.7 * np.sin(2 * np.pi * 220 * t), 0.4 * np.sin(2 * np.pi * 330 * t)][:ch], 1)
            got = read(wav(x, rate, kind))
            n = 22050
            tt = np.arange(n) / 44100
            want = np.stack([0.7 * np.sin(2 * np.pi * 220 * tt), 0.4 * np.sin(2 * np.pi * (330 if ch == 2 else 220) * tt)], 1)
            if ch == 1:
                want[:, 1] = want[:, 0]
            ok = got is not None and abs(len(got) - n) <= 1
            m = min(n, len(got)) - 8 if ok else 0
            err = np.abs(got[:m] - want[:m]).max() if ok else 9
            limit = 0.012 if kind == "u8" or rate == 8000 else 0.002
            check(f"{rate} Hz {kind} {'estereo' if ch == 2 else 'mono'}", ok and err < limit, f"mayor diferencia {err:.5f}")

t = np.arange(4410) / 44100
x = (0.5 * np.sin(2 * np.pi * 440 * t))[:, None]
for name, raw in (("formato extendido", wav(x, 44100, "i24", extensible=True)),
                  ("con un bloque LIST antes", wav(x, 44100, "i16", extra=b"LIST" + struct.pack("<I", 5) + b"hola!\0"))):
    got = read(raw)
    check(name, got is not None and len(got) == 4410 and np.abs(got[:, 0] - x[:, 0]).max() < 0.001)

got = read(wav(np.zeros((44100 * 30, 1)), 44100, "i16"))
check("30 s se corta en 10", got is not None and len(got) == 441000, f"{0 if got is None else len(got)} muestras")
got = read(wav(np.array([[np.nan], [np.inf], [5.0], [-5.0]]), 44100, "f32"))
check("float con NaN, infinito y fuera de rango", got is not None and np.abs(got).max() <= 1.0)

good = wav(x, 44100, "i16")
broken = [("vacio", b""), ("texto", b"esto no es un wav" * 10), ("cortado en la cabecera", good[:30]),
          ("datos que dicen ser mas largos", good[:400]), ("0 canales", good[:22] + b"\0\0" + good[24:]),
          ("frecuencia 0", good[:24] + bytes(4) + good[28:]), ("12 bits", good[:34] + b"\x0c\0" + good[36:]),
          ("comprimido (formato 85)", good[:20] + b"\x55\0" + good[22:]),
          ("bloque de tamano enorme", good[:12] + b"JUNK\xff\xff\xff\xff" + good[12:])]
for name, raw in broken:
    got = read(raw)
    size = -1 if got is None else len(got)
    # de un archivo cortado se aprovecha lo que hay; de los demas, nada
    want_some = name == "datos que dicen ser mas largos"
    check(name, got is not None and (size > 0) == want_some, f"{size} muestras")

rng = np.random.default_rng(1)
crashes = 0
for i in range(300):
    raw = bytearray(wav(x[:200], 44100, ("u8", "i16", "i24", "i32", "f32")[i % 5]))
    for _ in range(1 + i % 6):
        raw[int(rng.integers(0, min(60, len(raw))))] = int(rng.integers(0, 256))
    crashes += read(bytes(raw)) is None
check("300 cabeceras dañadas al azar", crashes == 0, f"{crashes} cierres con error")
sys.exit(1 if fails else 0)
