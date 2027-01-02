<p align="center"><img src="assets/bottlebeats-logo.png" alt="Bottle Beats — 8-Bit Chiptune Studio, made with Blood" width="700"></p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_Nes">Bottle Beats NES</a> for Windows and Linux, written in <a href="https://github.com/anomalyco/blood">Blood</a>.<br>
  8-Bit Chiptune Studio · Made with Blood · Same sound, same screen, no emulator.
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_8blood-bits/releases"><b>⬇ Download (Windows · Linux AppImage · ARM64)</b></a> ·
  <a href="#español">Español</a>
</p>

<p align="center"><img src="docs/seq.png" alt="SEQ tab playing the Techno demo" width="600"></p>

| | | |
| :---: | :---: | :---: |
| <img src="docs/demo.png" width="260"><br>**DEMOS**: songs and remixes | <img src="docs/mix.png" width="260"><br>**MIXER**: volume, mute, solo and meters | <img src="docs/song.png" width="260"><br>**SONG**: tempo, swing and pattern order |
| <img src="docs/beats.png" width="260"><br>**BEATS 1**: sample sequencer | <img src="docs/synth.png" width="260"><br>**BB SYNTH**: two step synths | <img src="docs/lfo.png" width="260"><br>**LFO**: 8 LFOs and 4 envelopes |
| <img src="docs/live.png" width="260"><br>**LIVE**: pads and effects | <img src="docs/race.png" width="260"><br>**Bottle Racer**: coast | <img src="docs/night.png" width="260"><br>**Bottle Racer**: downtown at night |

