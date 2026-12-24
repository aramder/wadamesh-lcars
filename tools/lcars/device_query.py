#!/usr/bin/env python3
"""Send the MeshCore companion DEVICE_QUERY frame (3C 02 00 16 03) and print the reply.

Opens the port with DTR and RTS held low so the chip is not reset. Stop serial_log.py
first: only one process can hold the COM port. The reply carries the build date, the
model and the firmware version.

Usage: python device_query.py [--port COM5]
"""
import argparse
import os
import sys
import time

import serial

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _port import require_port

FRAME = bytes([0x3C, 0x02, 0x00, 0x16, 0x03])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", help="serial port; default: auto-detect VID:PID 303A:1001")
    a = ap.parse_args()
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = require_port(a.port), 115200, 0.3
    s.dtr = s.rts = False
    s.open()
    time.sleep(0.3)
    s.reset_input_buffer()
    s.write(FRAME)
    buf, t0 = b"", time.time()
    while time.time() - t0 < 3:
        buf += s.read(512)
    s.close()
    i = buf.find(b">")
    if i < 0:
        sys.exit("No companion reply (%d bytes read): %r" % (len(buf), buf[:200]))
    print(len(buf), "bytes; reply frame starts at offset", i)
    print("".join(chr(c) if 32 <= c < 127 else "." for c in buf[i:i + 120]))


if __name__ == "__main__":
    main()
