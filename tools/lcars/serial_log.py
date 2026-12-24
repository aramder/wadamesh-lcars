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


MAX_FRAME = 176  # MeshCore MAX_FRAME_SIZE (BaseSerialInterface.h)


def split_frames(buf):
    """Cut companion frames ('>' + 2-byte LE length + payload) out of the text stream.

    Once any client has sent a frame, the firmware interleaves binary frames with the
    text log on the same port. A '>' in plain text is followed by printable bytes, which
    would give a length of 8192 or more, so only a high byte of 0 and a low byte of
    1..176 is taken as a frame. Returns (text, frames, rest): rest is an incomplete tail
    to prepend to the next read. Frames are (code, length); the payload is dropped,
    since it holds names, keys and message text.
    """
    text, frames, i, n = bytearray(), [], 0, len(buf)
    while i < n:
        j = buf.find(b">", i)
        if j < 0:
            text += buf[i:]
            return bytes(text), frames, b""
        text += buf[i:j]
        if n - j < 3:
            return bytes(text), frames, buf[j:]
        ln = buf[j + 1] | (buf[j + 2] << 8)
        if not 1 <= ln <= MAX_FRAME:
            text += b">"
            i = j + 1
            continue
        if n - j < 3 + ln:
            return bytes(text), frames, buf[j:]
        frames.append((buf[j + 3], ln))
        i = j + 3 + ln
    return bytes(text), frames, b""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", help="serial port; default: auto-detect VID:PID 303A:1001")
    ap.add_argument("--dir", default=os.path.join(os.path.expanduser("~"), "tdeck-logs"))
    ap.add_argument("--seconds", type=float, default=0, help="stop after N seconds (default: run until Ctrl+C)")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    end = time.time() + a.seconds if a.seconds else None
    s, part, raw, day, fh = None, b"", b"", None, None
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
                raw += s.read(4096)
                text, frames, raw = split_frames(raw)
                part += text
                for code, ln in frames:
                    fh.write("%s [frame] code=0x%02x len=%d\n" % (stamp(), code, ln))
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass
                s, raw = None, b""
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