**Blood Edit 0.9.1** is a test version. It has everything in the NES version and adds, from [Bottle Beats mini](https://github.com/deenbee/BottleBeats) and the other consoles:

- **BEATS 1 / BEATS 2 / SAMPLER**: the two sample sequencers and the four tracker tracks, with the original samples. Five drum banks in BEATS 1: 808, 909, C64, SNES and Master System
- **BB SYNTH / LFO**: both synths, 8 LFOs and 4 drawable envelopes. M puts an LFO or envelope on a control
- The Drum Synth (SYN, page 5), and live effects with one page each (delay, reverb, filter, crusher)
- **MIXER** page 3: the Bottle Beats mini sections, the NES chip and the master output
- Per channel in BEATS 1 and 2 (page CHANNEL SOUND): solo, reverb, lo-fi tape and its own sound, a `.wav` or a Drum Synth hit. BEATS 2 also has random notes
- English or Spanish screen (OPTIONS)
- **DEMOS**: the NES songs, four songs from Bottle Beats mini and a remix of each NES song
- **OPTIONS**: six skins, volume, buffer size, stereo, and saving and opening projects
- **KEYS**: every shortcut; click a line to use it
- Bottle Racer with five starting tracks, forks, night, city and snow

## Controls

The arrows are the D-pad, **Z** is button A and **X** is button B. Hold X and press the arrows to edit. The bottom line of each screen says what Z and X do there.

| Key | Action |
|---|---|
| Q / W, or F1 to F10 | Change tab (F1 to F10 reach the first ten) |
| Arrows | Move the cursor. In MIX, left and right change the volume |
| Z | SEQ: put or remove a step. TRK/ROL: note, OFF, empty. SYN: listen. MIX: mute. LIV: launch or mute. SNG: end the song here. DEM: load (twice) |
| X + arrows | Edit the value under the cursor (in SEQ, up on a drum step is the accent). In ROL: up/down instrument, left/right track |
| X + Z | MIX: solo |
| A / S | SEQ/TRK/ROL: lower or raise the note |
| E | SNG: end the song at this position |
| M | Mute the selected track; in the Bottle Beats mini tabs, set an LFO or envelope |
| Tab | Next page |
| Space / Enter | Play or stop the pattern / the song |
| Page Up / Page Down | Previous or next pattern |
| Ctrl+C / Ctrl+V | Copy and paste a pattern |
| + / - | Tempo |
| B | Cycle the drum sound bank: NES, 808, 909, C64 and Drum Synth |

With the mouse you can click tabs, steps, notes, faders, lists and menus, the pattern and tempo at the top, and the help line at the bottom. To change a number, hold the button on it and drag up or down. **ABOUT**, at the bottom of the tab column, has the credits and links.

**LIV.** A pattern you launch starts when the current one ends. Hold X to repeat the last 1, 2, 4 or 8 steps (the arrows choose how many). The bottom row has four effects, each from 0 to 4: echo, reverb, low-pass filter and crusher.

**Stereo.** Off by default, so the chip sounds like the console. Turned on in OPTIONS, it puts one pulse on each side, spreads the drums and the sample channels that are at the center (kick and snare stay there), and leans BB synth 1 left and 2 right.

**Drum Synth (SYN, page 5).** Kick, snare and hats made from oscillators and noise, with the presets and controls of Bottle Beats mini. Change a sound, listen to it, pick a drum row and SEND it there; REMOVE gives the row back to the sound bank.

**Projects.** Your work is saved as you go, in `%APPDATA%\BottleBeats\song.btblood` (Linux: `~/.local/share/BottleBeats/song.btblood`). OPTIONS saves copies in the `projects` folder next to it and opens `.btblood` files and Bottle Beats mini `.btb` / `.json` songs, from that folder or the one the program runs from. A file can also be given on the command line. A `.btb` brings its reverb, lo-fi, random notes and Drum Synth sounds. Its own samples are used when a file with the same name is in a `samples` folder.

**Your samples.** Put `.wav` files in a `samples` folder next to the program (or in `%APPDATA%\BottleBeats\samples`, Linux `~/.local/share/BottleBeats/samples`), then choose one in BEATS 1 or 2, page CHANNEL SOUND, on the SAMPLE line. Up to 10 seconds; a pitched hit plays at most 4. Projects keep the file name, not the audio.

**Samples.** The program reads `assets/mini.bin`; keep the `assets` folder next to it. `tools/export_mini.py` makes it from Bottle Beats mini, and `tools/export_consoles.py` adds the SNES and Master System drums.

## How it works

- `src/engine.blood`: the music engine, ported from the 6502 code of the NES version. It works on the same 8 KB memory image as the console.
- `src/apu.blood`: the 2A03 sound chip, cycle by cycle.
- `src/screen.blood`, `src/tabs.blood`: the screens, built from the 8×8 tiles of the ROM.
- `src/ui.blood`: what each button does in each tab. `src/game.blood`, `src/race.blood`, `src/splash.blood`: the games and the splash screen.
- `src/synth.blood`, `src/fx.blood`: the Drum Synth and the live effects. `src/save.blood`: saving.
- `src/window.blood`, `src/audio.blood`: window, input and the sound thread.
- `native/`: a small C file per system that sends the sound to the speakers.
- `src/data.blood`, `src/demos.blood`, `src/nes.blood`: tables, graphics and songs from the ROM, exported by `tools/export.py`, `tools/export_demos.py` and `tools/export_nes.py`.
- `src/banks.blood`: compact 808, 909 and C64 one-shots plus a Drum Synth kick, snare and hat; NES is the default bank.
- `assets/bottlebeats-splash.svg` and `assets/bottlebeats-icon.svg`: vector brand artwork; Windows uses the `.ico`, Linux uses the PNG icon.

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
python tests/compare_synth.py beats.exe ../BottleBeats-mini   # Drum Synth, synths, reverb and lo-fi, against Python
python tests/test_wav.py beats.exe          # .wav formats and broken files
beats.exe --pcm 5 bank.pcm 1              # render the Techno demo with the 808 bank
```

`tests/window.ps1` (Windows) and `tests/window_linux.sh` (Linux) open the window, press keys and check that sound comes out. The reference files were recorded from the ROM in Mesen 2.

## Support

If you enjoy Bottle Beats, you can support its development with a donation: [PayPal](https://www.paypal.com/paypalme/dnbstartrek).

## License

MIT. See [LICENSE](LICENSE).

---

# Español

[Bottle Beats NES](https://github.com/deenbee/BottleBeats_Nes) para Windows y Linux. **8-Bit Chiptune Studio**, hecho con [Blood](https://github.com/anomalyco/blood). El mismo sonido y la misma pantalla, sin emulador.

**Blood Edit 0.9.1** es una versión de prueba. Tiene todo lo de la versión de NES y suma, de [Bottle Beats mini](https://github.com/deenbee/BottleBeats) y de las otras consolas:

- **BEATS 1 / BEATS 2 / SAMPLER**: los dos secuenciadores de samples y las cuatro pistas de tracker, con los samples originales. Cinco bancos de batería en BEATS 1: 808, 909, C64, SNES y Master System
- **BB SYNTH / LFO**: los dos synths, 8 LFO y 4 envolventes dibujables. M pone un LFO o una envolvente en un control
- El Drum Synth (SYN, página 5) y efectos en vivo con una página cada uno (delay, reverb, filtro, crusher)
- Página 3 del **MIXER**: las secciones de Bottle Beats mini, el chip de NES y la salida master
- Por canal en BEATS 1 y 2 (página CHANNEL SOUND): solo, reverb, lo-fi y sonido propio, un `.wav` o un golpe del Drum Synth. BEATS 2 tiene además notas al azar
- Pantalla en inglés o español (OPTIONS)
- **DEMOS**: las canciones de NES, cuatro de Bottle Beats mini y un remix de cada canción de NES
- **OPTIONS**: seis skins, volumen, tamaño del buffer, estéreo, y guardar y abrir proyectos
- **KEYS**: todos los atajos; un clic en la línea lo usa
- Bottle Racer con cinco pistas de salida, bifurcaciones, noche, ciudad y nieve

**Pantallas:** están al principio de esta página.

## Controles

Las flechas son la cruceta, **Z** es el botón A y **X** el botón B. Mantén X y usa las flechas para editar. La última línea de cada pantalla dice qué hacen Z y X ahí.

| Tecla | Acción |
|---|---|
| Q / W, o F1 a F10 | Cambiar de pestaña (F1 a F10 llegan a las diez primeras) |
| Flechas | Mover el cursor. En MIX, izquierda y derecha cambian el volumen |
| Z | SEQ: poner o sacar un paso. TRK/ROL: nota, OFF, vacío. SYN: escuchar. MIX: silenciar. LIV: lanzar o silenciar. SNG: terminar la canción aquí. DEM: cargar (dos veces) |
| X + flechas | Editar el valor bajo el cursor (en SEQ, arriba sobre un golpe es el acento). En ROL: arriba/abajo instrumento, izquierda/derecha pista |
| X + Z | MIX: solo |
| A / S | SEQ/TRK/ROL: bajar o subir la nota |
| E | SNG: terminar la canción en esa posición |
| M | Silenciar la pista seleccionada; en las pestañas de Bottle Beats mini, poner un LFO o envolvente |
| Tab | Página siguiente |
| Espacio / Enter | Tocar o parar el patrón / la canción |
| Re Pág / Av Pág | Patrón anterior o siguiente |
| Ctrl+C / Ctrl+V | Copiar y pegar un patrón |
| + / - | Tempo |
| B | Cambiar el banco de batería: NES, 808, 909, C64 y Drum Synth |

Con el mouse se puede hacer clic en pestañas, pasos, notas, faders, listas y menús, el patrón y el tempo de arriba, y la línea de ayuda de abajo. Para cambiar un número, mantén el botón sobre él y arrastra hacia arriba o abajo. **ABOUT**, abajo en la columna de pestañas, tiene los créditos y enlaces.

**LIV.** Un patrón lanzado entra cuando termina el que suena. Mantén X para repetir los últimos 1, 2, 4 u 8 pasos (las flechas eligen cuántos). La fila de abajo tiene cuatro efectos, cada uno de 0 a 4: eco, reverb, filtro pasa bajos y crusher.

**Estéreo.** Viene apagado, para que el chip suene como la consola. Encendido en OPTIONS, pone un pulso a cada lado, reparte los tambores y los canales de samples que están al centro (bombo y caja se quedan ahí) y lleva el BB synth 1 a la izquierda y el 2 a la derecha.

**Drum Synth (SYN, página 5).** Kick, snare y hats hechos con osciladores y ruido, con los presets y controles de Bottle Beats mini. Cambia un sonido, escúchalo, elige una fila de batería y envíalo con SEND; REMOVE devuelve la fila al banco.

**Proyectos.** El trabajo se guarda solo, en `%APPDATA%\BottleBeats\song.btblood` (Linux: `~/.local/share/BottleBeats/song.btblood`). OPTIONS guarda copias en la carpeta `projects` de al lado y abre `.btblood` y canciones `.btb` / `.json` de Bottle Beats mini, de esa carpeta o de la carpeta desde donde corre el programa. También se puede pasar un archivo en la línea de comandos. Un `.btb` trae su reverb, lo-fi, notas al azar y sonidos del Drum Synth. Sus samples propios se usan si hay un archivo con el mismo nombre en una carpeta `samples`.

**Tus samples.** Pon archivos `.wav` en una carpeta `samples` al lado del programa (o en `%APPDATA%\BottleBeats\samples`, en Linux `~/.local/share/BottleBeats/samples`) y elige uno en BEATS 1 o 2, página SONIDO DEL CANAL, en la línea SAMPLE. Hasta 10 segundos; un golpe con tono suena 4 como mucho. El proyecto guarda el nombre del archivo, no el audio.

**Samples.** El programa lee `assets/mini.bin`; la carpeta `assets` va al lado del programa.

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
