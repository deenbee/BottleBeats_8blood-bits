"""Compara los 15 presets del Drum Synth con los del original de Python, muestra a muestra.
Uso: python tests/compare_synth.py beats.exe [carpeta de BottleBeats-mini]     (necesita numpy y scipy)"""
import os
import subprocess
import sys
import tempfile

import numpy as np

exe = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mini = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(here), "BottleBeats-mini")
sys.dont_write_bytecode = True                          # no dejar nada en la carpeta del original
sys.path.insert(0, mini)
from src.drum_synth import PRESETS, VOICES, render      # noqa: E402

fails = 0
path = os.path.join(tempfile.gettempdir(), "beats_synth.bin")
for v, voice in enumerate(VOICES):
    for k, (name, params) in enumerate(PRESETS[voice]):
        subprocess.run([exe, "--synth", str(v), str(k), path], check=True)
        got = np.fromfile(path, "<u4") / 1e9 - 2.0
        want = render(voice, params)
        same = len(got) == len(want)
        worst = np.abs(got - want).max() if same else float("inf")
        bad = not same or worst > 0.001
        fails += bad
        print(f"{voice:5} {name:9} muestras {len(got)}/{len(want)}  mayor diferencia {worst:.6f}  {'MAL' if bad else 'ok'}")

# --- los synths melodicos (src/synth.py), sin azar: ni ruido de cinta ni temblor de la cuadrada
np.random.uniform = lambda *a, **k: 0.0
np.random.normal = lambda loc=0.0, scale=1.0, size=None: np.zeros(size)
os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
cwd = os.getcwd()
os.chdir(mini)
from src.synth import Synthesizers                      # noqa: E402


class Out:
    active_sounds = []


def python_note(wave, hpf, note, cut, res, chorus, lofi):
    s = Synthesizers.__new__(Synthesizers)
    s.default_notes()
    s.__dict__.update(waveform=wave, hpf_val=hpf, fs=44100, DURATION=0.25, gain=0.5, phase=0, delay_enabled=False,
                      chorus_enabled=bool(chorus), chorus_rate=0.2, chorus_depth=1, chorus_mix=0.5,
                      lofi_fx_enabled=[bool(lofi)], drive=0.8, tape_noise=0.005, lowpass_coeff=0.01, bit_depth=8,
                      lofi_mix=0.5, lofi_tone=0.5, slider_att=[0.05], slider_dec=[0.25], slider_sus=[0.1], slider_rel=0.01,
                      patt_notes_fq=[[note]], value_cut=[[cut]], value_res=[[res / 100]])
    Out.active_sounds = []
    seq = type("Seq", (), dict(patt=1, m_vol=0.7))
    s.play_synth(0, seq, Out, 0.0, 0.125)
    return Out.active_sounds[0][0].astype(float).ravel()


for name, case in [("saw", (0, 20, 24, 3500, 0)), ("saw resonante", (0, 20, 12, 900, 85)), ("cuadrada analogica", (1, 20, 24, 3500, 30)),
                   ("cuadrada digital", (2, 20, 31, 2000, 50)), ("pasa altos", (0, 900, 36, 5000, 20))]:
    for chorus, lofi in ((0, 0), (1, 0), (0, 1), (1, 1)):
        subprocess.run([exe, "--bbsynth", *map(str, case), str(chorus), str(lofi), path], check=True, cwd=cwd)
        got = np.fromfile(path, "<u4") / 1e9 - 2.0
        want = python_note(*case, chorus, lofi)
        same = len(got) == len(want)
        worst = np.abs(got - want).max() if same else float("inf")
        bad = not same or worst > 0.002
        fails += bad
        print(f"synth {name:18} chorus {chorus} lofi {lofi}  muestras {len(got)}/{len(want)}  mayor diferencia {worst:.6f}  {'MAL' if bad else 'ok'}")

