"""WCAG contrast audit of the LCARS look: every text tone against every surface it can
sit on. Keep the values here in step with lookAdjust()'s LCARS block in UITask.cpp.

    python tools/lcars/contrast_audit.py

Rows marked LOW are below 4.5:1 (WCAG AA for normal text). Light Classic fills are meant
for black text only; the runtime check (lcarsEnsureContrast) enforces that on buttons.
"""


def lum(c):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = [f(((c >> s) & 255) / 255) for s in (16, 8, 0)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def mix(a, b, t):   # rgbMix(): a over b by t/255
    return sum((((a >> s) & 255) * (255 - t) + ((b >> s) & 255) * t + 127) // 255 << s for s in (16, 8, 0))


AV, LILAC, DUSTY, DIRTY, BROWN, BLUEY = 0xBAA4E5, 0x8A72A7, 0x9D698A, 0x7A506D, 0x895129, 0x8899FF
TEXT = {"text": AV, "sub": mix(LILAC, AV, 150), "tertiary": mix(DUSTY, AV, 130)}
DARK = {
    "black ground": 0x000000, "control": mix(0, DIRTY, 70), "control pressed": mix(0, DIRTY, 110),
    "sent message": mix(0, DIRTY, 110), "received message": mix(0, BROWN, 100),
    "mention": mix(0, BLUEY, 70), "keyboard key": mix(0, DIRTY, 100),
}
NAMES = {"orange": 0xEB943A, "african violet": AV, "bluey": BLUEY, "butterscotch": 0xEA9C72,
         "almond": 0xD29B7F, "true mauve": 0xC082A9, "barley": 0xEDB378,
         "almond creme": 0xFCC19F, "subdued sienna": 0xC47D69}

low = 0
print("Text tones on dark surfaces")
for sname, s in DARK.items():
    cells = []
    for tname, t in TEXT.items():
        r = ratio(t, s)
        low += r < 4.5
        cells.append("%s %.1f%s" % (tname, r, " LOW" if r < 4.5 else ""))
    print("  %-17s %s" % (sname, "   ".join(cells)))
print("Sender names and message text on each name's bubble tint (black mixed 70/255)")
for n, c in NAMES.items():
    tint = mix(0, c, 70)
    a, b = ratio(AV, tint), ratio(c, tint)
    low += min(a, b) < 4.5
    print("  %-15s text %.1f  name %.1f%s" % (n, a, b, " LOW" if min(a, b) < 4.5 else ""))
print("Black text on the light fills")
for n, c in NAMES.items():
    r = ratio(0, c)
    low += r < 4.5
    print("  %-15s %.1f%s" % (n, r, " LOW" if r < 4.5 else ""))
print("LOW pairs:", low)
