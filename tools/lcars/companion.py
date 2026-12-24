#!/usr/bin/env python3
"""Minimal MeshCore companion client over the T-Deck's USB port, opened without a reset.

    python companion.py contacts                 list contact names and key prefixes
    python companion.py channels                 list channel slots and names
    python companion.py send-chan NAME TEXT      send TEXT on the channel named NAME (e.g. "#test")
    python companion.py send CONTACT TEXT [--flood]  send TEXT to the contact whose name contains
                                                 CONTACT; --flood clears its stored route first
    python companion.py sync                     print messages waiting for this client
    python companion.py listen SECONDS           print adverts, acks and new messages for SECONDS

Stop serial_log.py first (Windows locks the port). The device ignores companion frames
while USB Files is open. Frame layouts are from src/MyMesh.cpp. Output holds names, key
prefixes and message text: keep it out of the repository.
"""
import os
import struct
import sys
import time

import serial

sys.dont_write_bytecode = True
# Names and messages carry emoji; the Windows console's code page can't print them.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _port import find_port

MAX_FRAME = 176
MAX_TEXT = 160  # MeshCore MAX_TEXT_LEN (BaseChatMesh.h)
PUSH_NAMES = {0x80: "advert", 0x81: "path updated", 0x82: "send confirmed", 0x83: "msg waiting",
              0x88: None, 0x8A: "new advert"}


class Companion:
    def __init__(self, port=None):
        name = find_port(port)
        if not name:
            sys.exit("no T-Deck found (VID:PID 303A:1001)")
        s = serial.Serial()
        s.port, s.baudrate, s.timeout = name, 115200, 0.1
        s.dtr = s.rts = False  # before open: asserting either resets the chip
        s.open()
        time.sleep(0.3)  # as device_query.py: a write right after open can be lost
        s.reset_input_buffer()
        self.s, self.buf = s, b""

    def send(self, payload):
        self.s.write(b"<" + struct.pack("<H", len(payload)) + payload)

    def frames(self, timeout):
        """Yield device frames until timeout; text log bytes in between are skipped."""
        end = time.time() + timeout
        while time.time() < end:
            self.buf += self.s.read(4096)
            while True:
                j = self.buf.find(b">")
                if j < 0:
                    self.buf = b""
                    break
                if len(self.buf) - j < 3:
                    self.buf = self.buf[j:]
                    break
                ln = self.buf[j + 1] | (self.buf[j + 2] << 8)
                if not 1 <= ln <= MAX_FRAME:
                    self.buf = self.buf[j + 1:]
                    continue
                if len(self.buf) - j < 3 + ln:
                    self.buf = self.buf[j:]
                    break
                f = self.buf[j + 3:j + 3 + ln]
                self.buf = self.buf[j + 3 + ln:]
                yield f

    def request(self, payload, want, timeout=5.0):
        """Send payload and return the first frame whose code is in want (pushes are printed)."""
        self.send(payload)
        for f in self.frames(timeout):
            if f[0] in want:
                return f
            show_push(f)
        return None

    def start(self):
        if self.request(bytes([22, 3]), {13}) is None:
            sys.exit("no reply to DEVICE_QUERY: is USB Files open, or the logger running?")
        self.request(bytes([1, 3]) + bytes(6) + b"desk-station", {5})

    def contacts(self):
        self.send(bytes([4]))
        out = []
        for f in self.frames(10):
            if f[0] == 3:
                name = f[len(f) - 48:len(f) - 16].split(b"\0")[0].decode("utf-8", "replace")
                out.append((name, f[1:33], f[33]))
            elif f[0] == 4:
                break
        return out

    def channels(self):
        out = []
        for idx in range(40):
            f = self.request(bytes([31, idx]), {18, 1}, 2)
            if f is None or f[0] == 1:
                break
            name = f[2:34].split(b"\0")[0].decode("utf-8", "replace")
            if name or any(f[34:50]):
                out.append((idx, name))
        return out


