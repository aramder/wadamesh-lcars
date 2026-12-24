#!/usr/bin/env python3
"""Append the T-Deck's USB serial log to a dated file, one ISO-timestamped line per log line.

Opens the port with DTR and RTS held low so the chip is never reset, and reopens it
after a reset, unplug or replug. Rotates to a new file at local midnight. Stop it
(Ctrl+C) before flashing or running device_query.py: Windows locks a COM port exclusively.

Usage: python serial_log.py [--port COM5] [--dir ~/tdeck-logs] [--seconds N]
Logs hold contact names, node IDs and message text. Keep them outside the repository.
"""
import argparse
import os
import sys
import time
from datetime import datetime

import serial

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _port import find_port


def open_port(name):
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = name, 115200, 0.2
    s.dtr = s.rts = False
    s.open()
    return s


def stamp():
    return datetime.now().isoformat(timespec="milliseconds")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", help="serial port; default: auto-detect VID:PID 303A:1001")
    ap.add_argument("--dir", default=os.path.join(os.path.expanduser("~"), "tdeck-logs"))
    ap.add_argument("--seconds", type=float, default=0, help="stop after N seconds (default: run until Ctrl+C)")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    end = time.time() + a.seconds if a.seconds else None
    s, part, day, fh = None, b"", None, None
    try:
        while end is None or time.time() < end:
            today = datetime.now().date()
            if today != day:
                if fh:
                    fh.close()
                day = today
                fh = open(os.path.join(a.dir, "tdeck-%s.log" % day.isoformat()), "a", encoding="utf-8", buffering=1)
            if s is None:
                name = find_port(a.port)
                try:
                    if name is None:
                        raise OSError("not present")
                    s = open_port(name)
                    fh.write("%s [logger] opened %s\n" % (stamp(), name))
                except Exception:
                    s = None
                    time.sleep(0.5)
                    continue
            try:
                part += s.read(4096)
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass
                s = None
                fh.write("%s [logger] port lost\n" % stamp())
                continue
            while b"\n" in part:
                line, part = part.split(b"\n", 1)
                fh.write("%s %s\n" % (stamp(), line.decode("utf-8", "replace").rstrip()))
    except KeyboardInterrupt:
        pass
    finally:
        if fh:
            fh.close()


if __name__ == "__main__":
    main()
