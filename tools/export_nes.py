"""Saca del ROM de NES los graficos y las tablas de la interfaz, el splash, los juegos y la bateria, y escribe src/nes.blood.
Uso: python tools/export_nes.py [carpeta de nes_beats]   (despues de tools/build.py de la NES)"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NES = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "nes_beats"))
sys.path[:0] = [os.path.join(NES, "tools")]
import drums

rom = open(os.path.join(NES, "build", "bottlebeats.nes"), "rb").read()
PRG, CHR = rom[16:16 + 0x20000], rom[16 + 0x20000:]
SYM = {}
for line in open(os.path.join(NES, "build", "symbols.txt")):
    v, k = line.split()
    SYM[k] = int(v, 16)


def at(bank, name, size):
    a = SYM[name]
    off = bank * 0x4000 + a - (0xC000 if a >= 0xC000 else 0x8000)
    return PRG[off:off + size]


def text(name, data, doc):
    return f'\n/// {doc}\npub fn {name}() -> str {{\n    "{bytes(data).hex()}"\n}}\n'


# el splash del ROM dice "NES EDITION": se redibuja el renglon con "BLOOD EDIT" en tiles libres
def splash_edition(chr_, nt, text="BLOOD EDIT"):
    chr_, nt = bytearray(chr_), bytearray(nt)
    base = 10 * 4096

    def tile(n):
        t = chr_[base + n * 16:base + n * 16 + 16]
        return [[(t[y] >> (7 - x) & 1) | (t[y + 8] >> (7 - x) & 1) << 1 for x in range(8)] for y in range(8)]

    cells = [(c, r) for r in (22, 23) for c in range(1, 11)]
    px = {(c * 8 + x, r * 8 + y): v for c, r in cells for y, row in enumerate(tile(nt[r * 32 + c])) for x, v in enumerate(row)}
    for x in range(14, 88):
        for y in range(183, 190):
            px[x, y] = 0
    for i, ch in enumerate(text):
        if ch == " ": continue                              # el tile del espacio trae el punto del fondo
        g = (ord(ch) - 32) * 16                              # la fuente de la interfaz, en el banco 0
        for y in range(7):
            for x in range(5):
                if (chr_[g + y] | chr_[g + y + 8]) >> (7 - x - 1) & 1:
                    px[14 + i * 6 + x, 183 + y] = 2
    # libres: los que no usa ningun otro cuadro ni la pila que crece
    used = {nt[i] for i in range(960) if (i % 32, i // 32) not in cells}
    used |= set(at(2, "sp_lt", SYM["SP_PILE"]))
    free = [n for n in range(256) if n not in used]
    made = {}
    for c, r in cells:
        rows = tuple(tuple(px[c * 8 + x, r * 8 + y] for x in range(8)) for y in range(8))
        if rows not in made:
            n = made[rows] = free.pop(0)
            chr_[base + n * 16:base + n * 16 + 16] = bytes(
                sum((rows[y][x] >> p & 1) << (7 - x) for x in range(8)) for p in (0, 1) for y in range(8))
        nt[r * 32 + c] = made[rows]
    return bytes(chr_), bytes(nt)


CHR, SPLASH_NT = splash_edition(CHR, at(2, "sp_nt", 1024))

out = ["/// Generado por tools/export_nes.py a partir del ROM de NES. No editar a mano.\nnamespace beats.nes\n"]
out.append(text("chr", CHR[:12 * 4096], "12 bancos de CHR de 4 KB: 0 interfaz, 1 sus sprites, 2-3 carrera, 4-9 salas, 10-11 splash."))

# --- paletas: pal_sets (texto, dia, atardecer, noche y una por sala), la de la interfaz y la de la carrera
out.append(text("palette", at(7, "palette", 32), "Fondo y sprites de la interfaz."))
out.append(text("pal_sets", at(7, "pal_sets", 16 * 10), "Conjuntos de 16 colores de fondo."))
out.append(text("race_pal", at(1, "race_pal", 32), "Fondo y sprites de la carrera."))

# --- colores de cada pantalla (64 bytes de atributos)
names = ("seq", "trk", "syn", "mix", "rol0", "rol1", "rol2", "live")
out.append(text("attrs", b"".join(at(0, f"at_{k}", 64) for k in names), "Atributos: " + ", ".join(names) + ". 64 bytes cada uno."))

# --- splash (banco 2)
pile = SYM["SP_PILE"]
out.append(text("splash_pals", at(2, "sp_pals", 128), "4 niveles de brillo de 32 colores."))
out.append(text("splash_map", SPLASH_NT, "Tabla de nombres y atributos."))
for k, n in (("px", 120), ("py", 120), ("pt", 120), ("dx", 40), ("dc", 40), ("llo", pile), ("lhi", pile), ("lt", pile), ("ly", pile)):
    out.append(text(f"splash_{k}", at(2, f"sp_{k}", n), f"Pads del splash: {k}."))

# --- salas del Bottle Shooter (banco 3): mapa de 704 bytes y 64 atributos cada una
out.append(text("rooms", PRG[3 * 0x4000:3 * 0x4000 + 6 * 768], "6 salas de 768 bytes."))
# --- los que cruzan las salas (banco 0)
out.append(text("walk_pal", at(0, "wk_pal", SYM["wk_tab"] - SYM["wk_pal"]), "Paleta de cada tile de los que cruzan."))
out.append(text("walk_tab", at(0, "wk_tab", SYM["WK_N"] * 3), "Primer tile, perro y paso de cada uno."))
out.append(f"\npub const WALK_TILE: u64 = {SYM['WK_TILE']}\npub const WALK_N: u64 = {SYM['WK_N']}\n")

# --- carrera (banco 1)
n, lanes = SYM["R_N"], 7
for k, size in (("sky", 512), ("roada", 448), ("roadb", 448), ("curve", 16 * n), ("ztab", n), ("off", lanes * n), ("near", 256), ("far", 192)):
    out.append(text(f"r_{k}", at(1, f"r_{k}", size), f"Carrera: {k}."))
classes = 20
for k in ("objb", "szw", "szr", "szc", "szh"):
    out.append(text(f"r_{k}", at(1, f"r_{k}", classes), f"Carrera: {k} por clase y tamano."))
out.append(f"\npub const R_N: u64 = {n}\npub const R_CAR: u64 = {SYM['R_CAR']}\n")

# --- presets y nombres del editor de bateria
out.append(text("drum_presets", bytes(sum(map(drums.preset, range(32)), [])), "32 presets de 8 bytes."))


def table(name, items, doc):
    arms = "".join(f'        {i} => "{s}"\n' for i, s in enumerate(items[:-1]))
    return f'\n/// {doc}\npub fn {name}(i: u64) -> str {{\n    match i {{\n{arms}        _ => "{items[-1]}"\n    }}\n}}\n'


out.append(table("preset_name", [p[0] for p in drums.PRESETS], "Nombre del preset."))
out.append(table("sample_name", list(drums.SAMPLES), "Nombre del sample."))
open(os.path.join(ROOT, "src", "nes.blood"), "w", encoding="utf-8", newline="\n").write("".join(out))
print("src/nes.blood listo")