def show_msg(f):
    c = f[0]
    if c in (16, 7):
        o = 4 if c == 16 else 1
        prefix, ts, text = f[o:o + 6], struct.unpack_from("<I", f, o + 8)[0], f[o + 12:]
        print("DM from %s at %s: %s" % (prefix.hex(), time.strftime("%H:%M:%S", time.localtime(ts)),
                                        text.decode("utf-8", "replace")))
    elif c in (17, 8):
        o = 4 if c == 17 else 1
        idx, ts, text = f[o], struct.unpack_from("<I", f, o + 3)[0], f[o + 7:]
        print("channel %d at %s: %s" % (idx, time.strftime("%H:%M:%S", time.localtime(ts)),
                                        text.decode("utf-8", "replace")))


def show_push(f):
    name = PUSH_NAMES.get(f[0], "frame 0x%02x" % f[0])
    if name:
        print("[%s] %s len=%d" % (time.strftime("%H:%M:%S"), name, len(f)))


def sync(c):
    while True:
        f = c.request(bytes([10]), {7, 8, 16, 17, 10})
        if f is None or f[0] == 10:
            return
        show_msg(f)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    c = Companion(os.environ.get("TDECK_PORT"))
    c.start()
    now = int(time.time())
    if cmd == "contacts":
        for name, key, typ in c.contacts():
            print("%s  type=%d  %s" % (key[:6].hex(), typ, name))
    elif cmd == "channels":
        for idx, name in c.channels():
            print("%2d  %s" % (idx, name))
    elif cmd == "send-chan":
        match = [i for i, n in c.channels() if n.lower() == args[0].lower()]
        if len(match) != 1:
            sys.exit("channel %r: %d matches" % (args[0], len(match)))
        f = c.request(bytes([3, 0, match[0]]) + struct.pack("<I", now) + args[1].encode(), {0, 1})
        print("channel %d: %s" % (match[0], "sent" if f and f[0] == 0 else "error %r" % f))
    elif cmd == "send":
        flood = "--flood" in args
        args = [x for x in args if x != "--flood"]
        if len(args[1].encode()) > MAX_TEXT:
            # Longer text fails in sendMessage and comes back as ERR_CODE_TABLE_FULL (3).
            sys.exit("text is %d bytes; a DM holds at most %d" % (len(args[1].encode()), MAX_TEXT))
        match = [(n, k) for n, k, t in c.contacts() if args[0].lower() in n.lower()]
        if len(match) != 1:
            sys.exit("contact %r: %d matches: %s" % (args[0], len(match), [n for n, k in match]))
        if flood:
            # The firmware floods only when the stored route is unknown, so clear it first,
            # as the phone apps do after a failed direct send. A reply relearns the route.
            f = c.request(bytes([13]) + match[0][1], {0, 1})
            if not f or f[0] != 0:
                sys.exit("route reset failed: %r" % f)
        f = c.request(bytes([2, 0, 0]) + struct.pack("<I", now) + match[0][1][:6] + args[1].encode(), {6, 1})
        if not f or f[0] != 6:
            sys.exit("send failed: %r" % f)
        ack = f[2:6]
        wait = 90 if f[1] else 60
        print("sent to %s (%s), waiting up to %d s for the ack" % (match[0][0], "flood" if f[1] else "direct", wait))
        for g in c.frames(wait):
            if g[0] == 0x82 and g[1:5] == ack:
                print("delivered, round trip %d ms" % struct.unpack_from("<I", g, 5)[0])
                break
            show_push(g)
        else:
            print("no ack in %d s" % wait)
    elif cmd == "sync":
        sync(c)
    elif cmd == "listen":
        end = time.time() + float(args[0])
        while time.time() < end:
            for f in c.frames(min(5, end - time.time())):
                if f[0] == 0x83:
                    sync(c)
                else:
                    show_push(f)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
