# wadamesh-lcars

An LCARS-style skin for [wadamesh](https://github.com/ALLFATHER-BV/wadamesh), the touchscreen MeshCore firmware, on the LilyGo T-Deck and T-Deck Plus.

This is an unofficial fan fork. Everything that isn't the skin (the mesh, chat, map, apps, settings and the supported boards) is wadamesh's work. For features, technical details and other hardware, see the [upstream repository](https://github.com/ALLFATHER-BV/wadamesh) and its [device list](https://github.com/ALLFATHER-BV/wadamesh/blob/main/DEVICES.md).

Please report problems with this skin here, not upstream.

<p align="center"><img src="docs/screenshots/home.png" alt="wadamesh-lcars Home screen on a T-Deck Plus" width="640"></p>

<p align="center">Home on a T-Deck Plus with the stage 1 colors. The background is a wallpaper image set in Settings > Theme, not part of the skin.</p>

## What's different in this fork

- An LCARS look in Settings > Theme, built on the LCARS Classic color palette from [TheLCARS.com](https://www.thelcars.com). It's the default on this build. Use it with the Night mode.
- A build env of its own, `LilyGo_TDeck_lcars`: the stock T-Deck env plus `WADA_LCARS`.
- The on-device update check and over-the-air updates are off in this build, so an official release can't install over the skin. Update over USB.

The firmware underneath is otherwise unchanged. The skin lives in `src/ui-touch/LcarsPalette.h` and in code behind `WADA_LCARS`.

## Status

| Stage | What | State |
|---|---|---|
| 1 | LCARS colors across the existing UI | Done, running on a T-Deck Plus |
| 2 | LCARS frame: elbow, colored sidebar, pill buttons, condensed type | Planned |
| 3 | LCARS layouts for Home, chats and settings | Planned |

Supported hardware: LilyGo T-Deck and T-Deck Plus only. Other wadamesh boards don't build with the skin.

Based on wadamesh beta_112, upstream's stable build. The fork moves to new upstream stable tags as they're released.

## Build and flash

You need [PlatformIO](https://platformio.org/). It pulls the toolchain and every library on the first build.

```bash
pio run -e LilyGo_TDeck_lcars                 # build
pio run -e LilyGo_TDeck_lcars -t upload       # build and flash over USB
```

On Windows, set `PYTHONUTF8=1` first. Otherwise PlatformIO's final size check fails reading the partition table, whose comments contain UTF-8 characters.

`-t upload` writes the bootloader, partition table, boot_app0 and firmware separately, which keeps your settings, contacts, channels and chats. Don't flash a merged image: it pads with 0xFF and wipes the saved settings.

Before the first flash, back up the device:

1. On the device: Settings > Backups > Export.
2. A full flash image, which restores the device exactly. PlatformIO's esptool can make it: `esptool --chip esp32s3 --port <PORT> read_flash 0 0x1000000 tdeck-backup.bin`

Both files hold your node's private key, so keep them private.

To go back to stock wadamesh, flash an official release from [flasher.wadamesh.com](https://flasher.wadamesh.com), or write the flash image back with esptool.

## Credits and legal

- LCARS was designed by Michael Okuda, graphic designer and scenic art supervisor on Star Trek: The Next Generation. This skin exists because of his work; thank you.
- wadamesh by [ALLFATHER-BV](https://github.com/ALLFATHER-BV) and contributors, GPL-3.0-or-later. It builds on [MeshCore](https://github.com/meshcore-dev/MeshCore) (MIT); see [NOTICE](NOTICE) for all third-party components.
- The LCARS Classic color palette and its role assignments come from [TheLCARS.com](https://www.thelcars.com), used with the author's permission and adapted for this firmware's 16-bit display. No CSS, HTML or images from that site are used: the firmware draws everything itself with LVGL.
- LCARS and STAR TREK are trademarks of CBS Studios Inc. This project is a non-commercial fan work and isn't affiliated with or endorsed by CBS Studios or Paramount.

## License

GPL-3.0-or-later, as upstream: see [LICENSE](LICENSE).
