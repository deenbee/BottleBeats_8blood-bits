First test version: Bottle Beats NES rewritten in the Blood programming language, for Windows and Linux.

- The NES sound engine and an emulated 2A03 chip. In the 17 built-in songs the engine writes the same values to the sound chip as the console
- SEQ: both drum pages, bass and two synths
- DEM: the 17 songs of the NES version. MIX: volume, mute, solo and meters. SNG: tempo, swing, length and pattern order
- Mouse and keyboard. Change tab with Q and W, F1 to F9, or a click

Not there yet: TRK, ROL, SYN, LIV, the games, and saving. **Your changes are lost when you close the program.**

| File | For |
|---|---|
| `BottleBeats-8blood-bits-windows-x86_64.zip` | Windows 10 and 11, 64-bit |
| `BottleBeats-8blood-bits-x86_64.AppImage` | Linux PC, 64-bit |
| `BottleBeats-8blood-bits-aarch64.AppImage` | Linux on ARM64, such as Raspberry Pi OS 64-bit. Needs a Vulkan driver |

The Windows program is not signed, so Windows may show a warning the first time. On Linux, make the AppImage executable before opening it.
