#!/bin/bash
# WARNING: ERASES THE WHOLE FLASH, wiping the node's keys, contacts, channels, chats and settings.
# Only for a fresh or unrecoverable unit, with the T-Deck in download mode. The normal path is
#   pio run -e LilyGo_TDeck_lcars -t upload
# which writes only the app, bootloader and partition table and keeps all data.
# Build first (pio run -e LilyGo_TDeck_lcars). Stop serial_log.py first (a COM port is exclusive).
# Usage: flash_erase_write.sh [--no-erase] [PORT]
set -u
NOERASE=0; [ "${1:-}" = "--no-erase" ] && { NOERASE=1; shift; }
REPO=$(cd "$(dirname "$0")/../.." && pwd)
B=$REPO/.pio/build/LilyGo_TDeck_lcars
A=~/.platformio/packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin
PY=~/.platformio/penv/Scripts/python.exe; [ -x "$PY" ] || PY=~/.platformio/penv/bin/python
ET=~/.platformio/packages/tool-esptoolpy/esptool.py
PORT=${1:-$("$PY" - <<'PYEOF'
import serial.tools.list_ports as l
print(next((p.device for p in l.comports() if (p.vid, p.pid) == (0x303A, 0x1001)), ""))
PYEOF
)}
PORT=$(echo "$PORT" | tr -d '\r')
[ -n "$PORT" ] || { echo "No T-Deck (303A:1001) found. Plug it in, in download mode, or pass PORT."; exit 1; }
echo "T-Deck on $PORT"
for f in $B/bootloader.bin $B/partitions.bin $B/firmware.bin $A; do [ -f "$f" ] || { echo "missing $f"; exit 1; }; done
run() { timeout 300 "$PY" "$ET" --chip esp32s3 --port "$PORT" --baud 921600 "$@" 2>&1 | tr '\r' '\n' | grep -E "Chip is|Erasing|erased|Wrote|Hash of data|rror|resetting"; return ${PIPESTATUS[0]}; }
if [ $NOERASE -eq 0 ]; then
  echo "== erase (whole flash)"; run --before no_reset --after no_reset erase_flash || { echo "ERASE FAILED"; exit 1; }
fi
echo "== write"
run --before no_reset --after hard_reset write_flash -z --flash_mode keep --flash_freq keep --flash_size keep \
  0x0 $B/bootloader.bin 0x8000 $B/partitions.bin 0xe000 $A 0x10000 $B/firmware.bin || { echo "WRITE FAILED"; exit 1; }
# The first reset after a flash sometimes leaves the chip in download mode: wait, then retry the hard reset.
for try in 1 2 3; do
  sleep 3
  echo "== reset into the firmware (try $try)"
  run --before no_reset --after hard_reset chip_id >/dev/null && break
done
echo "done: $PORT (confirm with: python tools/lcars/device_query.py)"
