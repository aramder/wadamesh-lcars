# AGENTS.md: working on wadamesh-lcars

Notes for anyone, human or coding agent, picking up work on this fork: where the LCARS skin lives, how to build, flash, test and screenshot it, and the traps already found. Upstream's own documents (WEB_BUILD.md, DEVICES.md, CONTRIBUTING.md and the rest) still apply to everything that isn't the skin.

## The fork in one paragraph

wadamesh-lcars is wadamesh (GPL-3.0, LVGL 8 touch firmware for MeshCore) with an LCARS-style skin for the LilyGo T-Deck and T-Deck Plus. It is based on upstream tag beta_112. All skin code is behind the `WADA_LCARS` define, which only the `LilyGo_TDeck_lcars` env in `platformio.ini` sets, so every other board builds stock wadamesh. Most of it also checks `lcarsOn()` at run time, which is true while the LCARS look is selected (MORE COLORS! on, style LCARS, not high contrast).

## Where the skin lives

- `src/ui-touch/LcarsPalette.h`: the 15 LCARS Classic colours from TheLCARS.com, used with the author's permission. Credit stays in this file and in the README.
- `src/ui-touch/UITask.cpp` (upstream's 96k-line UI file): every LCARS hook is inside `#if defined(WADA_LCARS)` or behind `lcarsOn()`. Search for `WADA_LCARS` to find them all. The main ones:
  - `lookAdjust()` LCARS block and `applyColorLook()`: the palette mapped onto the look tokens, the accent kept at true Classic orange.
  - `lcarsElbowDrawCb()` and `buildGlobalStatusBar()`: the top-left elbow, drawn on its own object (`s_lcars_elbow`) under the status bar, which moves right of it.
  - `statusBarSetTall()`, `statusBarCurH()`, `lcarsRaiseHeader()`, `appPageContentTop()`: the tall header (open chat, settings and app pages) as a solid LCARS title block.
  - `tabBarLookDrawCb()`: the sidebar's coloured blocks.
  - `styleButton()`, `hwBox()`, the settings landing groups, the chat bubble builder: pills, fields with a coloured left bar, message fields.
  - `initTouchFontFallbacks()`: Antonio at the head of each text font chain.
  - `lcarsEnsureContrast()`: the run-time contrast check on buttons.
  - `makeMapTab()` and `applyMapChrome()`: the map inside the frame.
  - `lcarsSplashBuild()`, `lspFrameDrawCb()`, `lspLogoDrawCb()` and `lcarsSplashTick()`: the boot sequence. The column's numbers blink on, the Starfleet Command seal draws in and turns into the wadamesh mark, the bars wipe away and the UI fades up from black. It uses the stock splash's root, clock and tap-to-dismiss (`buildBootSplash()`, `splashTickCb()`); the timeline is the `lsp` namespace, run at half the splash clock (`lsp::SLOW`), about 13.2 s.
- `src/ui-touch/LcarsBootFrame.h`: the LCARS frame the pre-LVGL boot screen in `src/main.cpp` paints at power-on under `WADA_LCARS`, in place of the wadamesh mark. It covers the firmware's start-up (7 s after a reset, about 15 s after a power-on, which syncs the clock over Wi-Fi). The boot sequence starts on the same geometry, so change the frame in both places alike; the column numbers are not in it, since the boot screen has no Antonio.
- `src/ui-touch/lcars_*.c`: generated Antonio fonts. Do not edit; regenerate with `scripts/build/gen-lcars-fonts.sh`.
- `src/helpers/esp32/TouchPrefsStore.*`: the look ID `TOUCH_LOOK_LCARS` (4; 3 stays the Cardputer Zero's Phosphor) and its default on this build.
- `src/ui-touch/device_caps.h` and `web/CMakeLists.txt`: the `WADA_SIM_TDECK` and `WADA_LCARS` options of the desktop simulator.
- `web/mesh/DemoBackend.cpp`: under `WADA_LCARS` the simulator's demo network is the Enterprise-D crew.
- `tools/lcars/`: the helper scripts referenced below.

## Ground rules

- Keep upstream mergeable. Put new behaviour behind `WADA_LCARS` and keep each hook in `UITask.cpp` small. Do not reformat upstream code.
- Anything that names an LCARS-only symbol (`lcars::ORANGE`, `LCARS_COL_W`) must sit inside `#if defined(WADA_LCARS)`, even behind an `if (lcarsOn())`: `lcarsOn()` is a constant false in other builds, but the code is still compiled. After touching shared code, build the stock T-Deck env too (`pio run -e LilyGo_TDeck_companion_radio_touch`) to prove other builds are unaffected.
- To compile a feature out of the LCARS build, make its test a compile-time constant: `bgActive()` is `static constexpr bool ... { return false; }` under `WADA_LCARS`, and a block can be prefixed with `if (false)` there. The compiler and linker then drop the code (this removed the background options and saved 9,940 bytes).
- Licensing: GPL-3.0 for the code, SIL OFL 1.1 for Antonio (`licenses/Antonio-OFL.txt` travels with the font data), the TheLCARS.com palette by permission with credit. LCARS and STAR TREK are CBS Studios trademarks: describe the project as an LCARS-style fan skin. It does ship Star Trek graphics: the boot sequence draws the United Federation of Planets seal captioned STARFLEET COMMAND (vector shapes drawn in code, no image files), by the owner's decision. Keep the trademark notice in the README and `LcarsPalette.h`.
- In repository text (commits, docs, comments) refer to people by account handle, not real name. The README's credit to Michael Okuda, the designer of LCARS, is deliberate.

## Building

```bash
pio run -e LilyGo_TDeck_lcars                 # build
pio run -e LilyGo_TDeck_lcars -t upload       # build and flash over USB
```

- The project pins `platformio/espressif32@6.11.0`; the first build downloads it and the toolchains (a few minutes).
- On Windows, set `PYTHONUTF8=1`. Without it the build compiles and links, then fails in PlatformIO's final size check with a `UnicodeDecodeError`: the partition table's comments contain UTF-8 box-drawing characters and Python reads them with the Windows code page.
- PlatformIO mangles some `build_flags`: `-U NAME` did not take effect, and `-D NAME='""'` (an empty string) produced "macro names must be identifiers". Change such macros in code instead. That is why `FIRMWARE_OTA_ENV` is emptied in `UITask.cpp` under `WADA_LCARS`, which keeps the on-device update check and OTA off so an official build can't replace the skin.
- A build's pre-scripts regenerate `src/ui-touch/lua_builtin.h` with Windows line endings. The content is unchanged; restore it with `git checkout -- src/ui-touch/lua_builtin.h` before committing.
- A local build has no release tag: the device reports the version `v1.19.0-touch` and a stale build date from `src/MyMesh.h`. That is expected.
- Flash budget: each OTA app slot is 4,063,232 bytes. At the time of writing the LCARS build uses 3,971,865 bytes (97.8%) and the stock T-Deck build 3,909,577. Check the `Flash:` line after every change that adds data, especially fonts.

## Flashing and backups

- Flash with `pio run -e LilyGo_TDeck_lcars -t upload`. It writes the bootloader, partition table, boot_app0 and app separately and leaves the data partitions alone, so settings, contacts, channels and chats survive. Never flash a merged image: it pads with 0xFF and wipes NVS.
- Before the first flash, and before risky ones, take two backups:
  1. On the device, Settings > Backups > Export. This JSON holds the name, keys, radio settings, channels, contacts and app settings, but no chat history. It restores across firmware versions.
  2. A full 16 MB image with PlatformIO's esptool: `esptool --chip esp32s3 --port PORT --baud 921600 read_flash 0 0x1000000 backup.bin` (about two minutes). It restores the device exactly, chats and map tiles included. Check it: byte 0 is `0xE9` (bootloader), the partition table at `0x8000` starts with `AA 50` entries, and byte `0x10000` is `0xE9` (app). Keep a SHA-256 beside it.
- Both backups contain the node's private key. Keep them out of the repository and out of synced folders.
- Reading the flash resets the chip into its bootloader and back, which ends USB Files mode.

## Talking to the device over USB

- The T-Deck's ESP32-S3 uses its native USB serial port (VID:PID `303A:1001`). Opening that port with DTR and RTS asserted, which Windows does by default, resets the chip. Open it with both held low (pyserial: set `s.dtr = s.rts = False` before `s.open()`).
- To check which board and firmware is attached without disturbing it, send the MeshCore companion `DEVICE_QUERY` frame `3C 02 00 16 03` (`'<'`, length 2, command 22, app version 3). The reply carries the build date, the model (`LilyGo T-Deck`) and the firmware version.
- `scripts/usbfiles.py` speaks the USB Files protocol, but opens the port the resetting way. Running it once per command resets the device each time and drops it out of USB Files (symptom: "No beacon"). Use `tools/lcars/usbfiles_gentle.py`, which opens gently and does all its transfers in one session. Open USB Files from the device's app drawer first.
- In Git Bash, a device path like `/sd/screenshots` is rewritten into a Windows path before Python sees it. Run with `MSYS_NO_PATHCONV=1`, and give Python scripts Windows-style paths.
- Importing `scripts/usbfiles.py` from another script writes `scripts/__pycache__/`. Set `sys.dont_write_bytecode = True` first, as `usbfiles_gentle.py` does, or delete the folder before committing.

## Screenshots from the device

1. With an SD card in, hold the status bar for 3 seconds. The firmware redraws the screen into a buffer and writes a 320x240 16-bit BMP to `/screenshots/` on the card.
2. Open USB Files on the device and run `python tools/lcars/usbfiles_gentle.py PORT screenshots OUT_DIR`, or read the card on a computer.
3. Convert with `python tools/lcars/bmp565_to_png.py IN.bmp OUT.png`. A complete file is 153,666 bytes; the converter reports `rows_present`, and a shorter file is cut off at the top of the screen.

Device screenshots show real contacts, channels, messages, places and the node's name or ID. Do not commit them without checking. Blur anything identifying (pixelate into 8 px blocks, then blur, so text cannot be recovered), or use the simulator instead.

## The desktop simulator

The host build in `web/` runs the real UI on a computer. Two options make it an LCARS T-Deck: `WADA_LCARS` (the skin) and `WADA_SIM_TDECK` (the web board at 320x240 on the small-screen layouts). It is not a full T-Deck simulator: the T-Deck-only branches (`HAS_TDECK_*`) are absent, it has no map tiles, no lock screen and no radio, and its Device page shows only "LilyGo T-Deck (sim)".

Setup without root, in WSL or any x86_64 Linux:

```bash
bash tools/lcars/setup-wsl-tools.sh          # cmake, ninja, a minimal SDL2 in ~/wada-tools
bash tools/lcars/sim-run.sh TOUR.wada OUT_DIR [DATA_DIR]
```

- `setup-wsl-tools.sh` downloads cmake and ninja release binaries and builds SDL2 with only its dummy and offscreen video drivers, so no packages or X11 are needed. `sim-run.sh` builds with `-DWADA_DESKTOP_DLSDL=ON` (SDL loaded at run time) and runs headless with `SDL_VIDEODRIVER=dummy`. A headless run still calls a few SDL functions, so the library must be present. Ubuntu's own `cmake ninja-build pkg-config libsdl2-dev` packages work too if you have root.
- The build directory sits on the Linux disk (`~/wada-build`): building from a Windows drive mounted into WSL works but is slow.
- Tours are `.wada` scripts: `wait MS`, `tap X Y`, `hold X Y [MS]`, `drag X0 Y0 X1 Y1 [MS]`, `wheel X Y DY`, `type TEXT`, `key NAME`, `shot NAME`, `quit`. `tools/lcars/tours/` has the README ones. Coordinates are canvas pixels; the LCARS sidebar cells are at x=18, with Chats y=50, Contacts y=90, Home y=130, Map y=175 and Settings y=210.
- Data directory: without one every run is a first boot (setup wizard, demo history replayed). Pass a `DATA_DIR` to keep state between runs, and delete it to replay a changed demo history. State persists in surprising ways: a tap that opened Home's app drawer leaves it open on the next run, and a conversation opens at its first unread message the first time but at its newest one afterwards.
- Navigation: tapping Home while on Home toggles the app drawer. `key esc` goes back one level, sometimes further than expected. In a conversation, dragging down scrolls to older messages and dragging up to newer ones. Typed text from a tour goes to the on-screen keyboard overlay, so sending a message from a script is unreliable.
- The PC keyboard counts as an external keyboard, so hotkey letters appear on the sidebar blocks in some runs.
- Review a whole tour at once with `python tools/lcars/sheet.py OUT.png COLUMNS shot1.png shot2.png ...`.
- The LCARS demo network (USS Enterprise at Starfleet HQ, Data, Geordi, Worf, Picard, Riker, Troi, Wesley, Starbase 74 Relay, Ten Forward, #red-alert) is fictional, so simulator screenshots need no blurring. Keep its jokes at innuendo.

## LVGL lessons from this skin

- One rounded corner: LVGL 8 rounds all four corners alike. Draw a larger rounded rectangle and clip it to the part you want (`lcarsRectClipped()`): that is how the elbow gets a single rounded outer corner and its concave fillet (a square in the column colour minus a black quarter circle).
- Layers: the status bar and the elbow live on `lv_layer_top()`, as do about 50 pages, sheets and popups placed at `STATUSBAR_H`. Anything created later paints over the bar. Raising the bar once is not enough, because pages are often built just after the bar goes tall; `lcarsRaiseHeader()` runs on every status bar update and only reorders when needed.
- See-through areas: upstream's tall header fades its lower row to glass on purpose, and an object that only draws shapes is transparent between them. Under LCARS the fade is off and the elbow object has an opaque black background, which LVGL draws before the shapes in its `LV_EVENT_DRAW_MAIN` callback.
- Content under a tall header: pages pad their own top by `2 * STATUSBAR_H - appPageContentTop()`. Making `appPageContentTop()` return the tall height under LCARS, and moving the tabs below a tall bar (upstream's `r8ResizeContentBelowStatusBar()`, written for the Heltec V4-R8), puts content and scrollbars under the header instead of behind it.
- `statusBarSetTall()` runs only when the bar changes height. Anything that has to hold every frame belongs in the per-tick `updateGlobalStatusBar()`.
- Upstream also sends the bar to the back of the layer when an app page closes (`lv_obj_move_background(g_statusbar.root)`). The elbow has an opaque black background, so it must follow the bar there and stay under it, or it hides the bar's name, clock and icons.
- Two heights: `statusBarCurH()` is where the header ends on screen (the arm included, plus a 3 px gap under a tall header), which pages use to place content. `statusBarRootH()` is the bar object's own height, which stops above the arm. Size the bar object from the second, lay pages out from the first.
- Scrollbars of pages placed at `STATUSBAR_H` start under a tall header, which hides their top: on a long page only the bottom few pixels of the thumb peek out below the arm and read as a square-cut stub. `lcarsRaiseHeader()` pads the scrollbar part of top-layer pages that start under the header (after `lv_obj_update_layout()`, since a page built this tick still reads zero coordinates). Settings detail sheets are on `lv_scr_act()`, not the top layer, so they start below the header instead, as on the V4-R8 (`settings_top = statusBarCurH()`). Measure a scrollbar from a screenshot by its orange pixel rows before and after a change.
- The screensaver, the lock screen and the at-a-glance view are created on the same layer to cover everything, the bar included. Never raise the header over them (`lcarsCoverUp()`).
- Scrolling cards: children scroll across a card's padding and border. `border_post` draws the border after the children and `clip_corner` clips them to the rounded corners. `styleSurface()` sets `border_post` under LCARS.
- Scrollbars: a scrollable body that fills its card's width puts the scrollbar on top of full-width buttons; leave a gutter (the contact sheet keeps 6 px when it scrolls).
- The map canvas sits behind the tab view at a fixed position, laid out for upstream's default right-hand rail. With the left rail it must start at the rail's width, and under LCARS below the top band.
- Fonts: the UI draws with `g_font_12/14/16` and `g_font_semi_*`, each a chain (face, icons, emoji, extra scripts). Antonio is swapped in at the head of each chain with the old chain as its fallback, and keeps the replaced face's `line_height` and `base_line`, so no layout moves. Antonio's capitals fit inside Montserrat's box at 12-16 px; only accented capitals reach above. The swap happens before the theme loads, so it reads the saved prefs, not `lcarsOn()`.
- `lv_font_conv` reads only a variable font's default instance: cut fixed weights with fontTools' `instantiateVariableFont` first. Strip temporary folders from the generated "Opts:" comment so reruns give byte-identical files. Use `#if 1` in place of the `LV_LVGL_H_INCLUDE_SIMPLE` include test, since the project has no `lvgl/lvgl.h`.
- Clock digits: Antonio's line box is mostly accent headroom. The clock copies use the digits' own height (`lcarsClockFace()`) so they fit where Montserrat's clocks did.
- The look, fonts and nav position are read once at boot; the Theme page saves and restarts.

## Contrast

Light Classic fills (pills, sidebar blocks, map buttons, group headings) take black text only: 7.0-9.5:1, where the violet text scores about 1:1. Dark surfaces take the violet text and the two secondary tones.

- `lcarsEnsureContrast()` runs in the deferred button-fit pass, after a builder has set its final colours. Any label in a button below 4.5:1 (WCAG AA for normal text) against the button's fill turns black or white, whichever reads better. Captions that set their own colour after `styleButton()` were the cause of unreadable violet-on-butterscotch text.
- `python tools/lcars/contrast_audit.py` checks every text tone against every dark surface, each name colour on its message tint, and black on the light fills. Keep its values in step with the LCARS block in `lookAdjust()`, and run it after changing the palette. It should report 0 LOW pairs.
- Lilac is not a name colour: as a sender's name on its own tint it measured 3.8:1.

## Commits

- One topic per commit, with a body that says what changed and why. Commit messages carry no co-author or tool attribution trailers.
- Before committing: restore `lua_builtin.h` if only its line endings changed, delete `scripts/__pycache__/`, and look at `git status` for stray build output (`web/build-*/` and `web/third_party/` are ignored).
- Before pushing anything with screenshots or demo data, check it for real names, node names and IDs, channels, messages and places.
