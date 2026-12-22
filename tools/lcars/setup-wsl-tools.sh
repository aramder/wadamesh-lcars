#!/bin/bash
# User-level build tools for the LCARS simulator in WSL (or any x86_64 Linux), no sudo:
# cmake and ninja release binaries, and a minimal SDL2 shared library (dummy and
# offscreen video only, no X11 or audio). The simulator is then built with
# -DWADA_DESKTOP_DLSDL=ON, which dlopens SDL at run time. Everything goes to
# $WADA_TOOLS (default ~/wada-tools). Safe to rerun: finished steps are skipped.
set -euo pipefail
T=${WADA_TOOLS:-$HOME/wada-tools}
CMAKE_V=3.31.6
NINJA_V=1.12.1
SDL_V=2.30.10
mkdir -p "$T" && cd "$T"

if [ ! -x "$T/cmake/bin/cmake" ]; then
  curl -fsSL -o cmake.tgz "https://github.com/Kitware/CMake/releases/download/v$CMAKE_V/cmake-$CMAKE_V-linux-x86_64.tar.gz"
  mkdir -p cmake && tar -xzf cmake.tgz -C cmake --strip-components=1 && rm cmake.tgz
fi
if [ ! -x "$T/bin/ninja" ]; then
  mkdir -p bin
  curl -fsSL -o ninja.zip "https://github.com/ninja-build/ninja/releases/download/v$NINJA_V/ninja-linux.zip"
  python3 -c "import zipfile; zipfile.ZipFile('ninja.zip').extract('ninja', 'bin')" && chmod +x bin/ninja && rm ninja.zip
fi
export PATH=$T/cmake/bin:$T/bin:$PATH

if [ ! -f "$T/SDL2/lib/libSDL2-2.0.so.0" ]; then
  curl -fsSL -o sdl.tgz "https://github.com/libsdl-org/SDL/releases/download/release-$SDL_V/SDL2-$SDL_V.tar.gz"
  rm -rf sdl-src sdl-build && mkdir sdl-src && tar -xzf sdl.tgz -C sdl-src --strip-components=1 && rm sdl.tgz
  cmake -S sdl-src -B sdl-build -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$T/SDL2" -DSDL_SHARED=ON -DSDL_STATIC=OFF -DSDL_TEST=OFF \
    -DSDL_AUDIO=OFF -DSDL_X11=OFF -DSDL_WAYLAND=OFF -DSDL_KMSDRM=OFF -DSDL_OPENGL=OFF \
    -DSDL_OPENGLES=OFF -DSDL_VULKAN=OFF -DSDL_DUMMYVIDEO=ON -DSDL_OFFSCREEN=ON >/dev/null
  cmake --build sdl-build
  cmake --install sdl-build >/dev/null
  rm -rf sdl-src sdl-build
fi

cmake --version | head -1
ninja --version
ls "$T/SDL2/lib" | grep -m1 'libSDL2-2.0.so.0'
