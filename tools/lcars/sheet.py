"""Tile screenshots into one labelled contact sheet, to review a whole tour at once.

    python tools/lcars/sheet.py OUT.png COLUMNS IN1.png IN2.png ...

Needs Pillow.
"""
import sys

from PIL import Image, ImageDraw

out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
pad, lab = 6, 14
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + lab + pad) + pad), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, (im, f) in enumerate(zip(ims, files)):
    x = pad + (i % cols) * (w + pad)
    y = pad + (i // cols) * (h + lab + pad)
    d.text((x, y), f.replace("\\", "/").split("/")[-1], fill=(255, 255, 255))
    sheet.paste(im, (x, y + lab))
sheet.save(out)
