"""Shared helper: find the T-Deck's native USB serial port (VID:PID 303A:1001)."""
import sys

import serial.tools.list_ports

VID, PID = 0x303A, 0x1001


def find_port(override=None):
    """Return the port name: the override if given, else the first 303A:1001 device, else None."""
    if override:
        return override
    for p in serial.tools.list_ports.comports():
        if p.vid == VID and p.pid == PID:
            return p.device
    return None


def require_port(override=None):
    port = find_port(override)
    if port is None:
        sys.exit("No T-Deck (303A:1001) found. Plug it in, or pass --port.")
    return port
