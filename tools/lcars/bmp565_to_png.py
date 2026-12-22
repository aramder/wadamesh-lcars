"""Convert the firmware's 16-bit RGB565 BMP screenshots to PNG (standard library only).

    python tools/lcars/bmp565_to_png.py IN.bmp OUT.png

Prints the header facts and how many pixel rows the file holds. A screenshot cut short
on the card (it happens) is still converted, with the missing rows in magenta; BMP rows
run bottom to top, so those are the TOP rows of the screen.
"""
import struct
import sys
import zlib

src, dst = sys.argv[1], sys.argv[2]
d = open(src, "rb").read()
assert d[:2] == b"BM", "not a BMP"
file_size, = struct.unpack_from("<I", d, 2)
off, = struct.unpack_from("<I", d, 10)
w, h, _planes, bpp, comp = struct.unpack_from("<iiHHI", d, 18)
assert bpp == 16, "expected a 16-bit BMP"
row = ((w * bpp + 31) // 32) * 4
top_down = h < 0
h = abs(h)
have = max(0, (len(d) - off) // row)
print("%s: %dx%d %dbpp comp=%d header_size=%d actual=%d rows_present=%d/%d"
      % (src, w, h, bpp, comp, file_size, len(d), have, h))

rows = []
for y in range(h):
    sy = y if top_down else h - 1 - y
    line = bytearray()
    if sy < have:
        base = off + sy * row
        for x in range(w):
            v, = struct.unpack_from("<H", d, base + 2 * x)
            r, g, b = (v >> 11) & 0x1F, (v >> 5) & 0x3F, v & 0x1F
            line += bytes(((r * 527 + 23) >> 6, (g * 259 + 33) >> 6, (b * 527 + 23) >> 6))
    else:
        line += b"\xff\x00\xff" * w
    rows.append(b"\x00" + bytes(line))


def chunk(t, data):
    return struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF)


png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b"")
open(dst, "wb").write(png)
