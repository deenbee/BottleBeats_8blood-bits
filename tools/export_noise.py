"""El ruido del Drum Synth de Bottle Beats mini: numpy, semilla 7. Escribe src/noise.blood (int16, x 6000)."""
from pathlib import Path

import numpy as np

# el sonido mas largo: 2 segundos a 44100
noise = np.random.default_rng(7).standard_normal(88200)
data = np.rint(noise * 6000).astype("<i2").tobytes()
(Path(__file__).resolve().parents[1] / "src" / "noise.blood").write_text(
    "/// Generado por tools/export_noise.py. No editar a mano.\nnamespace beats.noise\n\n"
    f'pub fn normal() -> str {{\n    "{data.hex()}"\n}}\n', encoding="utf-8", newline="\n")
print("src/noise.blood listo")
