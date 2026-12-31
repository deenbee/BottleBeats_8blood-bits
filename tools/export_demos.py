"""Saca del ROM de NES las 17 demos y las pantallas MIX, SNG y DEM, y escribe src/demos.blood.
Graba en tests/ lo que la NES le manda al chip en cada demo y capturas de las pantallas, para comparar.
Uso: python tools/export_demos.py [carpeta de nes_beats]"""
import gzip
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NES = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "nes_beats"))
sys.path[:0] = [os.path.join(NES, "tests"), os.path.join(NES, "tools")]
import nes
import songs
from nes import ROM, SYM, Nes

nes.LUA = nes.LUA.replace("elseif x[1] == 'q' then", """elseif x[1] == 'v' then
      local t = {}
      for i = 0, x[4] - 1 do t[#t+1] = string.format('%%02x', emu.read(x[3] + i, emu.memType[x[5]])) end
      print('READ ' .. x[2] .. ' ' .. table.concat(t))
    elseif x[1] == 'q' then""")
FRAMES = 1300
T = lambda f: os.path.join(ROOT, "tests", f)
nes.emulator()


def title(i):
    a = 16 + SYM[f"t_d{i}"] - 0x8000                      # estan en el banco 0
    d = open(ROM, "rb").read()[a:a + 32]
    return d[:d.index(0)].decode("ascii")


def load(n, i):
    return n.press("S+L").wait(25).press("S+L").wait(25).press(*["D"] * i, "A", "A").wait(25)


def demo(i):
    n = load(Nes(apu=True), i).press("S+L").wait(25)
    n.read("sram", 0x6000, 0x2000)
    t0 = n.t
    n.read("rng", "rng").read("a", "frame")
    n.t = t0 + 1
    n.read("rng1", "rng").read("frame1", "frame").press("T").wait(FRAMES).run()
    print(i, title(i), len(n.log), flush=True)
    return n.mem["sram"], dict(name=title(i), t0=t0, rng=n.mem["rng1"][0], frame=n.mem["frame1"][0], log=n.log)


def screen(tab):
    """La pestana con Techno cargada: su pantalla en memoria, y capturas parada y sonando."""
    techno = next(i for i, s in enumerate(songs.SONGS) if "TECHNO" in s["name"].upper())
    n = load(Nes(), techno)
    for _ in range({"demo": 0, "song": 1, "mix": 3}[tab]):
        n.press("S+L").wait(25)
    if tab == "demo":
        n.press("L", "R", "L").wait(10)                   # otra pagina y volver: borra el aviso de cargada
    n.wait(20)._add("{'v','map',0x2000,0x400,'nesPpuDebug'}")
    n.t += 1
    n.read("cur", "cury", 8).shot(T(f"ref_{tab}.png"))
    n.press("T").wait(147).shot(T(f"ref_{tab}_play.png")).run()
    return n.mem


def pack(d):
    """Los ceros seguidos van como 00 y su cantidad."""
    out, i = bytearray(), 0
    while i < len(d):
        if d[i]:
            out.append(d[i])
            i += 1
        else:
            j = i
            while j < len(d) and d[j] == 0 and j - i < 255:
                j += 1
            out += bytes((0, j - i))
            i = j
    return out.hex()


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as ex:
        scr = {k: ex.submit(screen, k) for k in ("mix", "song", "demo")}
        got = list(ex.map(demo, range(len(songs.SONGS) + 1)))   # la ultima es la cancion vacia
        scr = {k: v.result() for k, v in scr.items()}
    with gzip.open(T("ref_demos.json.gz"), "wt", compresslevel=9) as f:
        json.dump([g[1] for g in got[:-1]], f, separators=(",", ":"))
    with open(os.path.join(ROOT, "src", "demos.blood"), "w", encoding="utf-8", newline="\n") as f:
        f.write("/// Generado por tools/export_demos.py a partir del ROM de NES. No editar a mano.\nnamespace beats.demos\n\n")
        f.write(f"pub const COUNT: u64 = {len(got)}\n\n/// Nombre y tempo, como en la pestana DEM.\npub fn title(i: u64) -> str {{\n    match i {{\n")
        for i, (_, r) in enumerate(got):
            f.write(f'        {i} => "{r["name"]}"\n')
        f.write('        _ => ""\n    }\n}\n\n/// Cada cancion tal como queda en $6000-$7FFF; `00 n` son n ceros.\npub fn song(i: u64) -> str {\n    match i {\n')
        for i, (d, _) in enumerate(got):
            f.write(f'        {i} => "{pack(d)}"\n')
        f.write('        _ => ""\n    }\n}\n')
        f.write(f"\n/// Los 64 bytes de colores de la pestana MIX.\npub fn mix_colors() -> str {{\n    \"{scr['mix']['map'][960:].hex()}\"\n}}\n")
