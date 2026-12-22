# wadamesh-lcars

An LCARS-style skin for [wadamesh](https://github.com/ALLFATHER-BV/wadamesh), the touchscreen MeshCore firmware, on the LilyGo T-Deck and T-Deck Plus.

This is an unofficial fan fork. Everything that isn't the skin (the mesh, chat, map, apps, settings and the supported boards) is wadamesh's work. For features, technical details and other hardware, see the [upstream repository](https://github.com/ALLFATHER-BV/wadamesh) and its [device list](https://github.com/ALLFATHER-BV/wadamesh/blob/main/DEVICES.md).

Please report problems with this skin here, not upstream.

| Home | Chats |
|:---:|:---:|
| <img src="docs/screenshots/sim-home.png" alt="Home widgets" width="320"> | <img src="docs/screenshots/sim-chats.png" alt="Chats list" width="320"> |
| A direct message | A room |
| <img src="docs/screenshots/sim-data.png" alt="A conversation with Data" width="320"> | <img src="docs/screenshots/sim-tenforward.png" alt="The Ten Forward room" width="320"> |
| Settings | A settings page |
| <img src="docs/screenshots/sim-settings.png" alt="Settings" width="320"> | <img src="docs/screenshots/sim-device.png" alt="The Device settings page" width="320"> |

Captured at the T-Deck's 320x240 in the desktop simulator (below). In the LCARS build the simulator's demo network is crewed by the Enterprise-D (`web/mesh/DemoBackend.cpp`).

## What's different in this fork

- An LCARS look in Settings > Theme. It's the default on this build. Use it with the Night mode.
  - Colors: the LCARS Classic palette from [TheLCARS.com](https://www.thelcars.com), on a plain black ground.
  - Frame: the top-left elbow with a segmented bar across the top, and the navigation as a sidebar of colored blocks.
  - Type: Antonio, a condensed face in the LCARS style, for all Latin text and the clocks.
  - Controls and fields: pill buttons with black text; Home widgets and Settings groups as square fields marked by a colored bar.
- A build env of its own, `LilyGo_TDeck_lcars`: the stock T-Deck env plus `WADA_LCARS`.
- The on-device update check and over-the-air updates are off in this build, so an official release can't install over the skin. Update over USB.

The firmware underneath is otherwise unchanged. The skin lives in `src/ui-touch/LcarsPalette.h`, the generated `src/ui-touch/lcars_*.c` fonts, and code behind `WADA_LCARS`.

## Status

| Stage | What | State |
|---|---|---|
| 1 | LCARS colors across the existing UI | Done, running on a T-Deck Plus |
| 2 | LCARS frame: elbow, colored sidebar, pill buttons, condensed type | Done, running on a T-Deck Plus |
| 3 | LCARS layouts for Home, chats and settings | In progress: Home widgets, Settings groups, messages, page headers, the map and the clocks are done |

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

## Desktop simulator

Upstream's host build (see [WEB_BUILD.md](WEB_BUILD.md)) runs the real UI on a computer. Two options in `web/CMakeLists.txt` turn it into an LCARS T-Deck:

```bash
cmake -S web -B web/build-lcars -G Ninja -DWADA_LCARS=ON -DWADA_SIM_TDECK=ON
cmake --build web/build-lcars --target wadamesh-host
web/build-lcars/wadamesh-host --size 320x240
```

`WADA_SIM_TDECK` lays the web board out at 320x240 on the small-screen layouts. It isn't a full T-Deck simulator: the T-Deck-only tweaks are missing, and the radio, card and storage are the web board's.

## Regenerating the fonts

`scripts/build/gen-lcars-fonts.sh` rebuilds `src/ui-touch/lcars_*.c` from a pinned, checksummed Antonio. It needs curl, Python with fontTools, and npx. On Windows, run it as `PYTHON=python bash scripts/build/gen-lcars-fonts.sh`.

## Credits and legal

- LCARS was designed by Michael Okuda, graphic designer and scenic art supervisor on Star Trek: The Next Generation. This skin exists because of his work; thank you.
- wadamesh by [ALLFATHER-BV](https://github.com/ALLFATHER-BV) and contributors, GPL-3.0-or-later. It builds on [MeshCore](https://github.com/meshcore-dev/MeshCore) (MIT); see [NOTICE](NOTICE) for all third-party components.
- The LCARS Classic color palette and its role assignments come from [TheLCARS.com](https://www.thelcars.com), used with the author's permission and adapted for this firmware's 16-bit display. No CSS, HTML or images from that site are used: the firmware draws everything itself with LVGL.
- Antonio by The Antonio Project Authors, under the SIL Open Font License 1.1 ([licenses/Antonio-OFL.txt](licenses/Antonio-OFL.txt)), from [google/fonts](https://github.com/google/fonts/tree/main/ofl/antonio).
- LCARS and STAR TREK are trademarks of CBS Studios Inc. This project is a non-commercial fan work and isn't affiliated with or endorsed by CBS Studios or Paramount.

## License

GPL-3.0-or-later, as upstream: see [LICENSE](LICENSE).
