"""Pull files from a device in USB Files mode in ONE serial session, without resetting it.

scripts/usbfiles.py opens the port with a plain serial.Serial(port, ...), which on
Windows asserts DTR and RTS as it opens. On the ESP32-S3's native USB port that resets
the chip, which drops it out of USB Files (the next command then finds no beacon).
This wrapper reuses usbfiles.py's protocol code but opens the port with both lines held
low, and does everything in one connection.

    python tools/lcars/usbfiles_gentle.py PORT screenshots OUT_DIR
    python tools/lcars/usbfiles_gentle.py PORT backups OUT_DIR

screenshots: every file in /sd/screenshots. backups: every .json with "backup" in its
name in the roots of the SD card and internal flash (and their backup/transfer folders).
Open USB Files on the device first. The backups contain the node's private key.
"""
import sys
sys.dont_write_bytecode = True   # importing usbfiles.py must not leave __pycache__ in scripts/
import importlib.util
import os

import serial

port, what, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("usbfiles", os.path.join(here, "..", "..", "scripts", "usbfiles.py"))
usbfiles = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usbfiles)


def gentle_init(self, port, verbose=False):
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = port, 115200, 0.05
    s.dtr, s.rts = False, False   # set before open, so opening does not reset the chip
    s.open()
    self.ser = s
    self.buf = bytearray()
    self.verbose = verbose
    self.seq = usbfiles.random.randint(1, 60000)
    self.hello = None


usbfiles.Link.__init__ = gentle_init
os.makedirs(out_dir, exist_ok=True)
link = usbfiles.Link(port)
link.beacon_wait = 30.0
try:
    link.connect()
    wanted = []
    if what == "screenshots":
        wanted = [("/sd/screenshots/" + e[0], e[2]) for e in link.ls("/sd/screenshots") if not e[1]]
    elif what == "backups":
        for root in [e[0] for e in link.ls("/") if e[1]]:
            for sub in ("", "/backups", "/backup", "/transfer"):
                try:
                    entries = link.ls("/" + root + sub)
                except Exception:
                    continue
                wanted += [("/" + root + sub + "/" + n, size) for n, d, size, _w, _t in entries
                           if not d and n.lower().endswith(".json") and "backup" in n.lower()]
    else:
        raise SystemExit("what must be screenshots or backups")
    for path, size in wanted:
        data = link.get(path)
        local = os.path.join(out_dir, path.strip("/").replace("/", "__"))
        with open(local, "wb") as f:
            f.write(data)
        print("%s  %d of %d bytes" % (path, len(data), size))
    if not wanted:
        print("nothing found")
finally:
    link.close()
