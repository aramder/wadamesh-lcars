#!/usr/bin/env python3
"""Fail if an app image does not fit the T-Deck's OTA app slot, and print the headroom.

Usage: python check_size.py firmware.bin [slot_bytes]
The slot is 4,063,232 bytes in variants/lilygo_tdeck/partitions_tdeck_touch.csv.
"""
import os
import sys

SLOT = 4063232

path = sys.argv[1]
slot = int(sys.argv[2]) if len(sys.argv) > 2 else SLOT
size = os.path.getsize(path)
print("%s: %d of %d bytes (%.1f%%), %d bytes free" % (path, size, slot, 100.0 * size / slot, slot - size))
if size > slot:
    sys.exit("ERROR: the image is %d bytes over the OTA slot" % (size - slot))
