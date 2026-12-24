## wadamesh-lcars 1.0.1

Fixes for the boot sequence and a new installer page.

### Changes

- **Boot sequence at large text sizes**: with Settings text size at Large or Huge, the boot captions used the bigger fonts, overlapped and lost the LCARS typeface. The boot sequence now keeps its own fixed Antonio fonts whatever the text size.
- **Boot captions a size up**: the two-line captions under STARFLEET COMMAND and WADA MESH are now Antonio 14, the largest that fits the caption box without wrapping.
- **New installer**: the install page is rebuilt as a full LCARS screen on the project's shared LCARS style guide (`design/lcars/`), with a table of this release's size and checksum. Installing keeps your node, contacts, channels and chats unless you tick Erase device.
- **Simulator demo**: Data now answers "Of course it has" with a statistic, as Data would.

### Tested

On a LilyGo T-Deck Plus: the boot sequence at Normal and Large text sizes, and an install from the new page.

LCARS and STAR TREK are trademarks of CBS Studios Inc. This is an unofficial fan skin, not affiliated with or endorsed by them.