# --- reverb y lo-fi por canal de BEATS 1 (src/sonido_.py), sin ruido de cinta
import struct                                            # noqa: E402
from collections import OrderedDict                      # noqa: E402
from threading import Lock                               # noqa: E402
from src import sonido_, effects_                        # noqa: E402

bank = open(os.path.join(here, "assets", "mini.bin"), "rb").read()
samples, at = [], 8
for _ in range(struct.unpack("<I", bank[4:8])[0]):
    frames = struct.unpack("<I", bank[at:at + 4])[0]
    samples.append(np.frombuffer(bank[at + 4:at + 4 + frames * 4], "<i2").reshape(-1, 2) / 32768.0)
    at += 4 + frames * 4


def python_hit(c, tone, vol, pan, rvb, inp, mix, decay, cut, lofi, drv, tape, lmix, ltone):
    sound = sonido_.Sonido.__new__(sonido_.Sonido)
    sound.__dict__.update(audio=samples, _pitch_cache=OrderedDict(), _ir_cache={}, _wet_cache=OrderedDict(),
                          _cache_lock=Lock(), lofi_fx=[bool(lofi)] * 28)
    seq = type("Seq", (), dict(reverb=[bool(rvb)] * 28, rvb_input=[inp / 100] * 28, rvb_mix=[mix / 100] * 28,
                               rvb_decay=[decay / 100] * 28, rvb_filter=[cut] * 28, selected_rvb=0))
    smp = type("Samples", (), dict(ir=samples, ir_samplerate=[44100] * len(samples)))
    effects_.drive[c], effects_.tape_noise[c], effects_.lofi_mix[c], effects_.lofi_tone[c] = drv / 100, tape / 1000, lmix / 100, ltone / 100
    factor = 2 ** ((12 - tone) / 12)                     # el tono de Python: menor = mas agudo
    return sound.render_hit(c, factor, vol / 100, (pan - 100) / 100, seq, smp).ravel()


OFF = (0, 25, 5, 0, 250)
NOFI = (0, 80, 5, 50, 50)
cases = [("reverb", 0, 12, 90, 100, (1, 100, 50, 150, 250), NOFI), ("reverb corta", 1, 12, 90, 100, (1, 25, 60, 50, 1000), NOFI),
         ("reverb sin caida", 3, 12, 80, 40, (1, 25, 5, 0, 250), NOFI), ("reverb agudo", 2, 19, 90, 150, (1, 80, 40, 120, 300), NOFI),
         ("lo-fi", 0, 12, 90, 100, OFF, (1, 80, 5, 50, 50)), ("lo-fi fuerte", 5, 12, 100, 100, OFF, (1, 100, 20, 100, 100)),
         ("lo-fi grave", 4, 5, 90, 60, OFF, (1, 30, 1, 70, 0)), ("reverb y lo-fi", 1, 12, 90, 100, (1, 80, 40, 150, 300), (1, 60, 4, 70, 40)),
         ("todo, otro tono", 7, 17, 75, 170, (1, 70, 70, 80, 500), (1, 90, 10, 60, 80))]
for name, c, tone, vol, pan, rv, lf in cases:
    subprocess.run([exe, "--channel", *map(str, (c, tone, vol, pan, *rv, *lf)), path], check=True, cwd=cwd)
    got = np.fromfile(path, "<u4") / 1e6 - 100.0
    want = python_hit(c, tone, vol, pan, *rv, *lf)
    n = min(len(got), len(want))
    worst = np.abs(got[:n] - want[:n]).max()
    rel = np.sqrt(((got[:n] - want[:n]) ** 2).mean()) / (np.sqrt((want ** 2).mean()) + 1e-12)
    bad = len(got) != len(want) or worst > 0.001
    fails += bad
    print(f"canal {name:17} muestras {len(got)}/{len(want)}  pico {np.abs(want).max():.4f}  mayor diferencia {worst:.6f}  relativa {rel:.4f}  {'MAL' if bad else 'ok'}")
os.remove(path)
sys.exit(1 if fails else 0)
