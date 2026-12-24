# wadamesh-lcars

An LCARS-style skin for [wadamesh](https://github.com/ALLFATHER-BV/wadamesh), the touchscreen MeshCore firmware, on the LilyGo T-Deck and T-Deck Plus.

This is an unofficial fan fork. Everything that isn't the skin (the mesh, chat, map, apps, settings and the supported boards) is wadamesh's work. For features, technical details and other hardware, see the [upstream repository](https://github.com/ALLFATHER-BV/wadamesh) and its [device list](https://github.com/ALLFATHER-BV/wadamesh/blob/main/DEVICES.md).

Please report problems with this skin here, not upstream.

| Home | Chats |
|:---:|:---:|
| <img src="docs/screenshots/sim-home.png" alt="Home widgets" width="320"> | <img src="docs/screenshots/sim-chats.png" alt="Chats list" width="320"> |
| A direct message | A room |
| <img src="docs/screenshots/sim-data.png" alt="A conversation with Data" width="320"> | <img src="docs/screenshots/sim-tenforward.png" alt="The Ten Forward room" width="320"> |
| Settings | A settings page, on the device |
| <img src="docs/screenshots/sim-settings.png" alt="Settings" width="320"> | <img src="docs/screenshots/device-hardware.png" alt="The Device settings page on a T-Deck Plus" width="320"> |

The first five are from the desktop simulator (below) at the T-Deck's 320x240; in the LCARS build its demo network is crewed by the Enterprise-D (`web/mesh/DemoBackend.cpp`). The last is a screenshot from a T-Deck Plus, since the hardware details (radio, keyboard) only appear on the real board.

## What's different in this fork

- An LCARS look in Settings > Theme. It's the default on this build. Use it with the Night mode.
  - Colors: the LCARS Classic palette from [TheLCARS.com](https://www.thelcars.com), on a plain black ground.
  - Frame: the top-left elbow with a segmented bar across the top, and the navigation as a sidebar of colored blocks.
  - Type: Antonio, a condensed face in the LCARS style, for all Latin text and the clocks.
  - Controls and fields: pill buttons with black text; Home widgets and Settings groups as square fields marked by a colored bar.
  - Boot sequence: an LCARS frame builds in from black, the Starfleet Command seal draws in and turns into the wadamesh mark, then the bars wipe away and the UI fades up. Tap to skip it.
- A build env of its own, `LilyGo_TDeck_lcars`: the stock T-Deck env plus `WADA_LCARS`.
- The on-device update check and over-the-air updates are off in this build, so an official release can't install over the skin. Update over USB.

The firmware underneath is otherwise unchanged. The skin lives in `src/ui-touch/LcarsPalette.h`, the generated `src/ui-touch/lcars_*.c` fonts, and code behind `WADA_LCARS`.

## Compatibility

The skin builds only for the LilyGo T-Deck and T-Deck Plus today, through the `LilyGo_TDeck_lcars` env. Every other wadamesh board still builds and runs stock wadamesh from this repository: all LCARS code is behind `WADA_LCARS`, which only that env sets.

| Hardware | LCARS skin | Notes |
|---|---|---|
| LilyGo T-Deck Plus | Supported, tested | The board this was built and checked on |
| LilyGo T-Deck | Supported, not tested | Same env and firmware as the Plus, which adds GPS |
| Desktop simulator (`web/`) | Supported | `-DWADA_LCARS=ON -DWADA_SIM_TDECK=ON`, see below |
| Other 320x240 touch boards: Heltec V4 + TFT, Heltec V4-R8, RAK WisMesh Tap V2, Seeed Wio Tracker L2 | Not built, likely portable | The frame is laid out for 320x240 with a left sidebar, which these screens share. Each needs its own env with `WADA_LCARS` and a check of its flash headroom, and a test on the hardware |
| Larger screens: CrowPanel 3.5 and 5.0, SenseCAP Indicator, Tanmatsu, T-Display P4, CrowPanel P4 10.1 | Not supported | The elbow, sidebar and fonts are sized for 320x240 and would need scaling. The P4 boards and the Tanmatsu are separate ESP-IDF builds |
| LilyGo T-Deck Pro and T-Deck Max | Not supported | Monochrome e-paper: no colors to skin |
| LilyGo T-LoRa Pager, Elecrow ThinkNode M9 | Not supported | No touch sidebar (the M9 has no tab bar, the Pager hides it on a 480x222 screen); LCARS would need a different frame |
| LilyGo T-Watch S3, M5Stack Cardputer Zero | Not supported | The watch's 240x240 screen is too small for the frame; the Cardputer Zero is a Linux build of the Pager layout |
| Attaky Mesh Series | Not built | Its screen size isn't checked here; driven by a D-pad as well as touch |

The skin costs 62,288 bytes of flash over the stock T-Deck build (3,971,865 against 3,909,577 bytes, from the build logs), most of it the Antonio fonts. On the T-Deck that leaves about 89 KB free in each 3.875 MB app slot; a board with less room may need some fonts dropped.

Based on wadamesh beta_112, upstream's stable build. The fork moves to new upstream stable tags as they're released.

## Install a release

Every release on the [Releases page](https://github.com/aramder/wadamesh-lcars/releases) carries the firmware as `.bin` files with their checksums. All the ways below work over USB-C from Chrome or Edge on a computer (they use Web Serial, which Firefox and Safari don't have), with nothing to install. Back up first (see below).

- **[wadamesh-lcars installer](https://aramd.net/wadamesh-lcars/install/)**: one button, always the latest release. Plug in the T-Deck, press Install, pick the port. Leave "Erase device" unticked to keep your settings, contacts and chats.

  <a href="https://aramd.net/wadamesh-lcars/install/"><img src="docs/screenshots/installer.png" alt="The wadamesh-lcars installer page" width="720"></a>
- **[Espressif ESP Tool](https://espressif.github.io/esptool-js/)** or **[Adafruit WebSerial ESPTool](https://adafruit.github.io/Adafruit_WebSerial_ESPTool/)**: browser flashers that take any `.bin` you give them, at the address you type. Use them for a specific version or your own build. Connect at 921600 baud, then add one file per row:

  | Address | File |
  |---|---|
  | `0x0` | `bootloader.bin` |
  | `0x8000` | `partitions.bin` |
  | `0xe000` | `boot_app0.bin` |
  | `0x10000` | `wadamesh-lcars-tdeck-<version>.bin` (the firmware) |

  Writing these four keeps your data. For a clean install, write `wadamesh-lcars-tdeck-<version>-merged.bin` alone at `0x0` instead; it wipes keys, contacts, chats and settings. Don't press either tool's Erase button unless you want that too.
- **esptool** from a terminal does the same: `esptool --chip esp32s3 write_flash 0x0 bootloader.bin 0x8000 partitions.bin 0xe000 boot_app0.bin 0x10000 wadamesh-lcars-tdeck-<version>.bin`

If the T-Deck doesn't show up as a port, switch it off, hold the trackball down while switching it on, and try again; after flashing, press reset or switch it off and on.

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
- The boot sequence shows the United Federation of Planets seal with the caption STARFLEET COMMAND, drawn by the firmware from vector shapes. Both are Star Trek properties of CBS Studios Inc., used here in a non-commercial fan work.

## License

GPL-3.0-or-later, as upstream: see [LICENSE](LICENSE).
