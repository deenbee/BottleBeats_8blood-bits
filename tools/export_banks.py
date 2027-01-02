"""Pack the Bottle Beats Mini 808/909/C64 one-shots for the Blood audio engine."""

from pathlib import Path

import numpy as np
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
RATE = 24000
MAX_FRAMES = RATE // 2
BANKS = {
    "808": [
        "Kick Basic.wav", "Snare Mid.wav", "Hihat.wav", "Open Hat Short.wav",
        "Clap.wav", "Tom Mid.wav", "Cowbell.wav", "808.wav", "Rimshot.wav",
        "Cowbell.wav", "Conga High.wav", "Conga Low.wav", "Maracas.wav",
        "Cymbal.wav", "Cymbal.wav", "Claves.wav",
    ],
    "909": [
        "bd01.wav", "sd01.wav", "hh01.wav", "oh01.wav", "cp01.wav", "mt03.wav",
        "rs01.wav", "rd01.wav", "rs02.wav", "rs01.wav", "ht01.wav", "lt01.wav",
        "hh02.wav", "cr01.wav", "rd03.wav", "cp02.wav",
    ],
    "c64": [
        "kick1.wav", "snare1.wav", "hihat1.wav", "hihat2.wav", "clap.wav", "tom1.wav",
        "cowbell.wav", "kick8.wav", "snare2.wav", "cowbell.wav", "tom2.wav", "tom1.wav",
        "hihat2.wav", "snare4.wav", "snare3.wav", "snare2.wav",
    ],
}


def pack(path: Path) -> bytes:
    audio, rate = sf.read(path, dtype="float32", always_2d=True)
    mono = audio.mean(axis=1)
    count = min(MAX_FRAMES, max(1, round(len(mono) * RATE / rate)))
    src_x = np.arange(len(mono), dtype=np.float64)
    dst_x = np.arange(count, dtype=np.float64) * rate / RATE
    mono = np.interp(dst_x, src_x, mono).astype(np.float32)
    # Unsigned 8-bit PCM keeps the embedded banks compact; APU playback expands it.
    pcm = np.clip(np.rint(mono * 127.0 + 128.0), 0, 255).astype(np.uint8)
    return pcm.tobytes()


def main() -> None:
    out = [
        "/// 808, 909 y C64 one-shots, reducidos a mono 24 kHz / 8 bits.",
        "/// Cada banco tiene 16 pistas, en el orden de SEQ y SEQ 2.",
        "namespace beats.banks",
        "",
        "pub fn samples() -> Vec<Vec<u8>> fails { std.Malformed } {",
        "    let out: Vec<Vec<u8>> = []",
    ]
    total = 0
    for bank, names in BANKS.items():
        for channel, name in enumerate(names):
            data = pack(ROOT / "assets" / "samples" / bank / name)
            total += len(data)
            out.extend([
                f"    // {bank} / channel {channel + 1}: {name}",
                "    let sample: Vec<u8> = []",
                f'    sample.push_hex_decoded("{data.hex()}")?',
                "    out.push(move sample)",
            ])
    # Drum Synth first three lanes are rendered with Bottle Beats 2.0's
    # oscillator/noise presets; unused rows retain 808 percussion samples.
    synth_names = ["Kick 808 Long.wav", "Snare 808.wav", "Hats Closed.wav"]
    synth_data = [pack(ROOT / "assets" / "samples" / "synth" / name) for name in synth_names]
    synth_data.extend(pack(ROOT / "assets" / "samples" / "808" / name) for name in BANKS["808"][3:])
    for channel, data in enumerate(synth_data):
        total += len(data)
        out.extend([
            f"    // Drum Synth / channel {channel + 1}",
            "    let sample: Vec<u8> = []",
            f'    sample.push_hex_decoded("{data.hex()}")?',
            "    out.push(move sample)",
        ])
    out.append("    out\n}")
    path = ROOT / "src" / "banks.blood"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"packed {len(BANKS) * 16 + 16} samples ({total} bytes) -> {path}")


if __name__ == "__main__":
    main()
