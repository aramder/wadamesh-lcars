#!/bin/bash
# Build the T-Deck-sized LCARS simulator and run a .wada tour headless, writing PNGs.
# Needs the tools from setup-wsl-tools.sh.
#
#   tools/lcars/sim-run.sh TOUR.wada OUT_DIR [DATA_DIR]
#
# DATA_DIR keeps the simulated device's storage between runs (settings, chats). Without
# it every run is a first boot: the setup wizard shows and the demo history replays.
# The build directory lives on the Linux disk ($WADA_BUILD), which is much faster than
# building on a Windows drive mounted into WSL.
set -euo pipefail
T=${WADA_TOOLS:-$HOME/wada-tools}
export PATH=$T/cmake/bin:$T/bin:$PATH
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
WEB=$REPO/web
BDIR=${WADA_BUILD:-$HOME/wada-build/tdeck-lcars}
TOUR=$1
OUT=$2
DATA=${3:-}

cd "$WEB"
[ -f third_party/meshcore/src/Mesh.h ] || ./fetch-deps.sh
cmake -S "$WEB" -B "$BDIR" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DWADA_LCARS=ON -DWADA_SIM_TDECK=ON \
  -DWADA_DESKTOP_DLSDL=ON -DWADA_SDL2_INCLUDE="$T/SDL2/include/SDL2" >/dev/null
cmake --build "$BDIR" --target wadamesh-host -- -j"$(nproc)"

mkdir -p "$OUT"
CLEAN=0
if [ -z "$DATA" ]; then DATA=$(mktemp -d); CLEAN=1; else mkdir -p "$DATA"; fi
LD_LIBRARY_PATH="$T/SDL2/lib" SDL_VIDEODRIVER=dummy WADA_DATA_DIR="$DATA" \
  "$BDIR/wadamesh-host" --headless --size 320x240 --script "$TOUR" --shots "$OUT"
if [ "$CLEAN" = 1 ]; then rm -r "$DATA"; fi
ls "$OUT"
