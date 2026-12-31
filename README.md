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

| | | |
| :---: | :---: | :---: |
| <img src="docs/demo.png" width="260"><br>**DEM**: 17 songs | <img src="docs/mix.png" width="260"><br>**MIX**: volume, mute, solo and meters | <img src="docs/song.png" width="260"><br>**SNG**: tempo, swing and pattern order |

**This is an early test version.** SEQ, MIX, SNG and DEM work, with the 17 songs of the NES version. TRK, ROL, SYN, LIV, the games and saving are not there yet: your changes are lost when you close the program.

## Controls

| Key | Action |
|---|---|
| Q / W, or F1 to F9 | Change tab |
| Arrows | Move the cursor. In MIX, left and right change the volume |
| Z | SEQ: add or remove a step. MIX: mute. SNG: lower the value. DEM: load the song (press twice) |
| X | SEQ: accent (drums). MIX: solo. SNG: raise the value |
| A / S | SEQ: lower or raise the note (bass and synths) |
| E | SNG: end the song at this position |
| M | Mute the row |
| Tab | Switch drum page |
| Space | Play or stop the pattern |
| Enter | Play or stop the song |
| Page Up / Page Down | Previous or next pattern |
| + / - | Tempo |

With the mouse: click a tab to open it, a step to add or remove it, a row name to mute it, `1/2` to switch drum page, and `STOP` or `PLAY` to start and stop. In MIX click the fader, in SNG click a position twice to change it, and in DEM click a song twice to load it. The bar shows eight tabs at a time: GAM appears from LIV on.

## How it works

- `src/engine.blood`: the music engine, ported from the 6502 code of the NES version. It works on the same 8 KB memory image as the console.
- `src/apu.blood`: the 2A03 sound chip, cycle by cycle.
- `src/screen.blood`, `src/tabs.blood`: the screens, built from the 8×8 tiles of the ROM.
- `src/window.blood`, `src/audio.blood`: window, input and the sound thread.
- `native/`: a small C file per system that sends the sound to the speakers.
- `src/data.blood`, `src/demos.blood`: tables, samples, graphics and songs that `tools/export.py` and `tools/export_demos.py` take from the ROM.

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
python tests/compare.py beats.exe demos    # the same for the 17 songs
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

**Es una primera versión de prueba.** Funcionan SEQ, MIX, SNG y DEM, con las 17 canciones de la versión de NES. Todavía faltan TRK, ROL, SYN, LIV, los juegos y guardar: los cambios se pierden al cerrar el programa.

## Controles

| Tecla | Acción |
|---|---|
| Q / W, o F1 a F9 | Cambiar de pestaña |
| Flechas | Mover el cursor. En MIX, izquierda y derecha cambian el volumen |
| Z | SEQ: poner o sacar un paso. MIX: silenciar. SNG: bajar el valor. DEM: cargar la canción (dos veces) |
| X | SEQ: acento (batería). MIX: solo. SNG: subir el valor |
| A / S | SEQ: bajar o subir la nota (bajo y synths) |
| E | SNG: terminar la canción en esa posición |
| M | Silenciar la fila |
| Tab | Cambiar de página de batería |
| Espacio | Tocar o parar el patrón |
| Enter | Tocar o parar la canción |
| Re Pág / Av Pág | Patrón anterior o siguiente |
| + / - | Tempo |

Con el mouse: clic en una pestaña para abrirla, en un paso para ponerlo o sacarlo, en el nombre de una fila para silenciarla, en `1/2` para cambiar de página, y en `STOP` o `PLAY` para arrancar y parar. En MIX, clic en el fader; en SNG, dos clics en una posición la cambian; en DEM, dos clics en una canción la cargan. En la barra entran ocho pestañas: GAM aparece de LIV en adelante.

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
