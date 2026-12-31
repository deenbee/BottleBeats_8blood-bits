<h1 align="center">Bottle Beats 8blood-bits</h1>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_Nes">Bottle Beats NES</a> for Windows and Linux, written in <a href="https://github.com/anomalyco/blood">Blood</a>.<br>
  Same sound, same screen, no emulator.
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_8blood-bits/releases"><b>⬇ Download (Windows · Linux AppImage · ARM64)</b></a> ·
  <a href="#español">Español</a>
</p>

<p align="center"><img src="docs/seq.png" alt="SEQ tab playing the Techno demo" width="600"></p>

**This is an early test version.** The SEQ tab works, with the Techno demo. The other tabs, the rest of the demos, the games and saving are not there yet: your changes are lost when you close the program.

## Controls

| Key | Action |
|---|---|
| Arrows | Move the cursor |
| Z | Add or remove a step |
| X | Accent (drums) |
| M | Mute the row |
| Tab | Switch drum page |
| Space | Play or stop the pattern |
| Enter | Play or stop the song |
| Page Up / Page Down | Previous or next pattern |
| + / - | Tempo |

With the mouse: click a step to add or remove it, a row name to mute it, `1/2` to switch drum page, and `STOP` or `PLAY` to start and stop.

## How it works

- `src/engine.blood`: the music engine, ported from the 6502 code of the NES version. It works on the same 8 KB memory image as the console.
- `src/apu.blood`: the 2A03 sound chip, cycle by cycle.
- `src/screen.blood`: the SEQ screen, built from the 8×8 tiles of the ROM.
- `src/window.blood`, `src/audio.blood`: window, input and the sound thread.
- `native/`: a small C file per system that sends the sound to the speakers.
- `src/data.blood`: tables, samples and graphics that `tools/export.py` takes from the ROM.

## Build

You need Blood 0.0.28 and Clang.

```sh
blood build beats.main -o beats.exe      # Windows
bash packaging/wgpu.sh                   # Linux, once: installs wgpu-native in /usr/local
bash packaging/linux.sh                  # Linux: also makes the AppImage
```

## Tests

```sh
python tests/compare.py beats.exe          # sound chip values, against the NES
python tests/compare_screen.py beats.exe   # the picture, against the NES
```

`tests/window.ps1` (Windows) and `tests/window_linux.sh` (Linux) open the window, press keys and check that sound comes out. The reference files were recorded from the ROM in Mesen 2.

## Support

If you enjoy Bottle Beats, you can support its development with a donation: [PayPal](https://www.paypal.com/paypalme/dnbstartrek).

## License

MIT. See [LICENSE](LICENSE).

---

# Español

[Bottle Beats NES](https://github.com/deenbee/BottleBeats_Nes) para Windows y Linux, escrito en [Blood](https://github.com/anomalyco/blood). El mismo sonido y la misma pantalla, sin emulador.

**Es una primera versión de prueba.** Funciona la pestaña SEQ, con la demo Techno. Todavía faltan las otras pestañas, el resto de las demos, los juegos y guardar: los cambios se pierden al cerrar el programa.

## Controles

| Tecla | Acción |
|---|---|
| Flechas | Mover el cursor |
| Z | Poner o sacar un paso |
| X | Acento (batería) |
| M | Silenciar la fila |
| Tab | Cambiar de página de batería |
| Espacio | Tocar o parar el patrón |
| Enter | Tocar o parar la canción |
| Re Pág / Av Pág | Patrón anterior o siguiente |
| + / - | Tempo |

Con el mouse: clic en un paso para ponerlo o sacarlo, en el nombre de una fila para silenciarla, en `1/2` para cambiar de página, y en `STOP` o `PLAY` para arrancar y parar.

## Compilar

Hacen falta Blood 0.0.28 y Clang.

```sh
blood build beats.main -o beats.exe      # Windows
bash packaging/wgpu.sh                   # Linux, una vez: instala wgpu-native en /usr/local
bash packaging/linux.sh                  # Linux: arma también el AppImage
```

## Apoyo

Si te gusta Bottle Beats, puedes apoyar su desarrollo con una donación: [PayPal](https://www.paypal.com/paypalme/dnbstartrek).

## Licencia

MIT. Ver [LICENSE](LICENSE).
