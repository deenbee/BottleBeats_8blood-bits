"""Saca del ROM de NES las tablas del motor y las canciones demo, y escribe src/data.blood.
Tambien graba en tests/ el registro del APU de una demo, para comparar el sonido.
Uso: python tools/export.py [carpeta de nes_beats]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NES = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "nes_beats"))
sys.path[:0] = [os.path.join(NES, "tests"), os.path.join(NES, "tools")]
import songs
import nes
from nes import ROM, SYM, Nes

# lectura de la memoria de video, con el mismo formato que las demas
nes.LUA = nes.LUA.replace("elseif x[1] == 'q' then", """elseif x[1] == 'v' then
      local t = {}
      for i = 0, x[4] - 1 do t[#t+1] = string.format('%%02x', emu.read(x[3] + i, emu.memType[x[5]])) end
      print('READ ' .. x[2] .. ' ' .. table.concat(t))
    elseif x[1] == 'q' then""")

DEMO = next(i for i, s in enumerate(songs.SONGS) if "TECHNO" in s["name"].upper())
FRAMES = 1500

n = Nes(apu=True)
n.press("S+L").wait(25).press("S+L").wait(25)
n.press(*["D"] * DEMO, "A", "A").wait(25)
n.press("S+L").wait(25)
n.read("sram", 0x6000, 0x2000).read("per", SYM["PER_LO"], 256)
t0 = n.t
n.read("rng", "rng").read("a", "frame")
n.t = t0 + 1
n.read("rng1", "rng").read("frame1", "frame")
n.press("T").wait(FRAMES)
n.run()
rom = open(ROM, "rb").read()[16:16 + 0x20000][-0x4000:]
print(songs.SONGS[DEMO]["name"], "rng", n.mem["rng1"].hex(), "frame", n.mem["frame1"].hex())
json.dump(dict(t0=t0, rng=n.mem["rng1"][0], frame=n.mem["frame1"][0], log=n.log), open(os.path.join(ROOT, "tests", "ref_techno.json"), "w"))


# --- la pestana SEQ: mosaicos, pantalla, paleta y dos capturas para comparar
v = Nes()
v.press("S+L").wait(25).press("S+L").wait(25).press(*["D"] * DEMO, "A", "A").wait(25)
v.press("S+R").wait(25).press("S+R").wait(30)
v._add("{'v','ppu',0,0x2400,'nesPpuDebug'}")
v._add("{'v','pal',0,32,'nesPaletteRam'}")
v.t += 1
v.shot(os.path.join(ROOT, "tests", "ref_stop.png"))
v.press("T").wait(47).read("step", "vis_step").shot(os.path.join(ROOT, "tests", "ref_play.png"))
v.run()
assert v.mem["step"] == b"\x07", v.mem["step"]


def text(name, data):
    h = data.hex()
    return f"pub fn {name}() -> str {{\n    \"{h}\"\n}}\n"


names = ("penta vibtab multab atk_rate dec_rate len_rate pitch_mul nmac_lo nmac_hi tmac_lo tmac_hi nz_bit nz_off nz_use nz_lane "
         "tr_bit tr_off tr_lane x_bit x_lane x_off pat_lo pat_hi pat2_lo pat2_hi dmc_rate dmc_addr dmc_len voff notes lane_names hexd").split()
assert all(SYM[k] >= 0xC000 for k in names), [k for k in names if SYM[k] < 0xC000]
with open(os.path.join(ROOT, "src", "data.blood"), "w", encoding="utf-8", newline="\n") as f:
    f.write("/// Generado por tools/export.py a partir del ROM de NES. No editar a mano.\nnamespace beats.data\n\n")
    for k in names:
        f.write(f"pub const {k.upper()}: u64 = 0x{SYM[k]:04X}\n")
    f.write("\n/// Banco fijo del ROM ($C000-$FFFF): tablas, macros de bateria y samples.\n" + text("rom", rom))
    f.write("\n/// Periodos de cada nota a 60 Hz ($0500-$05FF).\n" + text("periods", n.mem["per"]))
    f.write("\n/// Cancion Techno, tal como queda en la memoria de guardado ($6000-$7FFF).\n" + text("techno", n.mem["sram"]))
    f.write("\n/// Mosaicos de la pestana SEQ: 256 de fondo y 256 de sprites.\n" + text("tiles", v.mem["ppu"][:0x2000]))
    f.write("\n/// La pantalla SEQ: 32 x 30 mosaicos y 64 bytes de colores.\n" + text("screen", v.mem["ppu"][0x2000:0x2400]))
    f.write("\n/// Paleta: 16 colores de fondo y 16 de sprites.\n" + text("palette", v.mem["pal"]))
